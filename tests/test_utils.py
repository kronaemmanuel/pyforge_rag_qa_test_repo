"""Tests for ingestion.utils."""

from ingestion.utils import sanitize_id, hash_text, chunk_text


class TestSanitizeId:
    def test_basic(self):
        assert sanitize_id("Hello World") == "hello_world"

    def test_special_chars(self):
        assert sanitize_id("foo@bar#baz!") == "foo_bar_baz"

    def test_consecutive_specials(self):
        assert sanitize_id("a---b___c") == "a_b_c"

    def test_leading_trailing(self):
        assert sanitize_id("  hello  ") == "hello"

    def test_empty(self):
        assert sanitize_id("") == ""

    def test_preserves_numbers(self):
        assert sanitize_id("version_1.0.0") == "version_1_0_0"


class TestHashText:
    def test_deterministic(self):
        assert hash_text("hello") == hash_text("hello")

    def test_different_inputs(self):
        assert hash_text("a") != hash_text("b")

    def test_returns_hex(self):
        h = hash_text("test")
        assert len(h) == 64
        assert all(c in "0123456789abcdef" for c in h)


class TestChunkText:
    def test_short_text(self):
        chunks = chunk_text("Hello world", chunk_size=100)
        assert chunks == ["Hello world"]

    def test_empty_text(self):
        assert chunk_text("") == []
        assert chunk_text("   ") == []

    def test_chunks_are_within_size(self):
        text = "word " * 1000  # ~5000 chars
        chunks = chunk_text(text, chunk_size=500, overlap=50)
        assert len(chunks) > 1
        for chunk in chunks:
            assert len(chunk) <= 550  # allow some slack from word boundaries

    def test_overlap_exists(self):
        text = " ".join(f"word{i}" for i in range(200))
        chunks = chunk_text(text, chunk_size=100, overlap=20)
        assert len(chunks) >= 2
        # Check that consecutive chunks share some content
        for i in range(len(chunks) - 1):
            tail = chunks[i][-20:]
            assert any(
                w in chunks[i + 1] for w in tail.split() if len(w) > 3
            ), "Chunks should overlap"

    def test_no_empty_chunks(self):
        text = "a " * 500
        chunks = chunk_text(text, chunk_size=100, overlap=10)
        assert all(len(c) > 0 for c in chunks)
