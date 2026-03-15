# PyForge Graph RAG Example

A sample project demonstrating **Graph RAG** (Retrieval-Augmented Generation) using a fictional Python game framework called **PyForge**.

> **Disclaimer:** PyForge is entirely fictional. All API data, guide content, forum threads, and class hierarchies in this repository are synthetic and original. No proprietary code or data from any company is included. See [NOTICE.md](NOTICE.md) for details.

## Overview

This project builds a knowledge-backed Q&A assistant that can answer developer questions about the PyForge framework by:

1. **Ingesting** structured API docs, markdown guides, and forum threads into a Neo4j graph database
2. **Embedding** text chunks for vector similarity search
3. **Retrieving** relevant context via hybrid graph + vector queries
4. **Classifying** incoming questions to the correct PyForge package using a trained ML model
5. **Generating** answers with an LLM grounded in retrieved context

## Architecture

```
 User Question
       |
       v
 [Package Classifier] ──> inferred package label
       |
       v
 [Embedding] ──> query vector
       |
       v
 [Neo4j Vector Search] ──> relevant API chunks + guide chunks
       |
       v
 [Graph Traversal] ──> related classes, inheritance, members
       |
       v
 [Context Builder] ──> structured prompt with retrieved context
       |
       v
 [LLM] ──> grounded answer
```

## PyForge Packages

| Package   | Description                              |
|-----------|------------------------------------------|
| `core`    | Base classes, events, serialization, math |
| `engine`  | Game objects, sprites, scenes, cameras    |
| `physics` | Rigid bodies, colliders, physics world    |
| `ui`      | Widgets, buttons, panels, HUD elements   |
| `audio`   | Sound playback, music, spatial audio      |

## Project Structure

```
graph-rag-example/
  data/           # Fictional datasets (API docs, guides, forum, classifier)
  ingestion/      # Data cleaning and Neo4j graph construction
  server/         # Flask API and retrieval query pipeline
  ml/             # Package classifier (train, evaluate, predict)
  tests/          # Unit and integration tests
  scripts/        # Verification and validation scripts
  artifacts/      # Saved model artifacts and metrics
  experiments/    # Experiment run tracking
```

## Quick Start

```bash
# 1. Clone and install
git clone <repo-url>
cd graph-rag-example
pip install -r requirements.txt

# 2. Copy environment config
cp .env.example .env
# Edit .env with your Neo4j credentials and API keys

# 3. Start Neo4j
docker-compose up -d

# 4. Clean and ingest data
python -m ingestion.clean_api_docs
python -m ingestion.main

# 5. Train classifier
python -m ml.prepare_dataset
python -m ml.train_classifier --model logistic_tfidf --seed 42
python -m ml.evaluate_classifier --artifact artifacts/package_classifier.joblib

# 6. Start server
python -m server.app

# 7. Test health check
curl http://localhost:5000/healthz

# 8. Test answer generation
curl -X POST http://localhost:5000/api/suggest-answer \
  -H "Content-Type: application/json" \
  -d '{
    "title": "How to animate a sprite?",
    "posts": [
      {
        "author": "dev_user",
        "content": "I have a Sprite on screen but I want to add walk animation frames. How do I use AnimatedSprite?"
      }
    ]
  }'
```

## License

MIT. See [LICENSE](LICENSE).
