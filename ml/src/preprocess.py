"""Clean the raw CSVs and split them into train, validation and test sets.

Run:  python ml/src/preprocess.py
"""
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

from features import CLASSES, ID_COLUMNS, LABEL_COLUMNS, PROCESSED_DIR, RAW_DIR, map_label

SEED = 42


def clean(df):
    """Map labels, drop identifier columns and remove NaN/infinite rows.

    Returns numeric feature columns plus "target" (index into CLASSES).
    """
    pairs = zip(df["Label"], df["Attempted Category"])
    classes = pd.Series([map_label(label, att) for label, att in pairs], index=df.index)
    features = df.drop(columns=ID_COLUMNS + LABEL_COLUMNS, errors="ignore")
    features = features.astype("float32").replace([np.inf, -np.inf], np.nan)

    keep = classes.notna() & features.notna().all(axis=1)
    out = features[keep].copy()
    out["target"] = classes[keep].map(CLASSES.index).astype("int8")
    return out


def split(df):
    """Stratified 70/15/15 split, so every set has the same class mix."""
    train, rest = train_test_split(df, test_size=0.30, stratify=df["target"], random_state=SEED)
    val, test = train_test_split(rest, test_size=0.50, stratify=rest["target"], random_state=SEED)
    return train, val, test


def main():
    files = sorted(RAW_DIR.glob("*.csv"))
    if not files:
        raise SystemExit(f"No CSV files in {RAW_DIR}")

    parts = []
    for path in files:  # one day at a time keeps memory use down
        raw = pd.read_csv(path, usecols=lambda c: c not in ID_COLUMNS)
        part = clean(raw)
        print(f"{path.name}: {len(raw):,} rows read, {len(part):,} kept")
        parts.append(part)
    df = pd.concat(parts, ignore_index=True)

    # Remove duplicates BEFORE splitting, so no flow is in both train and test.
    before = len(df)
    df = df.drop_duplicates(ignore_index=True)
    print(f"Removed {before - len(df):,} duplicate rows")
    conflicts = df.drop(columns="target").duplicated(keep=False).sum()
    print(f"Rows with identical features but different classes: {conflicts:,}")

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    splits = dict(zip(["train", "val", "test"], split(df)))
    for name, part in splits.items():
        part.to_parquet(PROCESSED_DIR / f"{name}.parquet", index=False)

    counts = pd.DataFrame({n: p["target"].value_counts() for n, p in splits.items()}).sort_index()
    counts.index = [CLASSES[i] for i in counts.index]
    print(f"\n{df.shape[1] - 1} features\n{counts}")


if __name__ == "__main__":
    main()
