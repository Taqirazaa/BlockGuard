"""
RAG Pipeline with auto-building and incremental indexing support
"""

import os
import google.generativeai as genai
from typing import Dict, Any, List
import logging

from .loader import load_documents
from .chunker import chunk_documents
from .embedder import GeminiEmbedder
from .vectorstore import FaissVectorStore
from .retriever import Retriever
from utils.model_manager import get_model

logger = logging.getLogger(__name__)


class RagPipeline:
    """
    RAG pipeline with automatic index building and incremental updates
    """
    
    def __init__(
        self,
        knowledge_base_path: str = "data/knowledge_base",
        index_path: str = "data/rag_index"
    ):
        """
        Initialize RAG pipeline
        
        Args:
            knowledge_base_path: Path to knowledge base documents
            index_path: Path to save/load FAISS index
        """
        self.knowledge_base_path = knowledge_base_path
        self.index_path = index_path
        self.api_key = os.getenv("GEMINI_API_KEY")
        
        if not self.api_key:
            logger.warning("GEMINI_API_KEY not found - RAG will use fallback mode")
        
        # Initialize components
        self.embedder = GeminiEmbedder(api_key=self.api_key)
        self.vectorstore = FaissVectorStore()
        self.retriever = Retriever(self.vectorstore, self.embedder)
        
        # Initialize generative model
        if self.api_key:
            # use get_model to respect tiering and retries
            try:
                self.model = get_model("lite")
            except Exception as e:
                logger.warning(f"Failed to load RAG model: {e}")
                self.model = None
        else:
            self.model = None
        
        self.index_loaded = False
    
    def initialize_index(self) -> bool:
        """
        Initialize the index by loading existing or building new
        
        Returns:
            True if index is ready, False otherwise
        """
        if self.index_loaded:
            return True
        
        # Try to load existing index
        if self.vectorstore.load_index(self.index_path):
            logger.info("Loaded existing RAG index")
            self.index_loaded = True
            return True
        
        # Build new index
        logger.info("No existing index found. Building new index...")
        success = self.build_index(incremental=False)
        self.index_loaded = success
        return success
    
    def build_index(self, incremental: bool = False) -> bool:
        """
        Build or rebuild the vector index
        
        Args:
            incremental: If True, only add new documents. If False, rebuild from scratch.
            
        Returns:
            True if successful, False otherwise
        """
        try:
            logger.info(f"Building index (incremental={incremental})...")
            
            # Load documents
            logger.info(f"Loading documents from {self.knowledge_base_path}...")
            docs = load_documents(self.knowledge_base_path)
            
            if not docs:
                logger.warning("No documents found to index")
                return False
            
            # Ensure vectorstore is ready if incremental
            if incremental and not self.index_loaded:
                logger.info("Incremental mode: Checking for existing index...")
                if self.vectorstore.load_index(self.index_path):
                    self.index_loaded = True
                    logger.info("Loaded existing index for incremental update.")
                else:
                    logger.warning("Incremental build requested but no index found. Switching to full rebuild.")
                    incremental = False

            logger.info(f"Loaded {len(docs)} documents")
            
            # Chunk documents
            logger.info("Chunking documents...")
            chunks = chunk_documents(docs)
            logger.info(f"Created {len(chunks)} chunks")
            
            # Generate embeddings
            logger.info("Generating embeddings...")
            texts = [chunk['content'] for chunk in chunks]
            embeddings = self.embedder.embed_batch(texts)
            
            # Filter out failed embeddings
            valid_embeddings = []
            valid_chunks = []
            for i, emb in enumerate(embeddings):
                if emb:
                    valid_embeddings.append(emb)
                    valid_chunks.append(chunks[i])
            
            if not valid_embeddings:
                logger.error("Failed to generate any embeddings")
                return False
            
            logger.info(f"Generated {len(valid_embeddings)} valid embeddings")
            
            # If not incremental, clear existing index
            if not incremental:
                self.vectorstore = FaissVectorStore()
                # Initialize DB/Path before adding (Fix for RuntimeError: Database not initialized)
                self.vectorstore.save_index(self.index_path)
                self.retriever = Retriever(self.vectorstore, self.embedder)
            
            # Add embeddings to vectorstore
            self.vectorstore.add_embeddings(valid_embeddings, valid_chunks)
            
            # Save index
            self.vectorstore.save_index(self.index_path)
            logger.info(f"Index {'updated' if incremental else 'built'} and saved successfully")
            
            self.index_loaded = True
            return True
            
        except Exception as e:
            logger.error(f"Failed to build index: {str(e)}", exc_info=True)
            return False
    
    def get_index_status(self) -> Dict[str, Any]:
        """
        Get status of the vector index
        
        Returns:
            Dictionary with index status information
        """
        index_exists = os.path.exists(os.path.join(self.index_path, "index.faiss"))
        db_exists = os.path.exists(os.path.join(self.index_path, "metadata.db"))
        
        status = {
            "exists": index_exists and db_exists,
            "index_path": self.index_path,
            "knowledge_base_path": self.knowledge_base_path,
            "loaded": self.index_loaded
        }
        
        if index_exists and db_exists and self.index_loaded:
            try:
                stats = self.vectorstore.get_stats()
                status.update(stats)
                status["status"] = "ready"
            except Exception as e:
                logger.error(f"Failed to get index stats: {str(e)}")
                status["status"] = "error"
                status["error"] = str(e)
        elif index_exists and db_exists:
            status["status"] = "not_loaded"
        else:
            status["status"] = "missing"
            status["total_chunks"] = 0
        
        return status
    
    def run_rag(self, query: str, agent_outputs: Dict[str, Any]) -> Dict[str, Any]:
        """
        Run the RAG pipeline
        
        Args:
            query: User query
            agent_outputs: Outputs from all agents
            
        Returns:
            Dictionary with report and retrieved chunks
        """
        try:
            # Ensure index is initialized
            if not self.index_loaded:
                self.initialize_index()
            
            # Retrieve relevant documents
            retrieved_docs = self.retriever.retrieve(query, k=5)
            
            # Build context from retrieved documents
            context_text = "\n\n".join([
                f"[Source: {doc['source']}]\n{doc['content']}"
                for doc in retrieved_docs
            ])
            
            # Prepare agent summary
            agent_summary = "\n".join([
                f"{agent}: {output.get('summary', str(output))}"
                for agent, output in agent_outputs.items()
            ])
            
            # Build prompt
            prompt = f"""You are a senior security compliance auditor for BlockGuard.

User Query: {query}

Agent Findings:
{agent_summary}

Relevant Regulatory Context:
{context_text if context_text else "No specific regulatory context available."}

Task:
Generate a comprehensive audit report answering the user's query.
Map findings to ISO 27001 or other relevant controls where applicable.

Structure your response as follows:
1. Executive Summary
2. Detailed Findings (incorporating Agent Findings)
3. Compliance Analysis
   - For each finding, identify relevant control numbers and descriptions
   - Explain compliance status
4. Recommended Remediation
5. METADATA_JSON
   (CRITICAL: Provide ONLY a valid JSON object here, no markdown formatting around it)
   {{
       "false_positive_risk": "Assessment of Type I error probability (Low/Medium/High) - Explanation",
       "false_negative_risk": "Assessment of Type II error probability (Low/Medium/High) - Explanation",
       "risk_score": 0,  // Integer 0-100
       "confidence_score": 0.0  // Float 0.0-1.0
   }}

If the context does not contain specific controls relevant to the query, state that clearly but still provide general security best practices."""
            
            # Generate response
            report_metadata = {}
            usage = {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}
            
            if self.model:
                try:
                    response = self.model.generate_content(prompt)
                    report_text = response.text
                    
                    if hasattr(response, 'usage_metadata'):
                        usage = {
                            "prompt_tokens": response.usage_metadata.prompt_token_count,
                            "completion_tokens": response.usage_metadata.candidates_token_count,
                            "total_tokens": response.usage_metadata.total_token_count
                        }
                    
                    # Attempt to extract JSON metadata
                    try:
                        import json
                        import re
                        
                        # Look for the JSON block at the end
                        json_match = re.search(r'METADATA_JSON\s*(\{.*\})', report_text, re.DOTALL)
                        if json_match:
                            json_str = json_match.group(1)
                            report_metadata = json.loads(json_str)
                            # Remove the JSON block from the distinct report text to keep it clean
                            report_text = report_text.replace("METADATA_JSON", "").replace(json_str, "").strip()
                        else:
                            # Fallback: try to find the last JSON object in the text
                            json_candidates = re.findall(r'(\{[\s\S]*?\})', report_text)
                            if json_candidates:
                                # Start from the end
                                for candidate in reversed(json_candidates):
                                    try:
                                        data = json.loads(candidate)
                                        if "false_positive_risk" in data:
                                            report_metadata = data
                                            report_text = report_text.replace(candidate, "").strip()
                                            break
                                    except:
                                        continue
                    except Exception as parse_error:
                        logger.warning(f"Failed to parse metadata JSON: {parse_error}")
                        
                except Exception as e:
                    logger.error(f"Gemini generation failed: {str(e)}")
                    report_text = f"Error generating report: {str(e)}"
            else:
                report_text = "RAG report generation unavailable (no API key)"
            
            return {
                "report": report_text,
                "retrieved_chunks": retrieved_docs,
                "agent_context": agent_outputs,
                "report_metadata": report_metadata,
                "token_usage": usage
            }
            
        except Exception as e:
            logger.error(f"RAG pipeline failed: {str(e)}", exc_info=True)
            return {
                "report": f"Error generating RAG response: {str(e)}",
                "retrieved_chunks": [],
                "agent_context": agent_outputs,
                "error": str(e)
            }
