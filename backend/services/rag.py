"""
RAG service for ResearchIQ - Multi-provider LLM integration.
Supports Google Gemini (primary), Groq, and OpenAI.
"""

import os
from functools import lru_cache
from typing import AsyncGenerator, Optional
from langchain_community.embeddings import HuggingFaceEmbeddings

# Import Gemini service for primary LLM
from services import gemini_service
from services.formatting import format_history as _format_history


@lru_cache(maxsize=1)
def _get_provider_type() -> str:
    """
    Determine which LLM provider to use based on available API keys.
    Priority: Gemini (primary) > Groq > OpenAI
    
    Returns:
        str: Provider type ('gemini', 'groq', or 'openai')
        
    Raises:
        RuntimeError: If no API key is configured
    """
    if os.getenv("GEMINI_API_KEY"):
        return "gemini"
    if os.getenv("GROQ_API_KEY"):
        return "groq"
    if os.getenv("OPENAI_API_KEY"):
        return "openai"
    if os.getenv("GOOGLE_API_KEY"):
        # Legacy support for old Gemini key name
        return "gemini_legacy"
    
    raise RuntimeError(
        "No API key found. Set GEMINI_API_KEY (recommended), GROQ_API_KEY, "
        "or OPENAI_API_KEY in your .env file."
    )


@lru_cache(maxsize=1)
def get_embeddings():
    """
    Get embeddings model for vector store.
    Uses HuggingFace embeddings (local, free) for all providers.
    
    Returns:
        Embeddings: LangChain embeddings object
    """
    provider = _get_provider_type()
    
    if provider in ("gemini", "groq"):
        # Use local HuggingFace embeddings (free, fast, no API calls)
        return HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    
    elif provider == "openai":
        # Use OpenAI embeddings if available
        try:
            from langchain_openai import OpenAIEmbeddings
            return OpenAIEmbeddings(model="text-embedding-3-small")
        except ImportError:
            # Fallback to HuggingFace if OpenAI package not installed
            return HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    
    elif provider == "gemini_legacy":
        # Legacy Gemini with LangChain
        try:
            from langchain_google_genai import GoogleGenerativeAIEmbeddings
            return GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")
        except ImportError:
            # Fallback to HuggingFace if LangChain Gemini not installed
            return HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    
    # Default fallback
    return HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")


def answer_question(question: str, context: str, history: Optional[list] = None) -> str:
    """
    Generate an answer using the configured LLM provider.
    
    Args:
        question: User's question
        context: Retrieved context from vector store
        history: Optional chat history
        
    Returns:
        str: Generated answer
        
    Raises:
        RuntimeError: If no API key is configured
    """
    provider = _get_provider_type()
    
    if provider == "gemini":
        # Use Gemini service (primary)
        return gemini_service.answer_question(question, context, history)
    
    elif provider == "groq":
        # Use Groq with LangChain
        from langchain_groq import ChatGroq
        from langchain.prompts import ChatPromptTemplate
        from langchain.schema.output_parser import StrOutputParser
        
        llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0)
        prompt = ChatPromptTemplate.from_template(
            "You are a research assistant. Answer using only the context below.\n"
            "If the answer isn't in the context, say: \"I couldn't find information about this in the uploaded documents.\"\n\n"
            "Context from documents:\n{context}\n\n"
            "{history}"
            "Question: {question}\n\nAnswer:"
        )
        chain = prompt | llm | StrOutputParser()
        return chain.invoke({
            "context": context,
            "question": question,
            "history": _format_history(history or []),
        })
    
    elif provider == "openai":
        # Use OpenAI with LangChain
        from langchain_openai import ChatOpenAI
        from langchain.prompts import ChatPromptTemplate
        from langchain.schema.output_parser import StrOutputParser
        
        llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
        prompt = ChatPromptTemplate.from_template(
            "You are a research assistant. Answer using only the context below.\n"
            "If the answer isn't in the context, say: \"I couldn't find information about this in the uploaded documents.\"\n\n"
            "Context from documents:\n{context}\n\n"
            "{history}"
            "Question: {question}\n\nAnswer:"
        )
        chain = prompt | llm | StrOutputParser()
        return chain.invoke({
            "context": context,
            "question": question,
            "history": _format_history(history or []),
        })
    
    elif provider == "gemini_legacy":
        # Legacy Gemini support via LangChain
        from langchain_google_genai import ChatGoogleGenerativeAI
        from langchain.prompts import ChatPromptTemplate
        from langchain.schema.output_parser import StrOutputParser
        
        llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash", temperature=0)
        prompt = ChatPromptTemplate.from_template(
            "You are a research assistant. Answer using only the context below.\n"
            "If the answer isn't in the context, say: \"I couldn't find information about this in the uploaded documents.\"\n\n"
            "Context from documents:\n{context}\n\n"
            "{history}"
            "Question: {question}\n\nAnswer:"
        )
        chain = prompt | llm | StrOutputParser()
        return chain.invoke({
            "context": context,
            "question": question,
            "history": _format_history(history or []),
        })
    
    raise RuntimeError(f"Unsupported provider: {provider}")


