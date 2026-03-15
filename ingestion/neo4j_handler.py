"""Neo4j handler for ingestion — creates nodes, relationships, and indexes."""

import logging

logger = logging.getLogger(__name__)


class Neo4jHandler:
    """Manages write operations to Neo4j for the ingestion pipeline."""

    def __init__(self, driver):
        self._driver = driver

    def close(self):
        if self._driver:
            self._driver.close()

    def run_query(self, query: str, parameters: dict = None):
        """Execute a single Cypher query with parameters."""
        with self._driver.session() as session:
            result = session.run(query, parameters or {})
            return [record.data() for record in result]

    def create_node(self, label: str, properties: dict) -> None:
        """Create a single node with the given label and properties."""
        props_str = ", ".join(f"{k}: ${k}" for k in properties)
        query = f"CREATE (n:{label} {{{props_str}}})"
        self.run_query(query, properties)

    def merge_node(self, label: str, key_field: str, properties: dict) -> None:
        """Merge a node on the key field, setting all properties."""
        set_clauses = ", ".join(f"n.{k} = ${k}" for k in properties if k != key_field)
        query = f"MERGE (n:{label} {{{key_field}: ${key_field}}})"
        if set_clauses:
            query += f" SET {set_clauses}"
        self.run_query(query, properties)

    def create_relationship(
        self,
        from_label: str,
        from_key: str,
        from_value: str,
        to_label: str,
        to_key: str,
        to_value: str,
        rel_type: str,
        rel_props: dict = None,
    ) -> None:
        """Create a relationship between two existing nodes."""
        query = (
            f"MATCH (a:{from_label} {{{from_key}: $from_val}}), "
            f"(b:{to_label} {{{to_key}: $to_val}}) "
            f"MERGE (a)-[r:{rel_type}]->(b)"
        )
        params = {"from_val": from_value, "to_val": to_value}
        if rel_props:
            set_clause = ", ".join(f"r.{k} = ${k}" for k in rel_props)
            query += f" SET {set_clause}"
            params.update(rel_props)
        self.run_query(query, params)

    def create_vector_index(
        self,
        index_name: str,
        label: str,
        property_name: str,
        dimensions: int = 1536,
        similarity: str = "cosine",
    ) -> None:
        """Create a vector index on the specified label and property."""
        query = (
            f"CREATE VECTOR INDEX {index_name} IF NOT EXISTS "
            f"FOR (n:{label}) ON (n.{property_name}) "
            f"OPTIONS {{indexConfig: {{"
            f"`vector.dimensions`: {dimensions}, "
            f"`vector.similarity_function`: '{similarity}'"
            f"}}}}"
        )
        self.run_query(query)
        logger.info("Created vector index: %s", index_name)

    def add_label(self, existing_label: str, key_field: str, key_value: str, new_label: str) -> None:
        """Add an additional label to an existing node."""
        query = (
            f"MATCH (n:{existing_label} {{{key_field}: $key_val}}) "
            f"SET n:{new_label}"
        )
        self.run_query(query, {"key_val": key_value})

    def clear_all(self) -> None:
        """Delete all nodes and relationships. Use with caution."""
        self.run_query("MATCH (n) DETACH DELETE n")
        logger.warning("All nodes and relationships deleted.")

    def count_nodes(self, label: str = None) -> int:
        """Count nodes, optionally filtered by label."""
        if label:
            query = f"MATCH (n:{label}) RETURN count(n) AS cnt"
        else:
            query = "MATCH (n) RETURN count(n) AS cnt"
        result = self.run_query(query)
        return result[0]["cnt"] if result else 0

    def count_relationships(self, rel_type: str = None) -> int:
        """Count relationships, optionally filtered by type."""
        if rel_type:
            query = f"MATCH ()-[r:{rel_type}]->() RETURN count(r) AS cnt"
        else:
            query = "MATCH ()-[r]->() RETURN count(r) AS cnt"
        result = self.run_query(query)
        return result[0]["cnt"] if result else 0
