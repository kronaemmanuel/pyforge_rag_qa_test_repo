"""End-to-end retrieval and answer pipeline.

Flow:
1. Accept thread/posts
2. Infer package
3. Embed latest post
4. Search guide and API vector indexes
5. Retrieve related graph nodes
6. Build context
7. Call LLM
8. Return answer
"""

import logging
import os

from server.query.context_builder import build_context
from server.query.product_inference import infer_package

logger = logging.getLogger(__name__)


class QueryPipeline:
    """Orchestrates retrieval and answer generation."""

    def __init__(self, neo4j_driver, embedding_provider, llm_client=None):
        self._driver = neo4j_driver
        self._embedder = embedding_provider
        self._llm = llm_client

    def answer(self, thread: dict) -> dict:
        """Process a thread and generate an answer.

        Args:
            thread: Dict with 'title', 'posts' (list of {'author', 'content'}).

        Returns:
            Dict with 'answer', 'package', 'sources'.
        """
        posts = thread.get("posts", [])
        if not posts:
            return {"answer": "No posts provided.", "package": None, "sources": []}

        latest_text = posts[-1].get("content", "")
        title = thread.get("title", "")
        full_query = f"{title} {latest_text}".strip()

        # 1. Infer package
        package = infer_package(full_query)

        # 2. Embed query
        query_vector = self._embedder.embed(full_query)

        # 3. Vector search
        api_chunks = self._driver.vector_search("apiDocEmbeddings", query_vector, top_k=5)
        guide_chunks = self._driver.vector_search("guideEmbeddings", query_vector, top_k=3)

        # 4. Graph traversal for related classes
        related = self._get_related_from_chunks(api_chunks)

        # 5. Build context
        thread_history = [
            {"role": "user", "content": p["content"]}
            for p in posts[:-1]
        ]
        messages = build_context(
            question=latest_text,
            package=package,
            api_chunks=self._format_chunks(api_chunks),
            guide_chunks=self._format_chunks(guide_chunks),
            related_classes=related,
            thread_history=thread_history,
        )

        # 6. Call LLM
        answer_text = self._call_llm(messages)

        return {
            "answer": answer_text,
            "package": package,
            "sources": {
                "api_chunks": len(api_chunks),
                "guide_chunks": len(guide_chunks),
                "related_classes": len(related),
            },
        }

    def _format_chunks(self, results: list[dict]) -> list[dict]:
        """Extract text and score from vector search results."""
        formatted = []
        for r in results:
            node = r.get("node", {})
            if isinstance(node, dict):
                text = node.get("text", "")
            else:
                text = str(node)
            formatted.append({
                "text": text,
                "score": r.get("score", 0),
            })
        return formatted

    def _get_related_from_chunks(self, api_chunks: list[dict]) -> list[dict]:
        """Extract class names from chunks and find related classes."""
        related = []
        seen_classes = set()

        for chunk in api_chunks:
            node = chunk.get("node", {})
            class_name = node.get("class_name", "") if isinstance(node, dict) else ""
            if class_name and class_name not in seen_classes:
                seen_classes.add(class_name)
                try:
                    rels = self._driver.get_related_classes(class_name)
                    related.extend(rels)
                except Exception:
                    pass

        return related

    def _call_llm(self, messages: list[dict]) -> str:
        """Call the configured LLM to generate an answer."""
        if self._llm is None:
            return self._call_llm_default(messages)
        return self._llm(messages)

    def _call_llm_default(self, messages: list[dict]) -> str:
        """Default LLM call using OpenAI-compatible API."""
        try:
            import openai

            api_key = os.getenv("LLM_API_KEY") or os.getenv("OPENAI_API_KEY")
            if not api_key:
                return "[LLM not configured — set LLM_API_KEY or OPENAI_API_KEY]"

            client = openai.OpenAI(api_key=api_key)
            model = os.getenv("LLM_MODEL", "gpt-4o-mini")
            response = client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=0.3,
                max_tokens=1024,
            )
            return response.choices[0].message.content
        except Exception as exc:
            logger.error("LLM call failed: %s", exc)
            return f"[Error generating answer: {exc}]"
