"""Evaluate a trained classifier on val/test sets.

Usage:
    python -m ml.evaluate_classifier --artifact artifacts/package_classifier.joblib
"""

import argparse
import json
from pathlib import Path

import joblib

from ml.prepare_dataset import load_dataset, normalize_text, split_dataset
from ml.metrics import compute_metrics, format_confusion_matrix

ROOT = Path(__file__).resolve().parent.parent
ARTIFACTS_DIR = ROOT / "artifacts"


def parse_args():
    parser = argparse.ArgumentParser(description="Evaluate the package classifier")
    parser.add_argument(
        "--artifact",
        default="artifacts/package_classifier.joblib",
        help="Path to saved model",
    )
    parser.add_argument("--seed", type=int, default=42, help="Random seed (must match training)")
    return parser.parse_args()


def main():
    args = parse_args()
    model_path = Path(args.artifact)
    if not model_path.is_absolute():
        model_path = ROOT / model_path

    print("=" * 50)
    print(f"Evaluating: {model_path.name}")
    print("=" * 50)

    model = joblib.load(model_path)
    print("Model loaded.")

    # Prepare data with same seed
    rows = load_dataset()
    for row in rows:
        row["text_normalized"] = normalize_text(row["text"])

    train, val, test = split_dataset(rows, seed=args.seed)
    labels = sorted(set(r["label"] for r in rows))

    # Evaluate on val
    X_val = [r["text_normalized"] for r in val]
    y_val = [r["label"] for r in val]
    y_val_pred = model.predict(X_val)
    val_metrics = compute_metrics(y_val, y_val_pred, labels)

    print(f"\n--- Validation Set ({len(val)} examples) ---")
    print(f"Accuracy:  {val_metrics['accuracy']}")
    print(f"Macro F1:  {val_metrics['macro_f1']}")
    print(f"\nConfusion Matrix:")
    print(format_confusion_matrix(val_metrics["confusion_matrix"], labels))

    # Evaluate on test
    X_test = [r["text_normalized"] for r in test]
    y_test = [r["label"] for r in test]
    y_test_pred = model.predict(X_test)
    test_metrics = compute_metrics(y_test, y_test_pred, labels)

    print(f"\n--- Test Set ({len(test)} examples) ---")
    print(f"Accuracy:  {test_metrics['accuracy']}")
    print(f"Macro F1:  {test_metrics['macro_f1']}")
    print(f"\nConfusion Matrix:")
    print(format_confusion_matrix(test_metrics["confusion_matrix"], labels))

    # Save val predictions
    val_preds_path = ARTIFACTS_DIR / "val_predictions.jsonl"
    with open(val_preds_path, "w", encoding="utf-8") as f:
        for row, pred in zip(val, y_val_pred):
            entry = {
                "text": row["text"],
                "true_label": row["label"],
                "predicted_label": pred,
                "correct": row["label"] == pred,
            }
            f.write(json.dumps(entry) + "\n")
    print(f"\nVal predictions saved: {val_preds_path}")

    # Save updated metrics
    metrics_path = ARTIFACTS_DIR / "metrics.json"
    if metrics_path.exists():
        with open(metrics_path, encoding="utf-8") as f:
            all_metrics = json.load(f)
    else:
        all_metrics = {}

    all_metrics["val_eval"] = val_metrics
    all_metrics["test_eval"] = test_metrics

    with open(metrics_path, "w", encoding="utf-8") as f:
        json.dump(all_metrics, f, indent=2)
    print(f"Metrics updated: {metrics_path}")

    print("\nDone.")


if __name__ == "__main__":
    main()
