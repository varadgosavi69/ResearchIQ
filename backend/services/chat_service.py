"""
Chat service for ResearchIQ RAG pipeline.

Retrieves the top-k chunks for a project, builds a prompted context,
calls the RAG layer, and returns an answer with deduplicated citations.
"""

from typing import List

from models.chat_schemas import ChatResponse, Citation
from services import vector_store, rag


def chat(project_id: int, question: str, db) -> ChatResponse:
    """Answer a question about a project's uploaded papers.

    Args:
        project_id: ID of the project to search within.
        question: User's natural-language question.
        db: SQLAlchemy session (not used directly here; available for callers
            that need DB access in the same transaction).

    Returns:
        ChatResponse with the answer and deduplicated page-level citations.
    """
    chunks: List[dict] = vector_store.search(project_id, question, k=5)

    if not chunks:
        return ChatResponse(
            answer="No papers have been indexed for this project. Please upload PDFs first.",
            citations=[],
        )

    # Build context, prepending the system instruction.
    system_instruction = (
        "Answer only from the context below. "
        "If the answer is not in the context, say it was not found in the uploaded papers."
    )
    context_parts = [
        f"[{chunk['filename']} p.{chunk['page_number']}] {chunk['text']}"
        for chunk in chunks
    ]
    context = system_instruction + "\n\n" + "\n\n".join(context_parts)

    answer: str = rag.answer_question(question, context)

    # Build citations deduplicated by (paper_id, page_number), keeping first occurrence.
    seen = set()
    citations: List[Citation] = []
    for chunk in chunks:
        key = (chunk["paper_id"], chunk["page_number"])
        if key not in seen:
            seen.add(key)
            citations.append(
                Citation(
                    paper_id=chunk["paper_id"],
                    filename=chunk["filename"],
                    page=chunk["page_number"],
                    snippet=chunk["text"][:200],
                )
            )

    return ChatResponse(answer=answer, citations=citations)
