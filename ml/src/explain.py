"""Explain why XGBoost gave a flow its class, using SHAP.

Run:  python ml/src/explain.py      (explains one test flow of each class)
"""
import joblib
import numpy as np
import pandas as pd
import shap

from features import CLASSES, MODEL_DIR, PROCESSED_DIR


def explain(model, explainer, row, features, top=5):
    """Return (predicted class index, the `top` features that mattered most).

    `row` is a one-row DataFrame. A positive contribution pushed the model
    towards the predicted class, a negative one pushed it away.
    """
    row = row[features]
    predicted = int(model.predict(row)[0])
    values = explainer.shap_values(row)[0, :, predicted]
    order = np.argsort(np.abs(values))[::-1][:top]
    contributions = [
        {"feature": features[i], "value": float(row.iloc[0, i]), "contribution": float(values[i])}
        for i in order
    ]
    return predicted, contributions


def main():
    bundle = joblib.load(MODEL_DIR / "xgboost.joblib")
    explainer = shap.TreeExplainer(bundle["model"])
    test = pd.read_parquet(PROCESSED_DIR / "test.parquet")

    for index, name in enumerate(CLASSES):
        row = test[test["target"] == index].head(1)
        predicted, contributions = explain(bundle["model"], explainer, row, bundle["features"])
        print(f"\nTrue: {name}   Predicted: {CLASSES[predicted]}")
        for c in contributions:
            print(f"  {c['feature']:28s} value={c['value']:<14.6g} {c['contribution']:+.3f}")


if __name__ == "__main__":
    main()
