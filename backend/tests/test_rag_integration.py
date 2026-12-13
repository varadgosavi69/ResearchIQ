"""
Integration tests for RAG service with Gemini and vector store.
Tests the full pipeline: document ingestion → retrieval → answer generation.
"""

import pytest
from unittest.mock import Mock, patch, AsyncMock
from langchain_core.documents import Document
from services import rag
from storage import vector_store


class TestRAGIntegration:
    """Test the full RAG pipeline with mocked LLM responses."""
    
    def setup_method(self):
        """Reset vector store before each test."""
        vector_store._store = None
        vector_store._doc_chunks.clear()
        vector_store._doc_metadata.clear()
    
    def test_provider_detection_gemini(self):
        """Test that Gemini is detected as primary provider."""
        with patch.dict('os.environ', {'GEMINI_API_KEY': 'test-key'}, clear=True):
            # Clear the cache to force re-evaluation
            rag._get_provider_type.cache_clear()
            rag.get_embeddings.cache_clear()
            
            provider = rag._get_provider_type()
            assert provider == "gemini"
    
    def test_provider_detection_groq(self):
        """Test that Groq is detected when only Groq key is present."""
        with patch.dict('os.environ', {'GROQ_API_KEY': 'test-key'}, clear=True):
            rag._get_provider_type.cache_clear()
            provider = rag._get_provider_type()
            assert provider == "groq"
    
    def test_provider_detection_openai(self):
        """Test that OpenAI is detected when only OpenAI key is present."""
        with patch.dict('os.environ', {'OPENAI_API_KEY': 'test-key'}, clear=True):
            rag._get_provider_type.cache_clear()
            provider = rag._get_provider_type()
            assert provider == "openai"
    
    def test_no_api_key_raises_error(self):
        """Test that missing API keys raises RuntimeError."""
        with patch.dict('os.environ', {}, clear=True):
            rag._get_provider_type.cache_clear()
            with pytest.raises(RuntimeError, match="No API key found"):
                rag._get_provider_type()
    
    def test_embeddings_with_gemini(self):
        """Test embeddings creation with Gemini provider."""
        with patch.dict('os.environ', {'GEMINI_API_KEY': 'test-key'}, clear=True):
            rag._get_provider_type.cache_clear()
            rag.get_embeddings.cache_clear()
            
            embeddings = rag.get_embeddings()
            # Should use HuggingFace embeddings for Gemini
            assert embeddings is not None
            assert hasattr(embeddings, 'embed_query')
    
    @patch('services.gemini_service.answer_question')
    def test_answer_question_with_gemini(self, mock_gemini):
        """Test answer generation using Gemini service."""
        mock_gemini.return_value = "The answer is 42."
        
        with patch.dict('os.environ', {'GEMINI_API_KEY': 'test-key'}, clear=True):
            rag._get_provider_type.cache_clear()
            
            answer = rag.answer_question(
                question="What is the answer?",
                context="The answer to everything is 42.",
                history=[]
            )
            
            assert answer == "The answer is 42."
            mock_gemini.assert_called_once()
            call_args = mock_gemini.call_args
            assert call_args[0][0] == "What is the answer?"
            assert call_args[0][1] == "The answer to everything is 42."
    
    @pytest.mark.asyncio
    @patch('services.gemini_service.stream_answer')
    async def test_stream_answer_with_gemini(self, mock_stream):
        """Test streaming answer generation using Gemini service."""
        async def mock_generator():
            for token in ["The ", "answer ", "is ", "42."]:
                yield token
        
        mock_stream.return_value = mock_generator()
        
        with patch.dict('os.environ', {'GEMINI_API_KEY': 'test-key'}, clear=True):
            rag._get_provider_type.cache_clear()
            
            tokens = []
            async for token in rag.stream_answer(
                question="What is the answer?",
                context="The answer to everything is 42.",
                history=[]
            ):
                tokens.append(token)
            
            assert tokens == ["The ", "answer ", "is ", "42."]
            mock_stream.assert_called_once()


