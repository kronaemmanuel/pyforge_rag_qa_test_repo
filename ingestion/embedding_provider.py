"""Configurable embedding provider abstraction.

Supports: openai, azure_openai, local (random vectors for offline testing).
Selected via EMBEDDING_PROVIDER environment variable.
"""

import os
import logging
import random

logger = logging.getLogger(__name__)


class EmbeddingProvider:
    """Generate text embeddings using the configured provider."""

    def __init__(self, provider: str = None, dimensions: int = 1536):
        self.provider = provider or os.getenv("EMBEDDING_PROVIDER", "local")
        self.dimensions = dimensions
        self._client = None

        if self.provider == "openai":
            self._init_openai()
        elif self.provider == "azure_openai":
            self._init_azure_openai()
        elif self.provider == "local":
            logger.info("Using local random embedding provider (offline mode).")
        else:
            raise ValueError(f"Unknown embedding provider: {self.provider}")

    def _init_openai(self):
        import openai

        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY is required for openai provider")
        self._client = openai.OpenAI(api_key=api_key)
        self._model = os.getenv("OPENAI_EMBEDDING_MODEL", "text-embedding-3-small")
        logger.info("OpenAI embedding provider initialized (model=%s).", self._model)

    def _init_azure_openai(self):
        import openai

        api_key = os.getenv("AZURE_OPENAI_API_KEY")
        endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
        if not api_key or not endpoint:
            raise ValueError("AZURE_OPENAI_API_KEY and AZURE_OPENAI_ENDPOINT are required")
        self._client = openai.AzureOpenAI(
            api_key=api_key,
            azure_endpoint=endpoint,
            api_version="2024-02-01",
        )
        self._model = os.getenv("AZURE_OPENAI_DEPLOYMENT", "text-embedding-3-small")
        logger.info("Azure OpenAI embedding provider initialized.")

    def embed(self, text: str) -> list[float]:
        """Generate an embedding vector for a single text string."""
        if self.provider == "local":
            return self._local_embed(text)

        response = self._client.embeddings.create(
            input=[text],
            model=self._model,
        )
        return response.data[0].embedding

    def embed_batch(self, texts: list[str]) -> list[list[float]]:
        """Generate embeddings for a batch of texts."""
        if self.provider == "local":
            return [self._local_embed(t) for t in texts]

        response = self._client.embeddings.create(
            input=texts,
            model=self._model,
        )
        return [item.embedding for item in sorted(response.data, key=lambda x: x.index)]

    def _local_embed(self, text: str) -> list[float]:
        """Generate a deterministic pseudo-random vector based on text content."""
        seed = sum(ord(c) for c in text) % (2**31)
        rng = random.Random(seed)
        vec = [rng.gauss(0, 1) for _ in range(self.dimensions)]
        # Normalize
        magnitude = sum(v * v for v in vec) ** 0.5
        if magnitude > 0:
            vec = [v / magnitude for v in vec]
        return vec
