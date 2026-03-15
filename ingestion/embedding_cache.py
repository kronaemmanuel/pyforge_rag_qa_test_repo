"""Hash-based embedding cache with local file fallback."""

import hashlib
import json
import logging
import os
from pathlib import Path

logger = logging.getLogger(__name__)

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CACHE_DIR = ROOT / "artifacts" / "embedding_cache"


class EmbeddingCache:
    """Simple embedding cache that stores vectors keyed by content hash.

    Supports local JSON file storage. Optionally connects to Redis if
    REDIS_URL is set in the environment.
    """

    def __init__(self, cache_dir: str | Path = None):
        self._cache_dir = Path(cache_dir) if cache_dir else DEFAULT_CACHE_DIR
        self._cache_dir.mkdir(parents=True, exist_ok=True)
        self._memory: dict[str, list[float]] = {}
        self._redis = None

        redis_url = os.getenv("REDIS_URL")
        if redis_url:
            try:
                import redis
                self._redis = redis.from_url(redis_url)
                logger.info("Connected to Redis for embedding cache.")
            except Exception as exc:
                logger.warning("Redis unavailable, falling back to local: %s", exc)

    @staticmethod
    def _hash_key(text: str) -> str:
        return hashlib.sha256(text.encode("utf-8")).hexdigest()

    def has(self, text: str) -> bool:
        """Check whether an embedding exists for the given text."""
        key = self._hash_key(text)
        if key in self._memory:
            return True
        if self._redis:
            return self._redis.exists(f"emb:{key}") > 0
        return (self._cache_dir / f"{key}.json").exists()

    def get(self, text: str) -> list[float] | None:
        """Retrieve a cached embedding, or None if not found."""
        key = self._hash_key(text)

        if key in self._memory:
            return self._memory[key]

        if self._redis:
            raw = self._redis.get(f"emb:{key}")
            if raw:
                vec = json.loads(raw)
                self._memory[key] = vec
                return vec

        fpath = self._cache_dir / f"{key}.json"
        if fpath.exists():
            with open(fpath, encoding="utf-8") as f:
                vec = json.load(f)
            self._memory[key] = vec
            return vec

        return None

    def set(self, text: str, vector: list[float]) -> None:
        """Store an embedding vector."""
        key = self._hash_key(text)
        self._memory[key] = vector

        if self._redis:
            self._redis.set(f"emb:{key}", json.dumps(vector))

        fpath = self._cache_dir / f"{key}.json"
        with open(fpath, "w", encoding="utf-8") as f:
            json.dump(vector, f)

    def clear(self) -> None:
        """Clear the in-memory cache and optionally local files."""
        self._memory.clear()
        for fpath in self._cache_dir.glob("*.json"):
            fpath.unlink()
        logger.info("Embedding cache cleared.")
