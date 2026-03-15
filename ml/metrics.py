"""Metrics utilities for the classifier pipeline."""

from sklearn.metrics import accuracy_score, f1_score, confusion_matrix


def compute_metrics(y_true: list, y_pred: list, labels: list = None) -> dict:
    """Compute accuracy, macro F1, and confusion matrix."""
    acc = accuracy_score(y_true, y_pred)
    f1 = f1_score(y_true, y_pred, average="macro", labels=labels)
    cm = confusion_matrix(y_true, y_pred, labels=labels).tolist()

    return {
        "accuracy": round(acc, 4),
        "macro_f1": round(f1, 4),
        "confusion_matrix": cm,
        "labels": labels or sorted(set(y_true)),
    }


def format_confusion_matrix(cm: list[list[int]], labels: list[str]) -> str:
    """Format a confusion matrix as a readable string."""
    col_width = max(len(l) for l in labels) + 2
    header = " " * col_width + "".join(l.rjust(col_width) for l in labels)
    lines = [header]
    for i, row in enumerate(cm):
        line = labels[i].ljust(col_width) + "".join(str(v).rjust(col_width) for v in row)
        lines.append(line)
    return "\n".join(lines)
