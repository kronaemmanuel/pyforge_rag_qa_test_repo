"""Prepare the classifier dataset: load, normalize, split into train/val/test.

Usage:
    python -m ml.prepare_dataset
"""

import json
import re
import random
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parent.parent
DATASET_PATH = ROOT / "data" / "classifierDataset.jsonl"

SEED = 42


def load_dataset(path: Path = DATASET_PATH) -> list[dict]:
    """Load the JSONL dataset."""
    rows = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def normalize_text(text: str) -> str:
    """Normalize text for classification: lowercase, collapse whitespace."""
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def split_dataset(
    rows: list[dict],
    train_ratio: float = 0.7,
    val_ratio: float = 0.15,
    seed: int = SEED,
) -> tuple[list[dict], list[dict], list[dict]]:
    """Split dataset into train/val/test with stratification by label."""
    rng = random.Random(seed)

    by_label = {}
    for row in rows:
        label = row["label"]
        by_label.setdefault(label, []).append(row)

    train, val, test = [], [], []

    for label, items in sorted(by_label.items()):
        rng.shuffle(items)
        n = len(items)
        n_train = max(1, int(n * train_ratio))
        n_val = max(1, int(n * val_ratio))

        train.extend(items[:n_train])
        val.extend(items[n_train : n_train + n_val])
        test.extend(items[n_train + n_val :])

    rng.shuffle(train)
    rng.shuffle(val)
    rng.shuffle(test)

    return train, val, test


def main():
    print("=" * 50)
    print("Dataset Preparation")
    print("=" * 50)

    rows = load_dataset()
    print(f"\nLoaded {len(rows)} examples from {DATASET_PATH.name}")

    # Normalize
    for row in rows:
        row["text_normalized"] = normalize_text(row["text"])

    # Print label distribution
    labels = Counter(r["label"] for r in rows)
    print(f"\nLabel distribution:")
    for label, count in sorted(labels.items()):
        print(f"  {label}: {count}")

    # Split
    train, val, test = split_dataset(rows)
    print(f"\nSplit sizes:")
    print(f"  Train: {len(train)}")
    print(f"  Val:   {len(val)}")
    print(f"  Test:  {len(test)}")

    # Print split label distributions
    for name, split in [("Train", train), ("Val", val), ("Test", test)]:
        dist = Counter(r["label"] for r in split)
        print(f"\n  {name} distribution: {dict(sorted(dist.items()))}")

    print("\nDataset preparation complete.")
    return train, val, test


if __name__ == "__main__":
    main()
