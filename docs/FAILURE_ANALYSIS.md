# Failure Analysis

This document examines concrete failures from the classifier and retrieval system.

## Classifier Failures

Analysis based on actual validation predictions in `artifacts/val_predictions.jsonl`.

### Observed Confusions

| True Label | Predicted | Example Query | Likely Cause |
|------------|-----------|---------------|--------------|
| engine | physics | "Adding a transform hierarchy so child objects move with parents" | "transform" appears in physics context too |
| audio | physics | "How to make footstep sounds get louder as enemy approaches?" | "enemy" and "approaches" share vocabulary with physics |
| core | engine | "What is the best way to calculate distance between two positions?" | Distance/position terminology overlaps with engine |
| engine | ui | "How to animate a character walking using AnimatedSprite frames?" | "character" may appear in UI training examples |
| physics | engine | "How to set up one-way platforms using triggers?" | "platforms" more common in engine context |
| ui | core | "How to anchor HUD elements to screen corners?" | "elements" is generic; "anchor" not strongly UI-specific in TF-IDF |
| audio | core | "How to preload all sound assets before starting the game?" | "preload" and "assets" strongly associated with ResourceManager (core) |

### Root Causes

1. **Small training set**: With ~15 examples per class, the TF-IDF vocabulary is sparse. Many discriminative terms appear only once or twice.

2. **Cross-package vocabulary overlap**: Terms like "transform," "position," "preload," and "element" appear naturally across multiple packages.

3. **No semantic understanding**: TF-IDF treats text as a bag of words. It cannot understand that "footstep sounds getting louder" is an audio concept despite the word "approaches" relating to physics.

### Concrete Failure Example

**Query:** "How to preload all sound assets before starting the game?"
**True label:** audio
**Predicted:** core

**Why:** The word "preload" appears heavily in core package training data (ResourceManager.preload). The word "assets" also maps to core (ResourceManager). Despite "sound" being an audio keyword, TF-IDF weights "preload" and "assets" more heavily because they are rarer and more discriminative — but they discriminate toward the wrong class in this context.

## Retrieval System Observations

### Expected Failure Modes

1. **Ambiguous cross-package queries**: "How do I play a sound when two objects collide?" requires physics (collision) and audio (sound) context. The system picks one package and may miss the other.

2. **Paraphrased queries**: Questions using informal language ("my thing falls through the floor") may not match technical API documentation chunks well in vector search.

3. **Multi-hop reasoning**: Questions requiring knowledge of inheritance chains (e.g., "what events can I listen for on an AnimatedSprite?") need graph traversal beyond direct chunk retrieval.

## Improvement Suggestions

- Increase training data to 500+ examples per class
- Use sentence embeddings instead of TF-IDF for better semantic matching
- Multi-label classification for cross-package queries
- Hybrid retrieval: combine vector search results across multiple packages when confidence is low
