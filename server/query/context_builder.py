"""Build structured context for LLM answer generation.

Assembles a message list containing system prompt, inferred package,
retrieved API context, guide context, and conversation history.
"""

SYSTEM_PROMPT = (
    "You are a helpful support assistant for PyForge, a Python game framework. "
    "Answer the user's question using the provided context from API documentation "
    "and guides. If the context does not contain enough information, say so honestly. "
    "Always reference specific class names and methods when applicable."
)


def build_context(
    question: str,
    package: str,
    api_chunks: list[dict],
    guide_chunks: list[dict],
    related_classes: list[dict] = None,
    thread_history: list[dict] = None,
) -> list[dict]:
    """Build a message list for LLM consumption.

    Args:
        question: The user's current question.
        package: Inferred package name.
        api_chunks: Retrieved API doc chunks with text and score.
        guide_chunks: Retrieved guide chunks with text and score.
        related_classes: Related class information from graph traversal.
        thread_history: Previous messages in the conversation thread.

    Returns:
        List of message dicts with 'role' and 'content' keys.
    """
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    # Context block
    context_parts = []
    context_parts.append(f"Inferred package: {package}")

    if api_chunks:
        context_parts.append("\n--- API Documentation ---")
        for chunk in api_chunks:
            text = chunk.get("text", "")
            score = chunk.get("score", 0)
            context_parts.append(f"[score={score:.3f}] {text}")

    if guide_chunks:
        context_parts.append("\n--- Guide Content ---")
        for chunk in guide_chunks:
            text = chunk.get("text", "")
            score = chunk.get("score", 0)
            context_parts.append(f"[score={score:.3f}] {text}")

    if related_classes:
        context_parts.append("\n--- Related Classes ---")
        for cls in related_classes:
            name = cls.get("name", "")
            rel = cls.get("rel_type", "")
            context_parts.append(f"  {rel} -> {name}")

    context_block = "\n".join(context_parts)
    messages.append({"role": "system", "content": f"Context:\n{context_block}"})

    # Thread history
    if thread_history:
        for msg in thread_history:
            role = "user" if msg.get("role") == "user" else "assistant"
            messages.append({"role": role, "content": msg.get("content", "")})

    # Current question
    messages.append({"role": "user", "content": question})

    return messages


def format_context_debug(messages: list[dict]) -> str:
    """Format messages for human-readable debugging output."""
    lines = []
    for msg in messages:
        role = msg["role"].upper()
        content = msg["content"][:200]
        lines.append(f"[{role}] {content}")
    return "\n".join(lines)
