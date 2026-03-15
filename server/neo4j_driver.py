"""Neo4j query driver for the server pipeline.

Provides read-oriented operations: vector search, graph traversal, and lookups.
"""

import os
import logging

logger = logging.getLogger(__name__)


class Neo4jDriver:
    """Read-oriented Neo4j driver for the query pipeline."""

    def __init__(self, driver=None):
        self._driver = driver

    @classmethod
    def from_env(cls):
        """Create a driver from environment variables (requires neo4j package)."""
        from neo4j import GraphDatabase

        uri = os.getenv("NEO4J_URI", "bolt://localhost:7687")
        user = os.getenv("NEO4J_USER", "neo4j")
        password = os.getenv("NEO4J_PASSWORD", "changeme")
        driver = GraphDatabase.driver(uri, auth=(user, password))
        return cls(driver)

    def close(self):
        if self._driver:
            self._driver.close()

    def query(self, cypher: str, params: dict = None) -> list[dict]:
        """Run a read query and return results as a list of dicts."""
        with self._driver.session() as session:
            result = session.run(cypher, params or {})
            return [record.data() for record in result]

    def vector_search(
        self,
        index_name: str,
        query_vector: list[float],
        top_k: int = 5,
    ) -> list[dict]:
        """Perform a vector similarity search using a named index."""
        cypher = (
            f"CALL db.index.vector.queryNodes('{index_name}', $topK, $vector) "
            "YIELD node, score "
            "RETURN node, score "
            "ORDER BY score DESC"
        )
        return self.query(cypher, {"topK": top_k, "vector": query_vector})

    def get_class_with_members(self, class_name: str) -> dict | None:
        """Retrieve a class node and its connected members."""
        cypher = (
            "MATCH (c:Class {name: $name}) "
            "OPTIONAL MATCH (c)-[:HAS_MEMBER]->(m) "
            "RETURN c, collect(m) AS members"
        )
        results = self.query(cypher, {"name": class_name})
        if results:
            return results[0]
        return None

    def get_inheritance_chain(self, class_name: str) -> list[dict]:
        """Walk the EXTENDS chain upward from a class."""
        cypher = (
            "MATCH path = (c:Class {name: $name})-[:EXTENDS*0..]->(ancestor) "
            "RETURN [n IN nodes(path) | n.name] AS chain"
        )
        results = self.query(cypher, {"name": class_name})
        if results:
            return results[0].get("chain", [])
        return []

    def get_related_classes(self, class_name: str) -> list[dict]:
        """Find classes related via MIXES, USES_PLUGIN, or EXTENDS."""
        cypher = (
            "MATCH (c:Class {name: $name})-[r]->(related:Class) "
            "RETURN type(r) AS rel_type, related.name AS name"
        )
        return self.query(cypher, {"name": class_name})
