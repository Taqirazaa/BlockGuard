"""
FAISS Vector Store with SQLite metadata storage
Replaces pickle-based metadata with SQL database for better scalability
"""

import faiss
import numpy as np
import sqlite3
import os
import json
import logging
from typing import List, Dict, Any, Tuple, Optional
from datetime import datetime
import uuid

logger = logging.getLogger(__name__)


class FaissVectorStore:
    """
    FAISS vector store with SQLite metadata storage
    """
    
    def __init__(self, dimension: int = 768):
        """
        Initialize vector store
        
        Args:
            dimension: Embedding dimension
        """
        self.dimension = dimension
        self.index = faiss.IndexFlatL2(dimension)
        self.db_connection: Optional[sqlite3.Connection] = None
        self.db_path: Optional[str] = None
    
    def _init_database(self, directory: str) -> None:
        """
        Initialize SQLite database for metadata storage
        
        Args:
            directory: Directory for database file
        """
        os.makedirs(directory, exist_ok=True)
        self.db_path = os.path.join(directory, "metadata.db")
        
        self.db_connection = sqlite3.connect(self.db_path, check_same_thread=False)
        cursor = self.db_connection.cursor()
        
        # Create metadata table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS chunks (
                chunk_id TEXT PRIMARY KEY,
                embedding_id INTEGER NOT NULL,
                source TEXT NOT NULL,
                content TEXT NOT NULL,
                content_preview TEXT,
                metadata_json TEXT,
                created_at TEXT NOT NULL,
                UNIQUE(embedding_id)
            )
        """)
        
        # Create index for faster lookups
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_source ON chunks(source)
        """)
        
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_embedding_id ON chunks(embedding_id)
        """)
        
        self.db_connection.commit()
        logger.info(f"Initialized SQLite database at {self.db_path}")
    
    def add_embeddings(
        self,
        embeddings: List[List[float]],
        metadatas: List[Dict[str, Any]]
    ) -> None:
        """
        Add embeddings and their corresponding metadata to the index
        
        Args:
            embeddings: List of embedding vectors
            metadatas: List of metadata dictionaries
            
        Raises:
            ValueError: If embeddings and metadata counts don't match
        """
        if not embeddings:
            logger.warning("No embeddings to add")
            return
        
        if len(embeddings) != len(metadatas):
            raise ValueError("Number of embeddings and metadata items must match")
        
        if self.db_connection is None:
            raise RuntimeError("Database not initialized. Call load_index() or save_index() first.")
        
        # Get current index size (starting embedding_id)
        start_id = self.index.ntotal
        
        # Add vectors to FAISS index
        vectors = np.array(embeddings).astype('float32')
        self.index.add(vectors)
        
        # Add metadata to SQLite
        cursor = self.db_connection.cursor()
        timestamp = datetime.utcnow().isoformat() + "Z"
        
        for i, metadata in enumerate(metadatas):
            chunk_id = str(uuid.uuid4())
            embedding_id = start_id + i
            
            # Extract key fields
            source = metadata.get('source', 'unknown')
            content = metadata.get('content', '')
            content_preview = content[:200] if content else ''
            
            # Store full metadata as JSON
            metadata_json = json.dumps(metadata)
            
            try:
                cursor.execute("""
                    INSERT INTO chunks (chunk_id, embedding_id, source, content, content_preview, metadata_json, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (chunk_id, embedding_id, source, content, content_preview, metadata_json, timestamp))
            except sqlite3.IntegrityError as e:
                logger.error(f"Failed to insert chunk {chunk_id}: {e}")
                continue
        
        self.db_connection.commit()
        logger.info(f"Added {len(embeddings)} embeddings to index (total: {self.index.ntotal})")
    
    def search(
        self,
        query_vector: List[float],
        k: int = 5,
        source_filter: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Search for the top k nearest neighbors
        
        Args:
            query_vector: Query embedding vector
            k: Number of results to return
            source_filter: Optional filter by source
            
        Returns:
            List of result dictionaries with chunk_id, source, content, distance, and metadata
        """
        if self.index.ntotal == 0:
            logger.warning("Index is empty")
            return []
        
        if self.db_connection is None:
            raise RuntimeError("Database not initialized")
        
        # Perform FAISS search
        query_np = np.array([query_vector]).astype('float32')
        distances, indices = self.index.search(query_np, min(k * 2, self.index.ntotal))  # Get more results for filtering
        
        # Retrieve metadata from SQLite
        cursor = self.db_connection.cursor()
        results = []
        
        for i, idx in enumerate(indices[0]):
            if idx == -1:
                continue
            
            # Query metadata
            cursor.execute("""
                SELECT chunk_id, source, content, content_preview, metadata_json
               FROM chunks
                WHERE embedding_id = ?
            """, (int(idx),))
            
            row = cursor.fetchone()
            if row:
                chunk_id, source, content, content_preview, metadata_json = row
                
                # Apply source filter if specified
                if source_filter and source != source_filter:
                    continue
                
                # Parse metadata
                try:
                    metadata = json.loads(metadata_json)
                except json.JSONDecodeError:
                    metadata = {}
                
                results.append({
                    'chunk_id': chunk_id,
                    'source': source,
                    'content': content,
                    'content_preview': content_preview,
                    'distance': float(distances[0][i]),
                    'metadata': metadata
                })
                
                # Stop if we have enough results
                if len(results) >= k:
                    break
        
        logger.debug(f"Search returned {len(results)} results")
        return results
    
    def save_index(self, directory: str) -> None:
        """
        Save the FAISS index and initialize SQLite database
        
        Args:
            directory: Directory to save index and database
        """
        os.makedirs(directory, exist_ok=True)
        
        # Save FAISS index
        index_path = os.path.join(directory, "index.faiss")
        faiss.write_index(self.index, index_path)
        logger.info(f"Saved FAISS index to {index_path}")
        
        # Initialize database if not already done
        if self.db_connection is None:
            self._init_database(directory)
        
        logger.info(f"Index saved with {self.index.ntotal} vectors")
    
    def load_index(self, directory: str) -> bool:
        """
        Load the FAISS index and connect to SQLite database
        
        Args:
            directory: Directory containing index and database
            
        Returns:
            True if successful, False otherwise
        """
        index_path = os.path.join(directory, "index.faiss")
        db_path = os.path.join(directory, "metadata.db")
        
        if not os.path.exists(index_path):
            logger.warning(f"Index file not found: {index_path}")
            return False
        
        if not os.path.exists(db_path):
            logger.warning(f"Database file not found: {db_path}")
            return False
        
        try:
            # Load FAISS index
            self.index = faiss.read_index(index_path)
            logger.info(f"Loaded FAISS index with  {self.index.ntotal} vectors")
            
            # Connect to SQLite database
            self.db_connection = sqlite3.connect(db_path, check_same_thread=False)
            self.db_path = db_path
            logger.info(f"Connected to database: {db_path}")
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to load index: {e}")
            return False
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Get statistics about the vector store
        
        Returns:
            Dictionary with statistics
        """
        stats = {
            'total_vectors': self.index.ntotal,
            'dimension': self.dimension,
            'index_type': 'IndexFlatL2'
        }
        
        if self.db_connection:
            cursor = self.db_connection.cursor()
            
            # Count chunks
            cursor.execute("SELECT COUNT(*) FROM chunks")
            stats['total_chunks'] = cursor.fetchone()[0]
            
            # Count unique sources
            cursor.execute("SELECT COUNT(DISTINCT source) FROM chunks")
            stats['unique_sources'] = cursor.fetchone()[0]
            
            # Get sources
            cursor.execute("SELECT DISTINCT source FROM chunks")
            stats['sources'] = [row[0] for row in cursor.fetchall()]
            
            # Get last update time
            cursor.execute("SELECT MAX(created_at) FROM chunks")
            last_update = cursor.fetchone()[0]
            stats['last_updated'] = last_update
        
        return stats
    
    def close(self) -> None:
        """Close database connection"""
        if self.db_connection:
            self.db_connection.close()
            self.db_connection = None
            logger.info("Closed database connection")
    
    def __del__(self):
        """Cleanup on deletion"""
        self.close()
