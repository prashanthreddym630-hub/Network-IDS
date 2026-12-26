"""Run the trained models from Phase 1."""
import sys
from functools import lru_cache
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import shap

# The saved models and explain() live in ml/src.
sys.path.append(str(Path(__file__).resolve().parents[3] / "ml" / "src"))

from explain import explain  # noqa: E402
from features import CLASSES, MODEL_DIR, signed_log  # noqa: E402


class Detector:
    def __init__(self):
        classifier = joblib.load(MODEL_DIR / "xgboost.joblib")
        anomaly = joblib.load(MODEL_DIR / "anomaly.joblib")
        self.features = classifier["features"]
        self.classifier = classifier["model"]
        self.anomaly = anomaly["model"]
        self.threshold = anomaly["threshold"]
        self.explainer = shap.TreeExplainer(self.classifier)
        self.anomaly_explainer = shap.TreeExplainer(self.anomaly[-1])  # the forest itself

    def to_table(self, feature_dicts):
        """Put features in the order the models were trained with."""
        return pd.DataFrame(feature_dicts)[self.features].astype("float32")

    def predict(self, table):
        probabilities = self.classifier.predict_proba(table)
        scores = self.anomaly.score_samples(table)
        return [
            {
                "label": CLASSES[int(p.argmax())],
                "confidence": float(p.max()),
                "anomaly_score": float(score),
                "is_anomaly": bool(score < self.threshold),
            }
            for p, score in zip(probabilities, scores)
        ]

    def explain_attack(self, row):
        """Why XGBoost chose its class. `row` is a one-row table."""
        return explain(self.classifier, self.explainer, row, self.features)[1]

    def explain_anomaly(self, row, top=5):
        """Why the anomaly model found the flow unusual."""
        values = self.anomaly_explainer.shap_values(signed_log(row))[0]
        # The forest's output is higher for NORMAL flows, so flip the sign:
        # positive then means "made it look more unusual".
        values = -values
        order = np.argsort(np.abs(values))[::-1][:top]
        return [
            {"feature": self.features[i], "value": float(row.iloc[0, i]),
             "contribution": float(values[i])}
            for i in order
        ]


@lru_cache
def get_detector():
    """Load once: preparing the anomaly explainer takes about 20 seconds."""
    return Detector()
