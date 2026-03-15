"""Main ingestion pipeline — loads cleaned API docs and guides into Neo4j.

Usage:
    python -m ingestion.main

Requires NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD environment variables.
Set EMBEDDING_PROVIDER=local for offline mode.
"""

import json
import logging
import os
from pathlib import Path

from dotenv import load_dotenv

from ingestion.embedding_cache import EmbeddingCache
from ingestion.embedding_provider import EmbeddingProvider
from ingestion.neo4j_handler import Neo4jHandler
from ingestion.utils import chunk_text, sanitize_id, hash_text

load_dotenv()

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

ROOT = Path(__file__).resolve().parent.parent
CLEAN_API_DIR = ROOT / "data" / "cleanApiData"
GUIDE_DIR = ROOT / "data" / "guideData"

PACKAGE_NAMES = ["core", "engine", "physics", "ui", "audio"]


def ingest_api_docs(handler: Neo4jHandler, embedder: EmbeddingProvider, cache: EmbeddingCache):
    """Ingest cleaned API JSON files into the graph."""
    logger.info("=== Ingesting API docs ===")

    for pkg in PACKAGE_NAMES:
        fpath = CLEAN_API_DIR / f"{pkg}_1.0.0.json"
        if not fpath.exists():
            logger.warning("Missing %s, skipping.", fpath)
            continue

        with open(fpath, encoding="utf-8") as f:
            data = json.load(f)

        classes = data.get("classes", [])
        logger.info("  Package %s: %d classes", pkg, len(classes))

        for cls in classes:
            class_name = cls["name"]
            class_id = sanitize_id(f"{pkg}_{class_name}")
            desc = cls.get("classDescription", cls.get("description", ""))

            # Create class node
            handler.merge_node("Class", "class_id", {
                "class_id": class_id,
                "name": class_name,
                "package": pkg,
                "modulePath": cls.get("modulePath", ""),
                "description": desc,
            })

            # Add package label
            handler.add_label("Class", "class_id", class_id, pkg.capitalize())

            # Create member nodes
            for member_type in ("properties", "functions", "configs", "events"):
                for member in cls.get(member_type, []):
                    member_name = member.get("name", "")
                    member_id = sanitize_id(f"{class_id}_{member_type}_{member_name}")
                    handler.merge_node("Member", "member_id", {
                        "member_id": member_id,
                        "name": member_name,
                        "member_type": member_type,
                        "description": member.get("description", ""),
                        "parent_class": class_name,
                    })
                    handler.create_relationship(
                        "Class", "class_id", class_id,
                        "Member", "member_id", member_id,
                        "HAS_MEMBER",
                    )

            # Create extends relationship
            extends = cls.get("extends")
            if extends:
                parent_id = sanitize_id(f"{pkg}_{extends}")
                handler.create_relationship(
                    "Class", "class_id", class_id,
                    "Class", "class_id", parent_id,
                    "EXTENDS",
                )

            # Create mixin relationships
            for mixin in cls.get("mixes", []):
                mixin_id = sanitize_id(f"core_{mixin}")
                handler.create_relationship(
                    "Class", "class_id", class_id,
                    "Class", "class_id", mixin_id,
                    "MIXES",
                )

            # Chunk and embed class description + members
            full_text = f"{class_name}\n{desc}\n"
            for mt in ("properties", "functions"):
                for m in cls.get(mt, []):
                    full_text += f"{m.get('name', '')}: {m.get('description', '')}\n"

            chunks = chunk_text(full_text, chunk_size=1500, overlap=150)
            for i, chunk in enumerate(chunks):
                chunk_id = f"{class_id}_chunk_{i}"
                vec = cache.get(chunk) if cache.has(chunk) else None
                if vec is None:
                    vec = embedder.embed(chunk)
                    cache.set(chunk, vec)

                handler.merge_node("ApiChunk", "chunk_id", {
                    "chunk_id": chunk_id,
                    "text": chunk,
                    "package": pkg,
                    "class_name": class_name,
                    "chunk_index": i,
                    "embedding": vec,
                })
                handler.create_relationship(
                    "Class", "class_id", class_id,
                    "ApiChunk", "chunk_id", chunk_id,
                    "HAS_CHUNK",
                )


