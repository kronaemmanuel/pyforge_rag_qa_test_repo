"""Baseline package classifier model: TF-IDF + Logistic Regression.

This module defines the model pipeline used for classifying user queries
into PyForge packages (core, engine, physics, ui, audio).
"""

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline


def create_model(
    max_features: int = 5000,
    ngram_range: tuple = (1, 2),
    C: float = 1.0,
    seed: int = 42,
) -> Pipeline:
    """Create a TF-IDF + Logistic Regression classification pipeline.

    Args:
        max_features: Maximum number of TF-IDF features.
        ngram_range: N-gram range for the vectorizer.
        C: Regularization parameter for logistic regression.
        seed: Random seed for reproducibility.

    Returns:
        A scikit-learn Pipeline ready for fit/predict.
    """
    pipeline = Pipeline([
        ("tfidf", TfidfVectorizer(
            max_features=max_features,
            ngram_range=ngram_range,
            sublinear_tf=True,
            strip_accents="unicode",
            token_pattern=r"(?u)\b\w+\b",
        )),
        ("clf", LogisticRegression(
            C=C,
            max_iter=1000,
            random_state=seed,
            solver="lbfgs",
            multi_class="multinomial",
        )),
    ])
    return pipeline
