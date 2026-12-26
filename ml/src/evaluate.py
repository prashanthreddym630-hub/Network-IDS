"""Score the saved models.

Run:  python ml/src/evaluate.py val     (while tuning)
      python ml/src/evaluate.py test    (final numbers)
"""
import json
import sys

import joblib
import pandas as pd
from sklearn.metrics import classification_report, confusion_matrix

from features import CLASSES, MODEL_DIR, PROCESSED_DIR

TARGET_MACRO_F1 = 0.90
TARGET_FPR = 0.01


def false_positive_rate(y_true, y_pred):
    """Share of benign flows (class 0) that were flagged as anything else."""
    benign = y_true == 0
    return float((y_pred[benign] != 0).mean())


def evaluate_classifier(bundle, X, y):
    y_pred = bundle["model"].predict(X[bundle["features"]])
    labels = list(range(len(CLASSES)))
    args = dict(labels=labels, target_names=CLASSES, zero_division=0)
    report = classification_report(y, y_pred, output_dict=True, **args)
    matrix = confusion_matrix(y, y_pred, labels=labels)
    fpr = false_positive_rate(y.to_numpy(), y_pred)
    macro_f1 = report["macro avg"]["f1-score"]

    print(classification_report(y, y_pred, digits=4, **args))
    print("Confusion matrix (rows = true, columns = predicted)")
    print(pd.DataFrame(matrix, index=CLASSES, columns=CLASSES).to_string())
    print(f"\nMacro F1: {macro_f1:.4f} (target >= {TARGET_MACRO_F1}) "
          f"{'MET' if macro_f1 >= TARGET_MACRO_F1 else 'MISSED'}")
    print(f"False-positive rate: {fpr:.4%} (target <= {TARGET_FPR:.0%}) "
          f"{'MET' if fpr <= TARGET_FPR else 'MISSED'}")
    return {"macro_f1": macro_f1, "false_positive_rate": fpr,
            "report": report, "confusion_matrix": matrix.tolist()}


def evaluate_anomaly(bundle, X, y):
    scores = bundle["model"].score_samples(X[bundle["features"]])
    flagged = pd.Series(scores < bundle["threshold"], index=y.index)
    detection = {name: float(flagged[y == i].mean()) for i, name in enumerate(CLASSES) if i}
    fpr = float(flagged[y == 0].mean())

    print("Share of each attack type flagged as unusual:")
    for name, rate in detection.items():
        print(f"  {name:12s} {rate:.2%}")
    print(f"False-positive rate: {fpr:.4%}")
    return {"false_positive_rate": fpr, "detection_rate": detection}


def main():
    split = sys.argv[1] if len(sys.argv) > 1 else "test"
    df = pd.read_parquet(PROCESSED_DIR / f"{split}.parquet")
    X, y = df.drop(columns="target"), df["target"]

    results = {}
    for name in ["random_forest", "xgboost", "anomaly"]:
        print(f"\n===== {name} ({split}) =====")
        bundle = joblib.load(MODEL_DIR / f"{name}.joblib")
        score = evaluate_anomaly if name == "anomaly" else evaluate_classifier
        results[name] = score(bundle, X, y)

    (MODEL_DIR / f"metrics_{split}.json").write_text(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
