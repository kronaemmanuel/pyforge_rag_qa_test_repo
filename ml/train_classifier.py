"""Train the package classifier and save artifacts.

Usage:
    python -m ml.train_classifier --model logistic_tfidf --seed 42
"""

import argparse
import csv
import json
import os
import uuid
from datetime import datetime, timezone
from pathlib import Path

import joblib

from ml.model import create_model
from ml.prepare_dataset import load_dataset, normalize_text, split_dataset
from ml.metrics import compute_metrics, format_confusion_matrix

ROOT = Path(__file__).resolve().parent.parent
ARTIFACTS_DIR = ROOT / "artifacts"
EXPERIMENTS_DIR = ROOT / "experiments"


def parse_args():
    parser = argparse.ArgumentParser(description="Train the package classifier")
    parser.add_argument("--model", default="logistic_tfidf", help="Model name")
    parser.add_argument("--seed", type=int, default=42, help="Random seed")
    parser.add_argument("--max-features", type=int, default=5000, help="Max TF-IDF features")
    parser.add_argument("--C", type=float, default=1.0, help="Regularization")
    parser.add_argument("--notes", default="", help="Run notes")
    return parser.parse_args()


def main():
    args = parse_args()

    print("=" * 50)
    print(f"Training: {args.model} (seed={args.seed})")
    print("=" * 50)

    # Load and prepare data
    rows = load_dataset()
    for row in rows:
        row["text_normalized"] = normalize_text(row["text"])

    train, val, test = split_dataset(rows, seed=args.seed)

    X_train = [r["text_normalized"] for r in train]
    y_train = [r["label"] for r in train]
    X_val = [r["text_normalized"] for r in val]
    y_val = [r["label"] for r in val]

    labels = sorted(set(y_train))
    print(f"\nTrain: {len(train)}, Val: {len(val)}, Test: {len(test)}")
    print(f"Labels: {labels}")

    # Create and train model
    model = create_model(
        max_features=args.max_features,
        C=args.C,
        seed=args.seed,
    )
    model.fit(X_train, y_train)
    print("\nModel trained.")

    # Evaluate on train and val
    y_train_pred = model.predict(X_train)
    y_val_pred = model.predict(X_val)

    train_metrics = compute_metrics(y_train, y_train_pred, labels)
    val_metrics = compute_metrics(y_val, y_val_pred, labels)

    print(f"\nTrain accuracy: {train_metrics['accuracy']}")
    print(f"Train macro F1: {train_metrics['macro_f1']}")
    print(f"\nVal accuracy:   {val_metrics['accuracy']}")
    print(f"Val macro F1:   {val_metrics['macro_f1']}")

    print(f"\nVal confusion matrix:")
    print(format_confusion_matrix(val_metrics["confusion_matrix"], labels))

    # Save model artifact
    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
    model_path = ARTIFACTS_DIR / "package_classifier.joblib"
    joblib.dump(model, model_path)
    print(f"\nModel saved: {model_path}")

    # Save metrics
    metrics_path = ARTIFACTS_DIR / "metrics.json"
    all_metrics = {
        "model": args.model,
        "seed": args.seed,
        "train": train_metrics,
        "val": val_metrics,
        "train_size": len(train),
        "val_size": len(val),
        "test_size": len(test),
    }
    with open(metrics_path, "w", encoding="utf-8") as f:
        json.dump(all_metrics, f, indent=2)
    print(f"Metrics saved: {metrics_path}")

    # Append to experiment log
    EXPERIMENTS_DIR.mkdir(parents=True, exist_ok=True)
    runs_path = EXPERIMENTS_DIR / "runs.csv"
    file_exists = runs_path.exists()

    run_id = str(uuid.uuid4())[:8]
    timestamp = datetime.now(timezone.utc).isoformat()

    with open(runs_path, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow([
                "run_id", "timestamp", "model_name", "seed",
                "train_size", "val_size", "test_size",
                "accuracy", "macro_f1", "artifact_path", "notes",
            ])
        writer.writerow([
            run_id, timestamp, args.model, args.seed,
            len(train), len(val), len(test),
            val_metrics["accuracy"], val_metrics["macro_f1"],
            str(model_path), args.notes,
        ])

    print(f"Run logged: {runs_path} (run_id={run_id})")
    print("\nDone.")


if __name__ == "__main__":
    main()
