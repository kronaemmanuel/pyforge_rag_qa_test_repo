#!/usr/bin/env bash
# Verify that all required files and directories exist in the repo.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

ERRORS=0

check() {
    local path="$1"
    local desc="$2"
    if [ -e "$ROOT/$path" ]; then
        echo "  OK:   $desc ($path)"
    else
        echo "  FAIL: $desc ($path)"
        ERRORS=$((ERRORS + 1))
    fi
}

echo "============================================================"
echo "PyForge Repository Structure Verification"
echo "============================================================"

echo ""
echo "--- Top-level files ---"
check "README.md"           "Project readme"
check "LICENSE"              "License file"
check "NOTICE.md"            "Publication notice"
check ".gitignore"           "Git ignore"
check ".env.example"         "Env example"
check "requirements.txt"     "Python dependencies"
check "docker-compose.yml"   "Docker compose"

echo ""
echo "--- Data directories ---"
check "data/apiData"                  "Raw API data"
check "data/cleanApiData"             "Cleaned API data"
check "data/guideData/core"           "Core guides"
check "data/guideData/engine"         "Engine guides"
check "data/guideData/physics"        "Physics guides"
check "data/guideData/ui"             "UI guides"
check "data/guideData/audio"          "Audio guides"

echo ""
echo "--- Data files ---"
check "data/apiData/core_1.0.0.json"     "Core API JSON"
check "data/apiData/engine_1.0.0.json"   "Engine API JSON"
check "data/apiData/physics_1.0.0.json"  "Physics API JSON"
check "data/apiData/ui_1.0.0.json"       "UI API JSON"
check "data/apiData/audio_1.0.0.json"    "Audio API JSON"
check "data/forumData.json"              "Forum data"
check "data/forumTestQuestions.json"      "Test questions"
check "data/classifierDataset.jsonl"     "Classifier dataset"

echo ""
echo "--- Ingestion module ---"
check "ingestion/__init__.py"         "Ingestion init"
check "ingestion/main.py"            "Ingestion main"
check "ingestion/clean_api_docs.py"  "API doc cleaner"
check "ingestion/neo4j_handler.py"   "Neo4j handler"
check "ingestion/embedding_cache.py" "Embedding cache"
check "ingestion/utils.py"           "Ingestion utils"

echo ""
echo "--- Server module ---"
check "server/__init__.py"                "Server init"
check "server/app.py"                     "Flask app"
check "server/neo4j_driver.py"            "Neo4j driver"
check "server/query/__init__.py"          "Query init"
check "server/query/main.py"             "Query main"
check "server/query/context_builder.py"  "Context builder"
check "server/query/product_inference.py" "Product inference"

echo ""
echo "--- ML module ---"
check "ml/__init__.py"               "ML init"
check "ml/prepare_dataset.py"       "Dataset prep"
check "ml/model.py"                  "Model definition"
check "ml/train_classifier.py"      "Training script"
check "ml/evaluate_classifier.py"   "Evaluation script"
check "ml/metrics.py"                "Metrics helpers"

echo ""
echo "--- Artifacts and experiments ---"
check "artifacts/.gitkeep"           "Artifacts dir"
check "experiments/.gitkeep"         "Experiments dir"

echo ""
echo "--- Scripts ---"
check "scripts/verify_structure.sh"       "Structure verifier"
check "scripts/verify_data.py"            "Data verifier"
check "scripts/verify_context_builder.py" "Context builder verifier"

echo ""
echo "--- Tests ---"
check "tests/test_utils.py"                "Utils tests"
check "tests/test_clean_api_docs.py"       "Clean API tests"
check "tests/test_neo4j_handler.py"        "Neo4j handler tests"
check "tests/test_context_builder.py"      "Context builder tests"
check "tests/test_classifier_pipeline.py"  "Classifier tests"

echo ""
echo "============================================================"
if [ "$ERRORS" -gt 0 ]; then
    echo "FAILED: $ERRORS path(s) missing"
    exit 1
else
    echo "ALL STRUCTURE CHECKS PASSED"
    exit 0
fi
