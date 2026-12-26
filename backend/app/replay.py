"""Send dataset flows to the running API, as if they were arriving live.

Run:  python backend/app/replay.py --count 200 --rate 20
      add --balanced to get equal numbers of each class (more alerts to see)
"""
import argparse
import time
from pathlib import Path

import httpx
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
CLASSES = ["Benign", "DoS/DDoS", "PortScan", "Brute Force", "Botnet", "Web Attack"]


def pick(test, count, balanced):
    if not balanced:
        return test.sample(min(count, len(test)))
    each = max(count // len(CLASSES), 1)
    groups = [g.sample(min(each, len(g))) for _, g in test.groupby("target")]
    return pd.concat(groups).sample(frac=1)  # shuffle


def main():
    parser = argparse.ArgumentParser(description="Replay test-set flows")
    parser.add_argument("--count", type=int, default=200)
    parser.add_argument("--rate", type=int, default=20, help="flows per second (max 500)")
    parser.add_argument("--balanced", action="store_true")
    parser.add_argument("--url", default="http://127.0.0.1:8020")
    args = parser.parse_args()
    if not 1 <= args.rate <= 500:
        parser.error("--rate must be between 1 and 500")

    test = pd.read_parquet(ROOT / "data" / "processed" / "test.parquet")
    flows = pick(test, args.count, args.balanced)
    features = flows.drop(columns="target").to_dict("records")
    truth = [CLASSES[t] for t in flows["target"]]

    correct = alerts = 0
    with httpx.Client(base_url=args.url, timeout=60) as client:
        for start in range(0, len(features), args.rate):
            began = time.time()
            batch = [{"features": f} for f in features[start:start + args.rate]]
            response = client.post("/predict", json={"flows": batch})
            response.raise_for_status()
            for result, actual in zip(response.json(), truth[start:]):
                correct += result["label"] == actual
                alerts += result["alert_id"] is not None
            print(f"sent {start + len(batch)}/{len(features)}  alerts so far: {alerts}")
            time.sleep(max(0, 1 - (time.time() - began)))

    print(f"\nDone. {correct}/{len(features)} classified correctly, {alerts} alerts.")


if __name__ == "__main__":
    main()