def ingest_guides(handler: Neo4jHandler, embedder: EmbeddingProvider, cache: EmbeddingCache):
    """Ingest guide markdown files into the graph."""
    logger.info("=== Ingesting guides ===")

    for pkg in PACKAGE_NAMES:
        pkg_dir = GUIDE_DIR / pkg
        if not pkg_dir.exists():
            continue

        for md_file in sorted(pkg_dir.glob("*.md")):
            guide_name = md_file.stem
            guide_id = sanitize_id(f"guide_{pkg}_{guide_name}")

            content = md_file.read_text(encoding="utf-8")

            handler.merge_node("Guide", "guide_id", {
                "guide_id": guide_id,
                "name": guide_name,
                "package": pkg,
                "file_path": str(md_file.relative_to(ROOT)),
            })
            handler.add_label("Guide", "guide_id", guide_id, pkg.capitalize())

            # Split on headings, then chunk
            sections = _split_on_headings(content)
            chunk_index = 0

            for section_title, section_text in sections:
                if not section_text.strip():
                    continue
                section_chunks = chunk_text(section_text, chunk_size=1500, overlap=150)

                for chunk in section_chunks:
                    chunk_id = f"{guide_id}_chunk_{chunk_index}"
                    text_with_title = f"{section_title}\n{chunk}" if section_title else chunk

                    vec = cache.get(text_with_title) if cache.has(text_with_title) else None
                    if vec is None:
                        vec = embedder.embed(text_with_title)
                        cache.set(text_with_title, vec)

                    handler.merge_node("GuideChunk", "chunk_id", {
                        "chunk_id": chunk_id,
                        "text": text_with_title,
                        "package": pkg,
                        "guide_name": guide_name,
                        "section": section_title,
                        "chunk_index": chunk_index,
                        "embedding": vec,
                    })
                    handler.create_relationship(
                        "Guide", "guide_id", guide_id,
                        "GuideChunk", "chunk_id", chunk_id,
                        "HAS_CHUNK",
                    )
                    chunk_index += 1

            logger.info("  Guide %s/%s: %d chunks", pkg, guide_name, chunk_index)


def _split_on_headings(text: str) -> list[tuple[str, str]]:
    """Split markdown text into (heading, body) pairs."""
    sections = []
    current_heading = ""
    current_lines = []

    for line in text.splitlines():
        if line.startswith("#"):
            if current_lines:
                sections.append((current_heading, "\n".join(current_lines)))
            current_heading = line.lstrip("#").strip()
            current_lines = []
        else:
            current_lines.append(line)

    if current_lines:
        sections.append((current_heading, "\n".join(current_lines)))

    return sections


def create_vector_indexes(handler: Neo4jHandler):
    """Create vector indexes for similarity search."""
    logger.info("=== Creating vector indexes ===")
    handler.create_vector_index("apiDocEmbeddings", "ApiChunk", "embedding")
    handler.create_vector_index("guideEmbeddings", "GuideChunk", "embedding")
    logger.info("Vector indexes created.")


def main():
    from neo4j import GraphDatabase

    uri = os.getenv("NEO4J_URI", "bolt://localhost:7687")
    user = os.getenv("NEO4J_USER", "neo4j")
    password = os.getenv("NEO4J_PASSWORD", "changeme")

    logger.info("Connecting to Neo4j at %s", uri)
    driver = GraphDatabase.driver(uri, auth=(user, password))
    handler = Neo4jHandler(driver)

    embedder = EmbeddingProvider()
    cache = EmbeddingCache()

    try:
        handler.clear_all()
        ingest_api_docs(handler, embedder, cache)
        ingest_guides(handler, embedder, cache)
        create_vector_indexes(handler)

        # Summary
        logger.info("=== Ingestion Summary ===")
        logger.info("  Classes: %d", handler.count_nodes("Class"))
        logger.info("  Members: %d", handler.count_nodes("Member"))
        logger.info("  API Chunks: %d", handler.count_nodes("ApiChunk"))
        logger.info("  Guides: %d", handler.count_nodes("Guide"))
        logger.info("  Guide Chunks: %d", handler.count_nodes("GuideChunk"))
        logger.info("  EXTENDS rels: %d", handler.count_relationships("EXTENDS"))
        logger.info("  MIXES rels: %d", handler.count_relationships("MIXES"))
        logger.info("  HAS_CHUNK rels: %d", handler.count_relationships("HAS_CHUNK"))
        logger.info("  HAS_MEMBER rels: %d", handler.count_relationships("HAS_MEMBER"))
    finally:
        handler.close()

    logger.info("Ingestion complete.")


if __name__ == "__main__":
    main()