class TestVectorStoreIntegration:
    """Test vector store operations with the RAG pipeline."""
    
    def setup_method(self):
        """Reset vector store before each test."""
        vector_store._store = None
        vector_store._doc_chunks.clear()
        vector_store._doc_metadata.clear()
    
    def test_add_document_to_empty_store(self):
        """Test adding first document to empty vector store."""
        with patch.dict('os.environ', {'GEMINI_API_KEY': 'test-key'}, clear=True):
            rag.get_embeddings.cache_clear()
            embeddings = rag.get_embeddings()
            
            chunks = [
                Document(
                    page_content="This is test content.",
                    metadata={"doc_id": "test-1", "source": "test.pdf", "page": 1}
                )
            ]
            
            metadata = {
                "id": "test-1",
                "filename": "test.pdf",
                "uploaded_at": "2026-12-12T10:00:00Z",
                "chunk_count": 1,
                "file_type": "pdf"
            }
            
            vector_store.add_document("test-1", metadata, chunks, embeddings)
            
            assert vector_store.get_store() is not None
            assert "test-1" in vector_store.get_doc_metadata()
    
    def test_add_multiple_documents(self):
        """Test adding multiple documents to vector store."""
        with patch.dict('os.environ', {'GEMINI_API_KEY': 'test-key'}, clear=True):
            rag.get_embeddings.cache_clear()
            embeddings = rag.get_embeddings()
            
            # Add first document
            chunks1 = [Document(
                page_content="First document content.",
                metadata={"doc_id": "doc-1", "source": "first.pdf", "page": 1}
            )]
            metadata1 = {
                "id": "doc-1",
                "filename": "first.pdf",
                "uploaded_at": "2026-12-12T10:00:00Z",
                "chunk_count": 1,
                "file_type": "pdf"
            }
            vector_store.add_document("doc-1", metadata1, chunks1, embeddings)
            
            # Add second document
            chunks2 = [Document(
                page_content="Second document content.",
                metadata={"doc_id": "doc-2", "source": "second.pdf", "page": 1}
            )]
            metadata2 = {
                "id": "doc-2",
                "filename": "second.pdf",
                "uploaded_at": "2026-12-12T10:01:00Z",
                "chunk_count": 1,
                "file_type": "pdf"
            }
            vector_store.add_document("doc-2", metadata2, chunks2, embeddings)
            
            # Verify both documents are in store
            metadata = vector_store.get_doc_metadata()
            assert len(metadata) == 2
            assert "doc-1" in metadata
            assert "doc-2" in metadata
    
    def test_remove_document(self):
        """Test removing a document from vector store."""
        with patch.dict('os.environ', {'GEMINI_API_KEY': 'test-key'}, clear=True):
            rag.get_embeddings.cache_clear()
            embeddings = rag.get_embeddings()
            
            # Add document
            chunks = [Document(
                page_content="Test content.",
                metadata={"doc_id": "test-1", "source": "test.pdf", "page": 1}
            )]
            metadata = {
                "id": "test-1",
                "filename": "test.pdf",
                "uploaded_at": "2026-12-12T10:00:00Z",
                "chunk_count": 1,
                "file_type": "pdf"
            }
            vector_store.add_document("test-1", metadata, chunks, embeddings)
            
            # Remove document
            result = vector_store.remove_document("test-1", embeddings)
            
            assert result is True
            assert "test-1" not in vector_store.get_doc_metadata()
            assert vector_store.get_store() is None  # Store is empty now
    
    def test_remove_nonexistent_document(self):
        """Test removing a document that doesn't exist."""
        with patch.dict('os.environ', {'GEMINI_API_KEY': 'test-key'}, clear=True):
            rag.get_embeddings.cache_clear()
            embeddings = rag.get_embeddings()
            
            result = vector_store.remove_document("nonexistent", embeddings)
            assert result is False
    
    def test_similarity_search(self):
        """Test similarity search retrieves relevant documents."""
        with patch.dict('os.environ', {'GEMINI_API_KEY': 'test-key'}, clear=True):
            rag.get_embeddings.cache_clear()
            embeddings = rag.get_embeddings()
            
            # Add documents with different content
            chunks = [
                Document(
                    page_content="Python is a programming language known for readability.",
                    metadata={"doc_id": "doc-1", "source": "python.pdf", "page": 1}
                ),
                Document(
                    page_content="Machine learning models require large datasets.",
                    metadata={"doc_id": "doc-2", "source": "ml.pdf", "page": 1}
                )
            ]
            metadata = {
                "id": "doc-1",
                "filename": "docs.pdf",
                "uploaded_at": "2026-12-12T10:00:00Z",
                "chunk_count": 2,
                "file_type": "pdf"
            }
            vector_store.add_document("doc-1", metadata, chunks, embeddings)
            
            # Search for Python-related content
            store = vector_store.get_store()
            results = store.similarity_search("What is Python?", k=1)
            
            assert len(results) == 1
            assert "Python" in results[0].page_content


class TestCitationHandling:
    """Test citation extraction from retrieved documents."""
    
    def test_citations_include_source_metadata(self):
        """Test that citations include source document and page information."""
        # Create mock documents with metadata
        docs = [
            Document(
                page_content="Test content from page 1.",
                metadata={"source": "test.pdf", "page": 1, "doc_id": "doc-1"}
            ),
            Document(
                page_content="Test content from page 2.",
                metadata={"source": "test.pdf", "page": 2, "doc_id": "doc-1"}
            )
        ]
        
        # Import formatting service to build citations
        from services.formatting import build_citations
        
        citations = build_citations(docs)
        
        assert len(citations) == 2
        assert citations[0].document == "test.pdf"
        assert citations[0].page == 1
        assert citations[1].page == 2
    
    def test_empty_retrieval_returns_empty_citations(self):
        """Test that empty retrieval results in empty citations."""
        from services.formatting import build_citations
        
        citations = build_citations([])
        assert len(citations) == 0


class TestErrorHandling:
    """Test error handling in the RAG pipeline."""
    
    def test_missing_api_key_error_message(self):
        """Test that missing API key provides helpful error message."""
        with patch.dict('os.environ', {}, clear=True):
            rag._get_provider_type.cache_clear()
            
            with pytest.raises(RuntimeError) as exc_info:
                rag._get_provider_type()
            
            error_msg = str(exc_info.value)
            assert "No API key found" in error_msg
            assert "GEMINI_API_KEY" in error_msg
    
    @patch('services.gemini_service.answer_question')
    def test_llm_error_propagates(self, mock_gemini):
        """Test that LLM errors are properly propagated."""
        mock_gemini.side_effect = Exception("API rate limit exceeded")
        
        with patch.dict('os.environ', {'GEMINI_API_KEY': 'test-key'}, clear=True):
            rag._get_provider_type.cache_clear()
            
            with pytest.raises(Exception, match="API rate limit exceeded"):
                rag.answer_question(
                    question="Test question",
                    context="Test context",
                    history=[]
                )
