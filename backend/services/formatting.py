"""Pure formatting helpers for retrieval — no LLM or vector store, so unit-testable."""

from models.schemas import Citation

EXCERPT_LEN = 250


def build_context(docs: list) -> str:
    """Join retrieved chunks into a single context block with source tags."""
    return "\n\n---\n\n".join(
        f"[Source: {d.metadata.get('source', 'Unknown')}, "
        f"Page: {d.metadata.get('page', 'N/A')}]\n{d.page_content}"
        for d in docs
    )


def build_citations(docs: list) -> list[Citation]:
    """One citation per retrieved chunk, with a truncated excerpt."""
    citations = []
    for d in docs:
        excerpt = d.page_content[:EXCERPT_LEN]
        if len(d.page_content) > EXCERPT_LEN:
            excerpt += "..."
        citations.append(
            Citation(
                document=d.metadata.get("source", "Unknown"),
                page=d.metadata.get("page"),
                excerpt=excerpt,
            )
        )
    return citations


def format_history(history: list) -> str:
    """Render the last few turns of chat history into the prompt preamble."""
    if not history:
        return ""
    lines = []
    for msg in history[-6:]:
        role = "User" if msg.role == "user" else "Assistant"
        lines.append(f"{role}: {msg.content}")
    return "Previous conversation:\n" + "\n".join(lines) + "\n\n"
