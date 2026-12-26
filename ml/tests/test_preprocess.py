import numpy as np
import pandas as pd
import pytest

from features import CLASSES, ID_COLUMNS, map_label
from preprocess import clean, split


@pytest.mark.parametrize("label, attempted, expected", [
    ("BENIGN", -1, "Benign"),
    ("DoS Hulk", -1, "DoS/DDoS"),
    ("DDoS", -1, "DoS/DDoS"),
    ("Portscan", -1, "PortScan"),
    ("Infiltration - Portscan", -1, "PortScan"),
    ("SSH-Patator", -1, "Brute Force"),
    ("Botnet", -1, "Botnet"),
    ("Web Attack - Brute Force", -1, "Web Attack"),
    ("Web Attack - XSS - Attempted", 0, "Benign"),
    ("Infiltration", -1, None),
    ("Infiltration - Attempted", 0, None),
    ("Heartbleed", -1, None),
])
def test_map_label(label, attempted, expected):
    assert map_label(label, attempted) == expected


def test_unknown_label_is_an_error():
    with pytest.raises(ValueError):
        map_label("Something new")


def test_clean_drops_identifiers_and_bad_rows():
    df = pd.DataFrame({column: ["x"] * 4 for column in ID_COLUMNS})
    df["Flow Duration"] = [1, 2, 3, 4]
    df["Flow Bytes/s"] = [1.0, np.inf, np.nan, 5.0]
    df["Label"] = ["BENIGN", "BENIGN", "BENIGN", "Heartbleed"]
    df["Attempted Category"] = -1

    out = clean(df)

    assert list(out.columns) == ["Flow Duration", "Flow Bytes/s", "target"]
    assert out["Flow Duration"].tolist() == [1]
    assert out["target"].tolist() == [CLASSES.index("Benign")]


def test_split_is_stratified_and_does_not_overlap():
    df = pd.DataFrame({"feature": range(200), "target": [0, 1] * 100})

    train, val, test = split(df)

    assert (len(train), len(val), len(test)) == (140, 30, 30)
    assert set(train.feature).isdisjoint(val.feature)
    assert set(train.feature).isdisjoint(test.feature)
    assert set(val.feature).isdisjoint(test.feature)
    assert train.target.mean() == 0.5
