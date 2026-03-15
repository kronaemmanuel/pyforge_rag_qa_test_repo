# Classifier Training and Evaluation

This document covers the package classifier component of the PyForge Graph RAG project.

## Overview

The classifier predicts which PyForge package (core, engine, physics, ui, audio) a user question is about. This enables the retrieval pipeline to search the correct subset of the knowledge graph.

**Model:** TF-IDF + Logistic Regression (scikit-learn pipeline)

## Prerequisites

```bash
pip install -r requirements.txt
```

Required packages: `scikit-learn`, `joblib`, `numpy`

## Dataset

Source: `data/classifierDataset.jsonl`

Each line is a JSON object with:
- `text`: the user question
- `label`: the target package (core, engine, physics, ui, audio)
- `source`: origin of the example
- `title`: short description

The dataset contains ~80 examples, balanced across 5 labels.

## Workflow

### 1. Prepare dataset

```bash
python -m ml.prepare_dataset
```

This loads the JSONL file, normalizes text, and splits into train/val/test (70/15/15) using stratified sampling with seed 42.

### 2. Train

```bash
python -m ml.train_classifier --model logistic_tfidf --seed 42
```

Options:
- `--model`: model name tag (default: `logistic_tfidf`)
- `--seed`: random seed (default: 42)
- `--max-features`: TF-IDF vocabulary size (default: 5000)
- `--C`: regularization strength (default: 1.0)
- `--notes`: free-text notes for the run log

Outputs:
- `artifacts/package_classifier.joblib` — saved model
- `artifacts/metrics.json` — accuracy and F1 metrics
- `experiments/runs.csv` — appended run log entry

### 3. Evaluate

```bash
python -m ml.evaluate_classifier --artifact artifacts/package_classifier.joblib
```

Outputs:
- `artifacts/val_predictions.jsonl` — per-example predictions
- Updated `artifacts/metrics.json` with test set metrics
- Confusion matrix printed to stdout

## Interpreting Results

- **Accuracy** measures exact-match prediction correctness
- **Macro F1** averages per-class F1, treating all packages equally
- **Confusion matrix** shows which packages get confused with each other

With the current small dataset (~80 examples), expect:
- Train accuracy ~100% (model memorizes training set)
- Val/test accuracy 30-70% (high variance due to small sample size)

This is expected and honest. A production system would need 500+ labeled examples per class.

## Experiment Tracking

Every training run appends a row to `experiments/runs.csv` with:
- run_id, timestamp, model_name, seed
- train/val/test sizes
- accuracy, macro_f1
- artifact_path, notes

## Reproducibility

- **Python version:** 3.10+
- **Random seed:** Controls dataset split and model initialization
- **Determinism:** Results should be identical across runs with the same seed on the same platform. Minor floating-point differences are possible across different CPU architectures or scikit-learn versions.

## Known Limitations

- Small dataset: ~80 examples total, ~15 per class
- No hyperparameter tuning (single configuration)
- TF-IDF is bag-of-words and does not capture word order or semantics
- Cross-package queries (e.g., "play sound on collision") default to one label
- Model may not generalize to queries phrased very differently from training data
