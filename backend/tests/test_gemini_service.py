"""
Tests for Gemini service using mocked responses.
These tests do not require a real API key.
"""

import pytest
import os
from unittest.mock import Mock, patch, AsyncMock
from services.gemini_service import (
    get_gemini_client,
    get_model_name,
    format_history,
    build_prompt,
    answer_question,
    stream_answer,
)


class TestGeminiConfiguration:
    """Test Gemini configuration and setup"""
    
    def test_get_model_name_default(self):
        """Test default model name"""
        with patch.dict(os.environ, {}, clear=True):
            assert get_model_name() == "gemini-2.0-flash-exp"
    
    def test_get_model_name_custom(self):
        """Test custom model name from environment"""
        with patch.dict(os.environ, {"GEMINI_MODEL": "gemini-1.5-pro"}):
            assert get_model_name() == "gemini-1.5-pro"
    
    def test_get_gemini_client_no_api_key(self):
        """Test that missing API key raises error"""
        with patch.dict(os.environ, {}, clear=True):
            # Clear the cache
            get_gemini_client.cache_clear()
            
            with pytest.raises(RuntimeError, match="GEMINI_API_KEY"):
                get_gemini_client()
    
    def test_get_gemini_client_with_api_key(self):
        """Test client creation with API key"""
        with patch.dict(os.environ, {"GEMINI_API_KEY": "test-key-123"}):
            # Clear the cache
            get_gemini_client.cache_clear()
            
            with patch("services.gemini_service.genai.Client") as mock_client:
                mock_client.return_value = Mock()
                client = get_gemini_client()
                
                assert client is not None
                mock_client.assert_called_once_with(api_key="test-key-123")


class TestHistoryFormatting:
    """Test chat history formatting"""
    
    def test_format_history_empty(self):
        """Test formatting empty history"""
        assert format_history([]) == ""
    
    def test_format_history_single_message(self):
        """Test formatting single message"""
        history = [{"role": "user", "content": "Hello"}]
        result = format_history(history)
        
        assert "Previous conversation:" in result
        assert "User: Hello" in result
    
    def test_format_history_multiple_messages(self):
        """Test formatting multiple messages"""
        history = [
            {"role": "user", "content": "Question 1"},
            {"role": "assistant", "content": "Answer 1"},
            {"role": "user", "content": "Question 2"},
        ]
        result = format_history(history)
        
        assert "User: Question 1" in result
        assert "Assistant: Answer 1" in result
        assert "User: Question 2" in result
    
    def test_format_history_keeps_last_six(self):
        """Test that only last 6 messages are kept"""
        history = [
            {"role": "user", "content": f"Message {i}"}
            for i in range(10)
        ]
        result = format_history(history)
        
        # Should not contain first messages
        assert "Message 0" not in result
        assert "Message 3" not in result
        
        # Should contain last 6 messages
        assert "Message 4" in result
        assert "Message 9" in result


class TestPromptBuilding:
    """Test prompt building"""
    
    def test_build_prompt_no_history(self):
        """Test building prompt without history"""
        question = "What is RAG?"
        context = "RAG stands for Retrieval Augmented Generation."
        
        prompt = build_prompt(question, context)
        
        assert question in prompt
        assert context in prompt
        assert "Previous conversation:" not in prompt
    
    def test_build_prompt_with_history(self):
        """Test building prompt with history"""
        question = "Tell me more"
        context = "Additional context"
        history = [{"role": "user", "content": "Previous question"}]
        
        prompt = build_prompt(question, context, history)
        
        assert question in prompt
        assert context in prompt
        assert "Previous conversation:" in prompt
        assert "Previous question" in prompt


