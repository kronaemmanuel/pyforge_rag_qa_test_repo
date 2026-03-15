"""Quick verification of the context builder and product inference modules."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from server.query.context_builder import build_context
from server.query.product_inference import infer_package_rules

# Test inference
test_cases = [
    ("How do I create a sprite animation?", "engine"),
    ("RigidBody falls through the floor", "physics"),
    ("How to add a health bar HUD?", "ui"),
    ("Music crossfade sounds clipped", "audio"),
    ("EventEmitter fires callback twice", "core"),
]

print("=== Package Inference (rules) ===")
all_ok = True
for text, expected in test_cases:
    result = infer_package_rules(text)
    ok = result == expected
    status = "OK" if ok else "FAIL"
    print(f"  {status}: '{text[:50]}' -> {result} (expected {expected})")
    if not ok:
        all_ok = False

# Test context builder
print("\n=== Context Builder ===")
msgs = build_context(
    question="How do I create a sprite?",
    package="engine",
    api_chunks=[{"text": "Sprite renders a static image", "score": 0.9}],
    guide_chunks=[{"text": "Sprites and Animation guide", "score": 0.85}],
    related_classes=[{"name": "GameObject", "rel_type": "EXTENDS"}],
)

print(f"  Messages count: {len(msgs)}")
print(f"  System prompt present: {msgs[0]['role'] == 'system'}")
print(f"  Question is last: {msgs[-1]['content'] == 'How do I create a sprite?'}")

print("\nDone.")
