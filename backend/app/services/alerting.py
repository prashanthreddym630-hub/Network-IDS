"""Decide which flows deserve an alert."""


def alert_for(prediction):
    """Return (severity, label), or None if the flow looks fine."""
    if prediction["label"] != "Benign":
        return "high", prediction["label"]
    if prediction["is_anomaly"]:
        # Less reliable: about 1 in 100 normal flows is flagged this way.
        return "low", "Anomaly"
    return None
