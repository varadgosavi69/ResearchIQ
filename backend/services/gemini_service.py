"""
Google Gemini integration service for ResearchIQ.
This service uses the official Google Gen AI Python SDK.
"""

import os
import logging
from typing import AsyncGenerator, Optional
from functools import lru_cache

from google import genai
from google.genai import types

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# RAG prompt template
RAG_PROMPT_TEMPLATE = """You are a research assistant for ResearchIQ. Answer using only the context below.
If the answer isn't in the context, say: "I couldn't find information about this in the uploaded documents."

Context from documents:
{context}

{history}Question: {question}

Answer:"""


@lru_cache(maxsize=1)
def get_gemini_client():
    """
    Get or create a cached Gemini client.
    
    Returns:
        genai.Client: Configured Gemini client
        
    Raises:
        RuntimeError: If GEMINI_API_KEY is not set
    """
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "GEMINI_API_KEY environment variable is not set. "
            "Please add it to your .env file."
        )
    
    logger.info("Initializing Gemini client")
    return genai.Client(api_key=api_key)


def get_model_name() -> str:
    """
    Get the Gemini model name from environment variable or use default.
    
    Returns:
        str: Model name
    """
    return os.getenv("GEMINI_MODEL", "gemini-2.0-flash-exp")


def format_history(history: list) -> str:
    """
    Format chat history for inclusion in the prompt.
    
    Args:
        history: List of message objects with role and content
        
    Returns:
        str: Formatted history string
    """
    if not history:
        return ""
    
    lines = []
    for msg in history[-6:]:  # Keep last 6 messages
        role = "User" if msg.get("role") == "user" else "Assistant"
        lines.append(f"{role}: {msg.get('content', '')}")
    
    return "Previous conversation:\n" + "\n".join(lines) + "\n\n"


def build_prompt(question: str, context: str, history: Optional[list] = None) -> str:
    """
    Build the complete RAG prompt.
    
    Args:
        question: User's question
        context: Retrieved context from documents
        history: Optional chat history
        
    Returns:
        str: Complete prompt
    """
    history_str = format_history(history or [])
    return RAG_PROMPT_TEMPLATE.format(
        context=context,
        history=history_str,
        question=question
    )


def answer_question(question: str, context: str, history: Optional[list] = None) -> str:
    """
    Generate an answer using Gemini (synchronous).
    
    Args:
        question: User's question
        context: Retrieved context from documents
        history: Optional chat history
        
    Returns:
        str: Generated answer
        
    Raises:
        RuntimeError: If API key is not configured
        Exception: For other API errors
    """
    try:
        client = get_gemini_client()
        model_name = get_model_name()
        prompt = build_prompt(question, context, history)
        
        logger.info(f"Generating answer with model: {model_name}")
        
        response = client.models.generate_content(
            model=model_name,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.0,
                max_output_tokens=2048,
            )
        )
        
        answer = response.text
        logger.info("Answer generated successfully")
        return answer
        
    except RuntimeError:
        # Re-raise configuration errors
        raise
    except Exception as e:
        logger.error(f"Error generating answer: {str(e)}")
        raise Exception(f"Failed to generate answer: {str(e)}")


async def stream_answer(
    question: str, 
    context: str, 
    history: Optional[list] = None
) -> AsyncGenerator[str, None]:
    """
    Generate an answer using Gemini with streaming (asynchronous).
    
    Args:
        question: User's question
        context: Retrieved context from documents
        history: Optional chat history
        
    Yields:
        str: Tokens of the generated answer
        
    Raises:
        RuntimeError: If API key is not configured
        Exception: For other API errors
    """
    try:
        client = get_gemini_client()
        model_name = get_model_name()
        prompt = build_prompt(question, context, history)
        
        logger.info(f"Streaming answer with model: {model_name}")
        
        # Use async generation
        response = await client.aio.models.generate_content(
            model=model_name,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.0,
                max_output_tokens=2048,
            )
        )
        
        # Stream the response
        async for chunk in response:
            if chunk.text:
                yield chunk.text
        
        logger.info("Streaming completed successfully")
        
    except RuntimeError:
        # Re-raise configuration errors
        raise
    except Exception as e:
        logger.error(f"Error streaming answer: {str(e)}")
        raise Exception(f"Failed to stream answer: {str(e)}")


# For testing purposes
if __name__ == "__main__":
    import asyncio
    
    # Test configuration
    test_context = "The sky is blue because of Rayleigh scattering."
    test_question = "Why is the sky blue?"
    
    print("Testing Gemini Service...")
    print("-" * 50)
    
    try:
        # Test synchronous generation
        print("\n1. Testing synchronous generation:")
        answer = answer_question(test_question, test_context)
        print(f"Answer: {answer}")
        
        # Test streaming generation
        print("\n2. Testing streaming generation:")
        async def test_stream():
            full_answer = ""
            async for token in stream_answer(test_question, test_context):
                print(token, end="", flush=True)
                full_answer += token
            print("\n")
            return full_answer
        
        asyncio.run(test_stream())
        
        print("-" * 50)
        print("✅ All tests passed!")
        
    except Exception as e:
        print(f"❌ Test failed: {str(e)}")
