"""Train Random Forest, XGBoost and the anomaly model.

Run:  python ml/src/train.py
"""
import time

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest, RandomForestClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer
from sklearn.utils.class_weight import compute_sample_weight
from xgboost import XGBClassifier

from features import CLASSES, MODEL_DIR, PROCESSED_DIR, signed_log

SEED = 42
JOBS = 6  # parallel threads; more threads need more memory
MAX_FALSE_POSITIVE_RATE = 0.01


def load(split):
    df = pd.read_parquet(PROCESSED_DIR / f"{split}.parquet")
    return df.drop(columns="target"), df["target"]


def save(name, model, features, **extra):
    bundle = {"model": model, "features": list(features), "classes": CLASSES, **extra}
    joblib.dump(bundle, MODEL_DIR / f"{name}.joblib", compress=3)


def timed_fit(name, model, *args, **kwargs):
    start = time.time()
    model.fit(*args, **kwargs)
    print(f"{name} trained in {time.time() - start:.0f} s")
    return model


def main():
    X, y = load("train")
    X_val, y_val = load("val")
    MODEL_DIR.mkdir(parents=True, exist_ok=True)

    # "balanced" weights make a mistake on a rare class cost more.
    forest = RandomForestClassifier(
        n_estimators=100, class_weight="balanced", n_jobs=JOBS, random_state=SEED
    )
    save("random_forest", timed_fit("Random Forest", forest, X, y), X.columns)

    boost = XGBClassifier(
        n_estimators=300, max_depth=8, learning_rate=0.1, tree_method="hist",
        n_jobs=JOBS, random_state=SEED,
    )
    weights = compute_sample_weight("balanced", y)
    save("xgboost", timed_fit("XGBoost", boost, X, y, sample_weight=weights), X.columns)

    # The anomaly model only ever sees benign traffic.
    # Log scaling and large samples per tree detected far more attacks on the
    # validation set than the default settings.
    anomaly = make_pipeline(
        FunctionTransformer(signed_log),
        IsolationForest(n_estimators=200, max_samples=32768, n_jobs=JOBS, random_state=SEED),
    )
    timed_fit("Isolation Forest", anomaly, X[y == 0])
    # Lower score = more unusual. Pick the cut-off that flags 1% of benign
    # validation flows, which is our false-positive limit.
    benign_scores = anomaly.score_samples(X_val[y_val == 0])
    threshold = float(np.quantile(benign_scores, MAX_FALSE_POSITIVE_RATE))
    save("anomaly", anomaly, X.columns, threshold=threshold)


if __name__ == "__main__":
    main()
