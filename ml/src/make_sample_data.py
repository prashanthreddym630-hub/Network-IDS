"""Write real model results for a few test flows, for the sample UI.

Run:  python ml/src/make_sample_data.py
"""
import json

import joblib
import pandas as pd
import shap

from explain import explain
from features import CLASSES, MODEL_DIR, PROCESSED_DIR, ROOT

OUTPUT = ROOT / "frontend" / "src" / "services" / "sampleData.json"
BENIGN_FLOWS = 100
FLOWS_PER_ATTACK = 20


def main():
    test = pd.read_parquet(PROCESSED_DIR / "test.parquet")
    picked = pd.concat(
        group.sample(min(len(group), BENIGN_FLOWS if i == 0 else FLOWS_PER_ATTACK), random_state=1)
        for i, group in test.groupby("target")
    ).sample(frac=1, random_state=1)  # shuffle

    boost = joblib.load(MODEL_DIR / "xgboost.joblib")
    anomaly = joblib.load(MODEL_DIR / "anomaly.joblib")
    explainer = shap.TreeExplainer(boost["model"])

    X = picked[boost["features"]]
    confidence = boost["model"].predict_proba(X).max(axis=1)
    unusual = anomaly["model"].score_samples(X) < anomaly["threshold"]

    flows = []
    for n, true_class in enumerate(picked["target"]):
        predicted, contributions = explain(
            boost["model"], explainer, X.iloc[[n]], boost["features"]
        )
        flows.append({
            "id": n + 1,
            "predicted": CLASSES[predicted],
            "actual": CLASSES[true_class],
            "confidence": float(confidence[n]),
            "anomaly": bool(unusual[n]),
            "contributions": contributions,
        })

    OUTPUT.write_text(json.dumps({"classes": CLASSES, "flows": flows}))
    print(f"Wrote {len(flows)} flows to {OUTPUT}")


if __name__ == "__main__":
    main()
