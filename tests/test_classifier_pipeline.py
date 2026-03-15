"""Tests for the classifier pipeline: dataset, model, training, and inference."""

from ml.prepare_dataset import load_dataset, normalize_text, split_dataset
from ml.model import create_model
from ml.metrics import compute_metrics, format_confusion_matrix
from server.query.product_inference import infer_package_rules


class TestDatasetLoading:
    def test_loads_dataset(self):
        rows = load_dataset()
        assert len(rows) >= 60
        assert all("text" in r and "label" in r for r in rows)

    def test_labels_are_valid(self):
        rows = load_dataset()
        valid = {"core", "engine", "physics", "ui", "audio"}
        for r in rows:
            assert r["label"] in valid, f"Invalid label: {r['label']}"


class TestNormalization:
    def test_lowercases(self):
        assert normalize_text("Hello WORLD") == "hello world"

    def test_strips_punctuation(self):
        assert normalize_text("test! @foo#bar") == "test foo bar"

    def test_collapses_whitespace(self):
        assert normalize_text("  a   b  ") == "a b"


class TestSplit:
    def test_split_sizes(self):
        rows = load_dataset()
        for r in rows:
            r["text_normalized"] = normalize_text(r["text"])
        train, val, test = split_dataset(rows, seed=42)
        assert len(train) > 0
        assert len(val) > 0
        assert len(test) > 0
        assert len(train) + len(val) + len(test) == len(rows)

    def test_deterministic(self):
        rows = load_dataset()
        for r in rows:
            r["text_normalized"] = normalize_text(r["text"])
        t1, v1, te1 = split_dataset(rows, seed=42)
        t2, v2, te2 = split_dataset(rows, seed=42)
        assert [r["text"] for r in t1] == [r["text"] for r in t2]


class TestModelTrainEval:
    def test_train_and_predict(self):
        rows = load_dataset()
        for r in rows:
            r["text_normalized"] = normalize_text(r["text"])
        train, val, _ = split_dataset(rows, seed=42)

        X_train = [r["text_normalized"] for r in train]
        y_train = [r["label"] for r in train]
        X_val = [r["text_normalized"] for r in val]

        model = create_model(seed=42)
        model.fit(X_train, y_train)
        preds = model.predict(X_val)

        assert len(preds) == len(X_val)
        valid = {"core", "engine", "physics", "ui", "audio"}
        assert all(p in valid for p in preds)


class TestMetrics:
    def test_compute_metrics(self):
        y_true = ["a", "b", "a", "b"]
        y_pred = ["a", "b", "b", "b"]
        m = compute_metrics(y_true, y_pred, labels=["a", "b"])
        assert 0 <= m["accuracy"] <= 1
        assert 0 <= m["macro_f1"] <= 1
        assert len(m["confusion_matrix"]) == 2

    def test_format_confusion_matrix(self):
        cm = [[3, 1], [0, 4]]
        output = format_confusion_matrix(cm, ["a", "b"])
        assert "a" in output
        assert "b" in output


class TestProductInference:
    def test_rules_engine(self):
        assert infer_package_rules("sprite animation") == "engine"
        assert infer_package_rules("rigid body collision") == "physics"
        assert infer_package_rules("button click handler") == "ui"
        assert infer_package_rules("music crossfade") == "audio"
        assert infer_package_rules("event emitter listener") == "core"

    def test_fallback_to_core(self):
        assert infer_package_rules("something completely unrelated") == "core"
