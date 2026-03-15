"""Tests for server.query.context_builder."""

from server.query.context_builder import build_context, format_context_debug


class TestBuildContext:
    def test_returns_message_list(self):
        msgs = build_context(
            question="How do I create a sprite?",
            package="engine",
            api_chunks=[],
            guide_chunks=[],
        )
        assert isinstance(msgs, list)
        assert all("role" in m and "content" in m for m in msgs)

    def test_includes_system_prompt(self):
        msgs = build_context("test", "core", [], [])
        assert msgs[0]["role"] == "system"
        assert "PyForge" in msgs[0]["content"]

    def test_includes_package(self):
        msgs = build_context("test", "physics", [], [])
        context_msg = msgs[1]["content"]
        assert "physics" in context_msg

    def test_includes_api_chunks(self):
        chunks = [{"text": "Sprite renders an image", "score": 0.95}]
        msgs = build_context("test", "engine", chunks, [])
        context_msg = msgs[1]["content"]
        assert "Sprite renders an image" in context_msg
        assert "0.950" in context_msg

    def test_includes_guide_chunks(self):
        chunks = [{"text": "Getting started with scenes", "score": 0.8}]
        msgs = build_context("test", "engine", [], chunks)
        context_msg = msgs[1]["content"]
        assert "Getting started with scenes" in context_msg

    def test_includes_related_classes(self):
        related = [{"name": "GameObject", "rel_type": "EXTENDS"}]
        msgs = build_context("test", "engine", [], [], related_classes=related)
        context_msg = msgs[1]["content"]
        assert "GameObject" in context_msg

    def test_includes_thread_history(self):
        history = [
            {"role": "user", "content": "First question"},
            {"role": "assistant", "content": "First answer"},
        ]
        msgs = build_context("follow up?", "core", [], [], thread_history=history)
        roles = [m["role"] for m in msgs]
        assert "user" in roles
        assert msgs[-1]["content"] == "follow up?"

    def test_question_is_last(self):
        msgs = build_context("my question", "core", [], [])
        assert msgs[-1]["role"] == "user"
        assert msgs[-1]["content"] == "my question"


class TestFormatContextDebug:
    def test_formats_readable(self):
        msgs = [
            {"role": "system", "content": "You are helpful."},
            {"role": "user", "content": "Hello"},
        ]
        output = format_context_debug(msgs)
        assert "[SYSTEM]" in output
        assert "[USER]" in output
