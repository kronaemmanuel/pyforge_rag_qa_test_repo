"""Tests for ingestion.clean_api_docs."""

from ingestion.clean_api_docs import strip_html, clean_class


class TestStripHtml:
    def test_removes_tags(self):
        assert strip_html("<p>Hello <strong>world</strong></p>") == "Hello world"

    def test_decodes_entities(self):
        assert strip_html("a &amp; b &lt; c") == "a & b < c"

    def test_collapses_whitespace(self):
        assert strip_html("  hello   world  ") == "hello world"

    def test_empty_string(self):
        assert strip_html("") == ""

    def test_none_safe(self):
        assert strip_html(None) == ""

    def test_code_tags(self):
        result = strip_html("Use <code>Vector2</code> for math")
        assert result == "Use Vector2 for math"

    def test_nested_tags(self):
        result = strip_html("<p>A <em>very <strong>nested</strong></em> tag</p>")
        assert result == "A very nested tag"


class TestCleanClass:
    def test_cleans_description(self):
        cls = {
            "name": "Test",
            "classDescription": "<p>A <strong>test</strong> class.</p>",
            "properties": [
                {"name": "x", "description": "<code>x</code> coordinate"}
            ],
        }
        result = clean_class(cls)
        assert result["classDescription"] == "A test class."
        assert result["properties"][0]["description"] == "x coordinate"

    def test_cleans_function_params(self):
        cls = {
            "name": "Test",
            "functions": [
                {
                    "name": "do_thing",
                    "description": "<p>Does a thing.</p>",
                    "params": [
                        {"name": "x", "type": "int", "description": "<em>The x value</em>"}
                    ],
                    "returns": {"type": "bool", "description": "<p>True on success</p>"},
                }
            ],
        }
        result = clean_class(cls)
        fn = result["functions"][0]
        assert fn["description"] == "Does a thing."
        assert fn["params"][0]["description"] == "The x value"
        assert fn["returns"]["description"] == "True on success"

    def test_preserves_plain_text(self):
        cls = {
            "name": "Test",
            "classDescription": "No HTML here",
            "properties": [],
        }
        result = clean_class(cls)
        assert result["classDescription"] == "No HTML here"
