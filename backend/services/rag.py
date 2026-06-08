import os
from functools import lru_cache
from langchain.prompts import ChatPromptTemplate
from langchain.schema.output_parser import StrOutputParser

_RAG_PROMPT = ChatPromptTemplate.from_template(
    "You are a research assistant. Answer the question using only the context below.\n"
    "If the answer is not in the context, say: \"I couldn't find information about this in the uploaded documents.\"\n\n"
    "Context:\n{context}\n\n"
    "Question: {question}\n\n"
    "Answer:"
)


@lru_cache(maxsize=1)
def _get_llm_and_embeddings():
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
            GoogleGenerativeAIEmbeddings(model="models/text-embedding-004"),
        )
    raise RuntimeError(
        "No API key found. Set OPENAI_API_KEY or GOOGLE_API_KEY in your .env file."
    )


def get_embeddings():
    return _get_llm_and_embeddings()[1]


def answer_question(question: str, context: str) -> str:
    llm, _ = _get_llm_and_embeddings()
    chain = _RAG_PROMPT | llm | StrOutputParser()
    return chain.invoke({"context": context, "question": question})
