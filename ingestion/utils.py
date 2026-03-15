"""Utility functions for the ingestion pipeline."""

import hashlib
import re


def sanitize_id(text: str) -> str:
    """Convert arbitrary text into a URL/Neo4j-safe identifier.

    Lowercases, replaces non-alphanumeric characters with underscores,
    and collapses consecutive underscores.
    """
    result = re.sub(r"[^a-z0-9]+", "_", text.lower())
    result = result.strip("_")
    return result


def hash_text(text: str) -> str:
    """Return a deterministic SHA-256 hex digest of the input text."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def chunk_text(text: str, chunk_size: int = 2000, overlap: int = 200) -> list[str]:
    """Split text into overlapping chunks of approximately *chunk_size* characters.

    Splitting is done at the nearest whitespace boundary to avoid breaking words.
    Each subsequent chunk overlaps with the previous one by *overlap* characters.

    Returns a list of non-empty string chunks.
    """
    if not text or not text.strip():
        return []

    chunks = []
    start = 0
    length = len(text)

    while start < length:
        end = start + chunk_size

        if end >= length:
            chunks.append(text[start:].strip())
            break

        # Try to break at whitespace near the end boundary
        boundary = text.rfind(" ", start + chunk_size // 2, end + 1)
        if boundary == -1 or boundary <= start:
            boundary = end

        chunk = text[start:boundary].strip()
        if chunk:
            chunks.append(chunk)

        start = boundary - overlap
        if start <= (boundary - chunk_size):
            start = boundary

    return [c for c in chunks if c]
