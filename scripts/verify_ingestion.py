"""Verify Neo4j graph state after ingestion.

Usage:
    python scripts/verify_ingestion.py

Checks label counts, relationship counts, embedding presence,
package labels, and inheritance chains.
"""

import os
import sys
from dotenv import load_dotenv

load_dotenv()

errors = []


def check(condition, msg):
    if not condition:
        errors.append(msg)
        print(f"  FAIL: {msg}")
    else:
        print(f"  OK:   {msg}")


def main():
    from neo4j import GraphDatabase

    uri = os.getenv("NEO4J_URI", "bolt://localhost:7687")
    user = os.getenv("NEO4J_USER", "neo4j")
    password = os.getenv("NEO4J_PASSWORD", "changeme")

    driver = GraphDatabase.driver(uri, auth=(user, password))

    def query(cypher, params=None):
        with driver.session() as session:
            result = session.run(cypher, params or {})
            return [r.data() for r in result]

    print("=" * 60)
    print("Ingestion Verification")
    print("=" * 60)

    # Node counts
    print("\n--- Node counts ---")
    for label in ("Class", "Member", "ApiChunk", "Guide", "GuideChunk"):
        rows = query(f"MATCH (n:{label}) RETURN count(n) AS cnt")
        cnt = rows[0]["cnt"] if rows else 0
        check(cnt > 0, f"{label} nodes exist (count={cnt})")

    # Relationship counts
    print("\n--- Relationship counts ---")
    for rel in ("EXTENDS", "MIXES", "HAS_MEMBER", "HAS_CHUNK"):
        rows = query(f"MATCH ()-[r:{rel}]->() RETURN count(r) AS cnt")
        cnt = rows[0]["cnt"] if rows else 0
        check(cnt > 0, f"{rel} relationships exist (count={cnt})")

    # Package labels
    print("\n--- Package labels ---")
    for pkg in ("Core", "Engine", "Physics", "Ui", "Audio"):
        rows = query(f"MATCH (n:{pkg}) RETURN count(n) AS cnt")
        cnt = rows[0]["cnt"] if rows else 0
        check(cnt > 0, f"{pkg} label applied (count={cnt})")

    # Embeddings present
    print("\n--- Embeddings ---")
    rows = query("MATCH (n:ApiChunk) WHERE n.embedding IS NOT NULL RETURN count(n) AS cnt")
    cnt = rows[0]["cnt"] if rows else 0
    check(cnt > 0, f"ApiChunk nodes with embeddings (count={cnt})")

    rows = query("MATCH (n:GuideChunk) WHERE n.embedding IS NOT NULL RETURN count(n) AS cnt")
    cnt = rows[0]["cnt"] if rows else 0
    check(cnt > 0, f"GuideChunk nodes with embeddings (count={cnt})")

    # Inheritance chain
    print("\n--- Inheritance chains ---")
    rows = query(
        "MATCH (c:Class {name: 'Sprite'})-[:EXTENDS]->(p:Class) "
        "RETURN p.name AS parent"
    )
    if rows:
        parent = rows[0]["parent"]
        check(parent == "GameObject", f"Sprite extends GameObject (got {parent})")
    else:
        check(False, "Sprite EXTENDS relationship exists")

    # Vector indexes
    print("\n--- Vector indexes ---")
    rows = query("SHOW INDEXES YIELD name WHERE name IN ['apiDocEmbeddings', 'guideEmbeddings'] RETURN name")
    index_names = {r["name"] for r in rows}
    check("apiDocEmbeddings" in index_names, "apiDocEmbeddings index exists")
    check("guideEmbeddings" in index_names, "guideEmbeddings index exists")

    driver.close()

    print("\n" + "=" * 60)
    if errors:
        print(f"FAILED: {len(errors)} check(s) failed")
        sys.exit(1)
    else:
        print("ALL INGESTION CHECKS PASSED")


if __name__ == "__main__":
    main()