async def stream_answer(
    question: str, 
    context: str, 
    history: Optional[list] = None
) -> AsyncGenerator[str, None]:
    """
    Generate a streaming answer using the configured LLM provider.
    
    Args:
        question: User's question
        context: Retrieved context from vector store
        history: Optional chat history
        
    Yields:
        str: Tokens of the generated answer
        
    Raises:
        RuntimeError: If no API key is configured
    """
    provider = _get_provider_type()
    
    if provider == "gemini":
        # Use Gemini service (primary) with streaming
        async for token in gemini_service.stream_answer(question, context, history):
            yield token
    
    elif provider == "groq":
        # Use Groq with LangChain streaming
        from langchain_groq import ChatGroq
        from langchain.prompts import ChatPromptTemplate
        
        llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0)
        prompt = ChatPromptTemplate.from_template(
            "You are a research assistant. Answer using only the context below.\n"
            "If the answer isn't in the context, say: \"I couldn't find information about this in the uploaded documents.\"\n\n"
            "Context from documents:\n{context}\n\n"
            "{history}"
            "Question: {question}\n\nAnswer:"
        )
        chain = prompt | llm
        
        async for chunk in chain.astream({
            "context": context,
            "question": question,
            "history": _format_history(history or []),
        }):
            token = chunk.content if hasattr(chunk, "content") else str(chunk)
            if token:
                yield token
    
    elif provider == "openai":
        # Use OpenAI with LangChain streaming
        from langchain_openai import ChatOpenAI
        from langchain.prompts import ChatPromptTemplate
        
        llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
        prompt = ChatPromptTemplate.from_template(
            "You are a research assistant. Answer using only the context below.\n"
            "If the answer isn't in the context, say: \"I couldn't find information about this in the uploaded documents.\"\n\n"
            "Context from documents:\n{context}\n\n"
            "{history}"
            "Question: {question}\n\nAnswer:"
        )
        chain = prompt | llm
        
        async for chunk in chain.astream({
            "context": context,
            "question": question,
            "history": _format_history(history or []),
        }):
            token = chunk.content if hasattr(chunk, "content") else str(chunk)
            if token:
                yield token
    
    elif provider == "gemini_legacy":
        # Legacy Gemini with LangChain streaming
        from langchain_google_genai import ChatGoogleGenerativeAI
        from langchain.prompts import ChatPromptTemplate
        
        llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash", temperature=0)
        prompt = ChatPromptTemplate.from_template(
            "You are a research assistant. Answer using only the context below.\n"
            "If the answer isn't in the context, say: \"I couldn't find information about this in the uploaded documents.\"\n\n"
            "Context from documents:\n{context}\n\n"
            "{history}"
            "Question: {question}\n\nAnswer:"
        )
        chain = prompt | llm
        
        async for chunk in chain.astream({
            "context": context,
            "question": question,
            "history": _format_history(history or []),
        }):
            token = chunk.content if hasattr(chunk, "content") else str(chunk)
            if token:
                yield token
    
    else:
        raise RuntimeError(f"Unsupported provider: {provider}")
