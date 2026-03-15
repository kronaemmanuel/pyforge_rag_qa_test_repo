"""Tests for ingestion.neo4j_handler using mocks."""

from unittest.mock import MagicMock, patch, call
from ingestion.neo4j_handler import Neo4jHandler


def make_handler():
    """Create a handler with a mocked driver."""
    driver = MagicMock()
    session = MagicMock()
    driver.session.return_value.__enter__ = MagicMock(return_value=session)
    driver.session.return_value.__exit__ = MagicMock(return_value=False)
    result = MagicMock()
    result.__iter__ = MagicMock(return_value=iter([]))
    session.run.return_value = result
    return Neo4jHandler(driver), driver, session


class TestRunQuery:
    def test_executes_query(self):
        handler, _, session = make_handler()
        handler.run_query("RETURN 1")
        session.run.assert_called_once_with("RETURN 1", {})

    def test_passes_parameters(self):
        handler, _, session = make_handler()
        handler.run_query("RETURN $x", {"x": 42})
        session.run.assert_called_once_with("RETURN $x", {"x": 42})


class TestCreateNode:
    def test_generates_correct_cypher(self):
        handler, _, session = make_handler()
        handler.create_node("Person", {"name": "Alice", "age": 30})
        cypher = session.run.call_args[0][0]
        assert "CREATE (n:Person" in cypher
        assert "name: $name" in cypher
        assert "age: $age" in cypher


class TestMergeNode:
    def test_generates_merge_cypher(self):
        handler, _, session = make_handler()
        handler.merge_node("Class", "name", {"name": "Base", "package": "core"})
        cypher = session.run.call_args[0][0]
        assert "MERGE (n:Class {name: $name})" in cypher
        assert "n.package = $package" in cypher


class TestCreateRelationship:
    def test_generates_relationship_cypher(self):
        handler, _, session = make_handler()
        handler.create_relationship(
            "Class", "name", "Sprite",
            "Class", "name", "GameObject",
            "EXTENDS",
        )
        cypher = session.run.call_args[0][0]
        assert "MATCH (a:Class" in cypher
        assert "MATCH" in cypher
        assert "EXTENDS" in cypher

    def test_includes_rel_properties(self):
        handler, _, session = make_handler()
        handler.create_relationship(
            "Class", "name", "A",
            "Class", "name", "B",
            "USES",
            rel_props={"weight": 1.0},
        )
        cypher = session.run.call_args[0][0]
        assert "r.weight" in cypher


class TestVectorIndex:
    def test_creates_vector_index(self):
        handler, _, session = make_handler()
        handler.create_vector_index("testIdx", "Chunk", "embedding", 768)
        cypher = session.run.call_args[0][0]
        assert "CREATE VECTOR INDEX testIdx" in cypher
        assert "768" in cypher


class TestAddLabel:
    def test_adds_label(self):
        handler, _, session = make_handler()
        handler.add_label("Class", "name", "Base", "CorePackage")
        cypher = session.run.call_args[0][0]
        assert "SET n:CorePackage" in cypher


class TestClearAll:
    def test_runs_detach_delete(self):
        handler, _, session = make_handler()
        handler.clear_all()
        cypher = session.run.call_args[0][0]
        assert "DETACH DELETE" in cypher


class TestCounts:
    def test_count_nodes(self):
        handler, _, session = make_handler()
        record = MagicMock()
        record.data.return_value = {"cnt": 42}
        result = MagicMock()
        result.__iter__ = MagicMock(return_value=iter([record]))
        session.run.return_value = result
        assert handler.count_nodes("Class") == 42

    def test_count_relationships(self):
        handler, _, session = make_handler()
        record = MagicMock()
        record.data.return_value = {"cnt": 10}
        result = MagicMock()
        result.__iter__ = MagicMock(return_value=iter([record]))
        session.run.return_value = result
        assert handler.count_relationships("EXTENDS") == 10
