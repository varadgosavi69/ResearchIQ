import os
from functools import lru_cache
from typing import AsyncGenerator
from langchain.prompts import ChatPromptTemplate
from langchain.schema.output_parser import StrOutputParser

from services.formatting import format_history as _format_history

_RAG_PROMPT = ChatPromptTemplate.from_template(
    "You are a research assistant. Answer using only the context below.\n"
    "If the answer isn't in the context, say: \"I couldn't find information about this in the uploaded documents.\"\n\n"
    "Context from documents:\n{context}\n\n"
    "{history}"
    "Question: {question}\n\nAnswer:"
)


@lru_cache(maxsize=1)
def _get_llm_and_embeddings():
    if os.getenv("GROQ_API_KEY"):
        from langchain_groq import ChatGroq
        from langchain_community.embeddings import HuggingFaceEmbeddings
        return (
            ChatGroq(model="llama-3.3-70b-versatile", temperature=0),
            HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2"),
        )
    if os.getenv("OPENAI_API_KEY"):
        from langchain_openai import ChatOpenAI, OpenAIEmbeddings
        return (
            ChatOpenAI(model="gpt-4o-mini", temperature=0),
            OpenAIEmbeddings(model="text-embedding-3-small"),
        )
    if os.getenv("GOOGLE_API_KEY"):
        from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
        return (
            ChatGoogleGenerativeAI(model="gemini-1.5-flash", temperature=0),
            GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001"),
        )
    raise RuntimeError(
        "No API key found. Set GROQ_API_KEY, OPENAI_API_KEY, or GOOGLE_API_KEY in your .env file."
    )


def get_embeddings():
    return _get_llm_and_embeddings()[1]




def answer_question(question: str, context: str, history: list = None) -> str:
    llm, _ = _get_llm_and_embeddings()
    chain = _RAG_PROMPT | llm | StrOutputParser()
    return chain.invoke({
        "context": context,
        "question": question,
        "history": _format_history(history or []),
    })


async def stream_answer(question: str, context: str, history: list = None) -> AsyncGenerator[str, None]:
    llm, _ = _get_llm_and_embeddings()
    chain = _RAG_PROMPT | llm
    async for chunk in chain.astream({
        "context": context,
        "question": question,
        "history": _format_history(history or []),
    }):
        token = chunk.content if hasattr(chunk, "content") else str(chunk)
        if token:
            yield token