class TestAnswerGeneration:
    """Test answer generation (mocked)"""
    
    @patch("services.gemini_service.get_gemini_client")
    def test_answer_question_success(self, mock_get_client):
        """Test successful answer generation"""
        # Mock the client and response
        mock_client = Mock()
        mock_response = Mock()
        mock_response.text = "This is the generated answer."
        mock_client.models.generate_content.return_value = mock_response
        mock_get_client.return_value = mock_client
        
        with patch.dict(os.environ, {"GEMINI_API_KEY": "test-key"}):
            answer = answer_question(
                question="What is AI?",
                context="AI is Artificial Intelligence."
            )
            
            assert answer == "This is the generated answer."
            mock_client.models.generate_content.assert_called_once()
    
    @patch("services.gemini_service.get_gemini_client")
    def test_answer_question_with_history(self, mock_get_client):
        """Test answer generation with history"""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.text = "Answer with context"
        mock_client.models.generate_content.return_value = mock_response
        mock_get_client.return_value = mock_client
        
        history = [{"role": "user", "content": "Previous question"}]
        
        with patch.dict(os.environ, {"GEMINI_API_KEY": "test-key"}):
            answer = answer_question(
                question="Follow-up",
                context="Context",
                history=history
            )
            
            assert answer == "Answer with context"
    
    @patch("services.gemini_service.get_gemini_client")
    def test_answer_question_api_error(self, mock_get_client):
        """Test handling of API errors"""
        mock_client = Mock()
        mock_client.models.generate_content.side_effect = Exception("API Error")
        mock_get_client.return_value = mock_client
        
        with patch.dict(os.environ, {"GEMINI_API_KEY": "test-key"}):
            with pytest.raises(Exception, match="Failed to generate answer"):
                answer_question("Question", "Context")


class TestStreamingGeneration:
    """Test streaming answer generation (mocked)"""
    
    @pytest.mark.asyncio
    @patch("services.gemini_service.get_gemini_client")
    async def test_stream_answer_success(self, mock_get_client):
        """Test successful streaming generation"""
        # Mock the client and streaming response
        mock_client = Mock()
        
        # Create mock chunks
        mock_chunk1 = Mock()
        mock_chunk1.text = "Part 1 "
        mock_chunk2 = Mock()
        mock_chunk2.text = "Part 2"
        
        # Mock async iteration
        async def mock_stream():
            yield mock_chunk1
            yield mock_chunk2
        
        mock_response = Mock()
        mock_response.__aiter__ = lambda self: mock_stream()
        
        # Mock the aio.models.generate_content to return awaitable
        mock_aio = AsyncMock()
        mock_aio.models.generate_content.return_value = mock_response
        mock_client.aio = mock_aio
        
        mock_get_client.return_value = mock_client
        
        with patch.dict(os.environ, {"GEMINI_API_KEY": "test-key"}):
            tokens = []
            async for token in stream_answer("Question", "Context"):
                tokens.append(token)
            
            assert tokens == ["Part 1 ", "Part 2"]
    
    @pytest.mark.asyncio
    @patch("services.gemini_service.get_gemini_client")
    async def test_stream_answer_with_empty_chunks(self, mock_get_client):
        """Test streaming with some empty chunks"""
        mock_client = Mock()
        
        # Create mock chunks (some with empty text)
        mock_chunk1 = Mock()
        mock_chunk1.text = "Text"
        mock_chunk2 = Mock()
        mock_chunk2.text = None  # Empty chunk
        mock_chunk3 = Mock()
        mock_chunk3.text = " More"
        
        async def mock_stream():
            yield mock_chunk1
            yield mock_chunk2
            yield mock_chunk3
        
        mock_response = Mock()
        mock_response.__aiter__ = lambda self: mock_stream()
        
        mock_aio = AsyncMock()
        mock_aio.models.generate_content.return_value = mock_response
        mock_client.aio = mock_aio
        
        mock_get_client.return_value = mock_client
        
        with patch.dict(os.environ, {"GEMINI_API_KEY": "test-key"}):
            tokens = []
            async for token in stream_answer("Q", "C"):
                tokens.append(token)
            
            # Should skip the None chunk
            assert tokens == ["Text", " More"]
    
    @pytest.mark.asyncio
    @patch("services.gemini_service.get_gemini_client")
    async def test_stream_answer_api_error(self, mock_get_client):
        """Test handling of API errors during streaming"""
        mock_client = Mock()
        mock_aio = AsyncMock()
        mock_aio.models.generate_content.side_effect = Exception("Stream error")
        mock_client.aio = mock_aio
        mock_get_client.return_value = mock_client
        
        with patch.dict(os.environ, {"GEMINI_API_KEY": "test-key"}):
            with pytest.raises(Exception, match="Failed to stream answer"):
                async for _ in stream_answer("Q", "C"):
                    pass


# Configuration for running tests
if __name__ == "__main__":
    pytest.main([__file__, "-v"])
