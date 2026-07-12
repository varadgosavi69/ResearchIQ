import json
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from models.schemas import QueryRequest, QueryResponse
from services.rag import answer_question, stream_answer
from services.formatting import build_context, build_citations
from storage.vector_store import get_store

router = APIRouter()


def _retrieve(question: str, top_k: int):
    store = get_store()
    if store is None:
        raise HTTPException(400, "No documents uploaded yet. Upload at least one document first.")
    docs = store.similarity_search(question, k=top_k)
    if not docs:
        raise HTTPException(400, "No relevant content found for your question.")
    return build_context(docs), build_citations(docs)


@router.post("/query", response_model=QueryResponse)
def query_documents(request: QueryRequest):
    context, citations = _retrieve(request.question, request.top_k)
    answer = answer_question(request.question, context, request.history)
    return QueryResponse(answer=answer, citations=citations)


@router.post("/query/stream")
async def stream_query(request: QueryRequest):
    context, citations = _retrieve(request.question, request.top_k)

    async def generate():
        try:
            async for token in stream_answer(request.question, context, request.history):
                yield f"data: {json.dumps({'token': token})}\n\n"
            yield f"data: {json.dumps({'citations': [c.model_dump() for c in citations], 'done': True})}\n\n"
        except Exception as e:
            yield f"data: {json.dumps({'error': str(e), 'done': True})}\n\n"

    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
