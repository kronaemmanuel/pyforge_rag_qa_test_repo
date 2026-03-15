"""Package inference module — determines which PyForge package a query is about.

Supports a rules-based fallback and an optional trained classifier.
"""

import logging
import os
from pathlib import Path

logger = logging.getLogger(__name__)

PACKAGE_KEYWORDS = {
    "core": [
        "base", "eventemitter", "event", "listener", "emit", "serializable",
        "serialize", "json", "vector2", "vector", "resourcemanager", "resource",
        "asset", "preload", "cache",
    ],
    "engine": [
        "gameobject", "sprite", "animatedsprite", "animation", "scene", "camera",
        "tilemap", "tile", "particleemitter", "particle", "transform",
        "render", "frame", "zoom", "follow",
    ],
    "physics": [
        "physicsworld", "rigidbody", "rigid", "collider", "boxcollider",
        "circlecollider", "collision", "gravity", "force", "impulse",
        "velocity", "mass", "friction", "raycast", "trigger",
    ],
    "ui": [
        "widget", "button", "panel", "label", "textinput", "hud",
        "click", "hover", "menu", "form", "input", "health bar",
        "ui", "interface", "layout",
    ],
    "audio": [
        "audiomanager", "sound", "music", "spatialaudio", "spatial",
        "volume", "crossfade", "mute", "playback", "audio",
        "listener", "pitch",
    ],
}

ROOT = Path(__file__).resolve().parent.parent.parent
ARTIFACT_PATH = ROOT / "artifacts" / "package_classifier.joblib"


def infer_package_rules(text: str) -> str:
    """Infer package using keyword matching. Returns the best-matching package."""
    text_lower = text.lower()
    scores = {}
    for package, keywords in PACKAGE_KEYWORDS.items():
        score = sum(1 for kw in keywords if kw in text_lower)
        scores[package] = score

    best = max(scores, key=scores.get)
    if scores[best] == 0:
        return "core"  # default fallback
    return best


def infer_package_model(text: str) -> str | None:
    """Infer package using the trained classifier, if available."""
    if not ARTIFACT_PATH.exists():
        return None
    try:
        import joblib
        model = joblib.load(ARTIFACT_PATH)
        prediction = model.predict([text])
        return prediction[0]
    except Exception as exc:
        logger.warning("Model inference failed: %s", exc)
        return None


def infer_package(text: str) -> str:
    """Infer the PyForge package for a query.

    Uses the trained classifier if available, otherwise falls back to rules.
    """
    model_result = infer_package_model(text)
    if model_result:
        logger.info("Package inferred by model: %s", model_result)
        return model_result

    rules_result = infer_package_rules(text)
    logger.info("Package inferred by rules: %s", rules_result)
    return rules_result
