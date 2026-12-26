"""Shared definitions: which columns are features and how labels map to classes."""
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = ROOT / "data" / "raw" / "CICIDS2017_improved"
PROCESSED_DIR = ROOT / "data" / "processed"
MODEL_DIR = ROOT / "ml" / "models"

# The position in this list is the number the models predict.
CLASSES = ["Benign", "DoS/DDoS", "PortScan", "Brute Force", "Botnet", "Web Attack"]

# Columns that identify a particular flow or machine. A model could memorise
# these instead of learning how attack traffic behaves.
ID_COLUMNS = ["id", "Flow ID", "Src IP", "Src Port", "Dst IP", "Dst Port", "Timestamp"]
LABEL_COLUMNS = ["Label", "Attempted Category"]


def signed_log(x):
    """Shrink huge values (durations, byte rates) while keeping their sign."""
    return np.sign(x) * np.log1p(np.abs(x))


def map_label(label, attempted_category=-1):
    """Turn a dataset label into one of CLASSES, or None if the flow is dropped."""
    # Infiltration and Heartbleed are not among our classes. The one exception
    # is the port scan run during the Infiltration attack.
    if label == "Infiltration - Portscan":
        return "PortScan"
    if label.startswith(("Infiltration", "Heartbleed")):
        return None
    # "Attempted" flows did nothing malicious (e.g. no payload was sent).
    if attempted_category != -1 or label == "BENIGN":
        return "Benign"
    if label.startswith("Web Attack"):
        return "Web Attack"
    if label.startswith(("DoS", "DDoS")):
        return "DoS/DDoS"
    if label == "Portscan":
        return "PortScan"
    if label.endswith("Patator"):
        return "Brute Force"
    if label.startswith("Botnet"):
        return "Botnet"
    raise ValueError(f"Unknown label: {label!r}")
