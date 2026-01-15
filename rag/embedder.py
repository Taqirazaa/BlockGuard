"""
Gemini Embedder for RAG
"""

import os
import google.generativeai as genai
from typing import List, Optional
import time
import logging

logger = logging.getLogger(__name__)

class GeminiEmbedder:
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY not found in environment variables or passed to constructor.")
        
        genai.configure(api_key=self.api_key)
        self.model = "models/text-embedding-004"

    def embed_text(self, text: str) -> List[float]:
        """Embeds a single string."""
        try:
            result = genai.embed_content(
                model=self.model,
                content=text,
                task_type="retrieval_document",
                title="Embedding of single text"
            )
            return result['embedding']
        except Exception as e:
            logger.error(f"Error embedding text: {e}")
            return []

    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        """Embeds a batch of strings."""
        embeddings = []
        
        # Process serially to respect Free Tier limits, but maintain alignment
        for text in texts:
            emb = self.embed_text(text)
            
            # CRITICAL FIX: Always append, even if empty. 
            # This ensures len(embeddings) == len(texts) so indices match.
            embeddings.append(emb)
            
            # Simple rate limiting
            time.sleep(0.1) 
            
        return embeddings

    def embed_query(self, text: str) -> List[float]:
        """Embeds a query string."""
        try:
            result = genai.embed_content(
                model=self.model,
                content=text,
                task_type="retrieval_query"
            )
            return result['embedding']
        except Exception as e:
            logger.error(f"Error embedding query: {e}")
            return []