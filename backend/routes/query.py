from fastapi import APIRouter, HTTPException
from models.schemas import QueryRequest, QueryResponse, Citation
from services.rag import answer_question
from storage.vector_store import get_store

router = APIRouter()


@router.post("/query", response_model=QueryResponse)
def query_documents(request: QueryRequest):
    store = get_store()
    if store is None:
        raise HTTPException(
            400, "No documents uploaded yet. Upload at least one document to get started."
        )

    docs = store.similarity_search(request.question, k=request.top_k)
    if not docs:
        raise HTTPException(400, "No relevant content found for your question.")

    context = "\n\n---\n\n".join(
        f"[Source: {d.metadata.get('source', 'Unknown')}, Page: {d.metadata.get('page', 'N/A')}]\n{d.page_content}"
        for d in docs
    )

    answer = answer_question(request.question, context)

    citations = [
        Citation(
            document=d.metadata.get("source", "Unknown"),
            page=d.metadata.get("page"),
            excerpt=d.page_content[:250] + ("..." if len(d.page_content) > 250 else ""),
        )
        for d in docs
    ]

    return QueryResponse(answer=answer, citations=citations)
