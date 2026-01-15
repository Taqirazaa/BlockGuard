"""
Retriever for RAG pipeline
Updated to work with SQLite-based vectorstore
"""

from typing import List, Dict, Any, Optional
from .embedder import GeminiEmbedder
from .vectorstore import FaissVectorStore
import logging

logger = logging.getLogger(__name__)


class Retriever:
    """
    Document retriever using FAISS vectorstore and Gemini embeddings
    """
    
    def __init__(self, vectorstore: FaissVectorStore, embedder: GeminiEmbedder):
        """
        Initialize retriever
        
        Args:
            vectorstore: FAISS vector store instance
            embedder: Gemini embedder instance
        """
        self.vectorstore = vectorstore
        self.embedder = embedder
    
    def retrieve(
        self,
        query: str,
        k: int = 5,
        source_filter: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Retrieve relevant documents for a given query
        
        Args:
            query: Query string
            k: Number of results to return
            source_filter: Optional source filter
            
        Returns:
            List of result dictionaries with chunk_id, source, content, and distance
        """
        try:
            # Generate query embedding
            query_embedding = self.embedder.embed_query(query)
            if not query_embedding:
                logger.warning("Failed to generate query embedding")
                return []
            
            # Search vectorstore
            results = self.vectorstore.search(
                query_embedding,
                k=k,
                source_filter=source_filter
            )
            
            logger.info(f"Retrieved {len(results)} documents for query: {query[:50]}...")
            return results
            
        except Exception as e:
            logger.error(f"Retrieval failed: {str(e)}", exc_info=True)
            return []
