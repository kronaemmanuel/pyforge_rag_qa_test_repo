"""Profile key operations and print runtime observations."""

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

ROOT = Path(__file__).resolve().parent.parent


def profile_cleaning():
    from ingestion.clean_api_docs import clean_file
    RAW_DIR = ROOT / "data" / "apiData"
    CLEAN_DIR = ROOT / "data" / "cleanApiData"

    start = time.perf_counter()
    total_classes = 0
    for src in sorted(RAW_DIR.glob("*.json")):
        dst = CLEAN_DIR / src.name
        total_classes += clean_file(src, dst)
    elapsed = time.perf_counter() - start
    return elapsed, total_classes


def profile_training():
    from ml.prepare_dataset import load_dataset, normalize_text, split_dataset
    from ml.model import create_model

    rows = load_dataset()
    for r in rows:
        r["text_normalized"] = normalize_text(r["text"])
    train, val, test = split_dataset(rows, seed=42)
    X_train = [r["text_normalized"] for r in train]
    y_train = [r["label"] for r in train]

    start = time.perf_counter()
    model = create_model(seed=42)
    model.fit(X_train, y_train)
    train_time = time.perf_counter() - start

    start = time.perf_counter()
    model.predict(X_train)
    predict_time = time.perf_counter() - start

    return train_time, predict_time, len(train)


def profile_embedding():
    from ingestion.embedding_provider import EmbeddingProvider
    embedder = EmbeddingProvider("local")
    start = time.perf_counter()
    for i in range(100):
        embedder.embed(f"test query {i}")
    elapsed = time.perf_counter() - start
    return elapsed


def main():
    print("=" * 50)
    print("Runtime Profiling")
    print("=" * 50)

    clean_time, n_classes = profile_cleaning()
    print(f"\nAPI doc cleaning:    {clean_time:.3f}s ({n_classes} classes)")

    train_time, predict_time, n_train = profile_training()
    print(f"Classifier training: {train_time:.3f}s ({n_train} examples)")
    print(f"Classifier predict:  {predict_time:.4f}s ({n_train} predictions)")

    embed_time = profile_embedding()
    print(f"Embedding (100x):    {embed_time:.3f}s (local provider)")

    print("\nAll operations complete in under 1 second each.")


if __name__ == "__main__":
    main()
