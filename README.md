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

| Package   | Description                              | Classes |
|-----------|------------------------------------------|---------|
| `core`    | Base classes, events, serialization, math | 5       |
| `engine`  | Game objects, sprites, scenes, cameras    | 8       |
| `physics` | Rigid bodies, colliders, physics world    | 6       |
| `ui`      | Widgets, buttons, panels, HUD elements   | 6       |
| `audio`   | Sound playback, music, spatial audio      | 4       |

Total: 29 classes. See [docs/TAXONOMY.md](docs/TAXONOMY.md) for the full class inventory and inheritance tree.

## Project Structure

```
graph-rag-example/
  data/
    apiData/            # Raw API JSON docs (5 packages)
    cleanApiData/       # Cleaned API docs (HTML stripped)
    guideData/          # Markdown guides (18 files across 5 packages)
    forumData.json      # Fictional support threads (20+ threads)
    forumTestQuestions.json  # Evaluation test questions
    classifierDataset.jsonl  # Labeled examples for ML classifier
  ingestion/
    clean_api_docs.py   # HTML stripping and normalization
    main.py             # Graph ingestion pipeline
    neo4j_handler.py    # Neo4j write operations
    embedding_cache.py  # Hash-based embedding cache
    embedding_provider.py  # Configurable embedding provider
    utils.py            # Chunking, hashing, sanitization
  server/
    app.py              # Flask API (/healthz, /api/suggest-answer)
    neo4j_driver.py     # Neo4j read/query driver
    query/
      main.py           # Retrieval pipeline orchestrator
      context_builder.py   # LLM context assembly
      product_inference.py # Package classification (ML + rules)
  ml/
    prepare_dataset.py  # Dataset loading and splitting
    model.py            # TF-IDF + Logistic Regression model
    train_classifier.py # Training with artifact saving
    evaluate_classifier.py # Evaluation with metrics
    metrics.py          # Accuracy, F1, confusion matrix
  tests/                # Unit and integration tests
  scripts/              # Verification and profiling scripts
  artifacts/            # Saved model and metrics
  experiments/          # Run tracking CSV
  docs/                 # Taxonomy, failure analysis, dependencies
```

## Setup

### Prerequisites

- Python 3.10+
- Docker (for Neo4j)
- pip

### Installation

```bash
git clone <repo-url>
cd graph-rag-example
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your settings
```

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `NEO4J_URI` | `bolt://localhost:7687` | Neo4j connection URI |
| `NEO4J_USER` | `neo4j` | Neo4j username |
| `NEO4J_PASSWORD` | `changeme` | Neo4j password |
| `EMBEDDING_PROVIDER` | `local` | `openai`, `azure_openai`, or `local` |
| `OPENAI_API_KEY` | | Required if using OpenAI embeddings |
| `LLM_API_KEY` | | API key for answer generation |
| `LLM_MODEL` | `gpt-4o-mini` | LLM model for answer generation |
| `FLASK_PORT` | `5000` | Server port |

## Data

All data is synthetic and fictional. No proprietary sources were used.

- **API docs**: 29 class definitions across 5 packages with properties, functions, configs, and events
- **Guides**: 18 markdown tutorials covering all packages
- **Forum threads**: 20+ realistic support threads with multi-post conversations
- **Classifier dataset**: 81 labeled examples balanced across 5 packages
- **Test questions**: 15+ evaluation prompts with expected packages and topics

## Ingestion

```bash
# Start Neo4j
docker-compose up -d

# Clean raw API docs (strips HTML, normalizes whitespace)
python -m ingestion.clean_api_docs

# Ingest into Neo4j graph
python -m ingestion.main
```

The ingestion pipeline:
1. Creates `Class` and `Member` nodes with package labels
2. Creates `EXTENDS`, `MIXES`, and `HAS_MEMBER` relationships
3. Chunks text and generates embeddings
4. Creates `ApiChunk` and `GuideChunk` nodes with embedding vectors
5. Creates `apiDocEmbeddings` and `guideEmbeddings` vector indexes

Verify ingestion:
```bash
python scripts/verify_ingestion.py
```

## Training the Classifier

See [TRAINING.md](TRAINING.md) for full documentation.

```bash
# Prepare dataset (load, normalize, split)
python -m ml.prepare_dataset

# Train (saves model + metrics + run log)
python -m ml.train_classifier --model logistic_tfidf --seed 42

# Evaluate (saves predictions + updated metrics)
python -m ml.evaluate_classifier --artifact artifacts/package_classifier.joblib
```

The classifier uses TF-IDF + Logistic Regression. With ~80 training examples, expect 60-70% test accuracy. See [docs/FAILURE_ANALYSIS.md](docs/FAILURE_ANALYSIS.md) for detailed error analysis.

## Running the Server

```bash
python -m server.app
```

### Endpoints

**Health check:**
```bash
curl http://localhost:5000/healthz
```

**Generate answer:**
```bash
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

Response:
```json
{
  "answer": "...",
  "package": "engine",
  "sources": {
    "api_chunks": 5,
    "guide_chunks": 3,
    "related_classes": 2
  }
}
```

## Verification

```bash
# Check repo structure
bash scripts/verify_structure.sh

# Validate all datasets
python scripts/verify_data.py

# Run tests
pytest tests/ -v

# Verify all Python files compile
python -c "import py_compile, glob; [py_compile.compile(f, doraise=True) for f in glob.glob('**/*.py', recursive=True) if '__pycache__' not in f]; print('ok')"

# Profile key operations
python scripts/profile_operations.py
```

## Artifacts

After training, the following artifacts are produced:

| File | Description |
|------|-------------|
| `artifacts/package_classifier.joblib` | Trained classifier model |
| `artifacts/metrics.json` | Accuracy, F1, confusion matrices |
| `artifacts/val_predictions.jsonl` | Per-example validation predictions |
| `experiments/runs.csv` | Experiment run log with hyperparameters |

## Limitations

- **Small dataset**: 81 training examples; a production system would need 500+ per class
- **TF-IDF baseline**: No semantic understanding; bag-of-words model
- **Single package classification**: Cross-package queries default to one label
- **Local embedding provider**: Random vectors for offline testing; real embeddings require API key
- **No authentication**: Flask server has no auth; intended for local development only

## Future Improvements

- Expand training dataset with paraphrased and synthetic examples
- Replace TF-IDF with sentence transformer embeddings
- Add multi-label classification for cross-package queries
- Implement streaming LLM responses
- Add evaluation metrics for retrieval quality (MRR, recall@k)
- Build a simple web UI for interactive Q&A

## License

MIT. See [LICENSE](LICENSE).

See [docs/DEPENDENCIES.md](docs/DEPENDENCIES.md) for third-party dependency audit.
