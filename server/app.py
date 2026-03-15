"""Flask API server for the PyForge support assistant.

Endpoints:
    GET  /healthz             — Health check
    POST /api/suggest-answer  — Generate an answer for a support thread
"""

import logging
import os
import traceback

from flask import Flask, jsonify, request
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

app = Flask(__name__)

_pipeline = None


def get_pipeline():
    """Lazy-initialize the query pipeline."""
    global _pipeline
    if _pipeline is None:
        from server.neo4j_driver import Neo4jDriver
        from ingestion.embedding_provider import EmbeddingProvider
        from server.query.main import QueryPipeline

        driver = Neo4jDriver.from_env()
        embedder = EmbeddingProvider()
        _pipeline = QueryPipeline(driver, embedder)
        logger.info("Query pipeline initialized.")
    return _pipeline


@app.route("/healthz", methods=["GET"])
def healthz():
    """Health check endpoint."""
    return jsonify({"status": "ok", "service": "pyforge-rag"})


@app.route("/api/suggest-answer", methods=["POST"])
def suggest_answer():
    """Generate an answer for a support thread.

    Expected JSON body:
    {
        "title": "Thread title",
        "posts": [
            {"author": "user1", "content": "Question text..."},
            {"author": "user2", "content": "Follow-up..."}
        ]
    }
    """
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Request body must be JSON"}), 400

    posts = data.get("posts")
    if not posts or not isinstance(posts, list):
        return jsonify({"error": "'posts' must be a non-empty list"}), 400

    for i, post in enumerate(posts):
        if not isinstance(post, dict) or "content" not in post:
            return jsonify({"error": f"posts[{i}] must have 'content' field"}), 400

    try:
        pipeline = get_pipeline()
        result = pipeline.answer(data)
        return jsonify(result)
    except Exception as exc:
        logger.error("Error generating answer: %s\n%s", exc, traceback.format_exc())
        return jsonify({"error": "Internal server error"}), 500


def main():
    port = int(os.getenv("FLASK_PORT", "5000"))
    debug = os.getenv("FLASK_DEBUG", "false").lower() == "true"
    logger.info("Starting PyForge RAG server on port %d", port)
    app.run(host="0.0.0.0", port=port, debug=debug)


if __name__ == "__main__":
    main()
