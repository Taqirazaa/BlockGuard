"""
RAG API Routes
Endpoints for RAG pipeline management and report generation
"""

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel
from typing import List, Dict, Any, Optional, Union

import logging
import os

from services.agent_orchestrator import AgentOrchestrator
from rag.rag_pipeline import RagPipeline

logger = logging.getLogger(__name__)

router = APIRouter()

# Initialize global instances (Lazy loaded)
orchestrator = None
rag_pipeline = None

class RagReportRequest(BaseModel):
    """Request model for RAG report generation"""
    query: str
    contract_data: Union[Dict[str, Any], List[Dict[str, Any]]]
    blockchain_type: str = "ethereum"
    audit_config: Dict[str, Any] = {}

    class Config:
        json_schema_extra = {
            "example": {
                "query": "Is this contract compliant with ISO 27001 access control policies?",
                "contract_data": [{"from": "0x123...", "value": 1000}],
                "blockchain_type": "ethereum"
            }
        }


@router.post("/report", summary="Generate RAG-augmented audit report")
async def generate_rag_report(request: RagReportRequest):
    """
    Run all agents and generate a comprehensive report using RAG
    
    This endpoint:
    1. Runs ComplianceChecker, AnomalyDetector, and PatternDetector in parallel
    2. Aggregates results through RiskAssessor  
    3. Enhances findings with RAG-based recommendations from knowledge base
    
    Returns:
        Comprehensive audit report with agent findings and RAG-enhanced recommendations
    """
    try:
        # Lazy init
        global orchestrator
        if orchestrator is None:
            orchestrator = AgentOrchestrator()
            
        data_input = request.contract_data
        if isinstance(data_input, dict):
            # If it's a direct contract object, wrap it
            data_input = [data_input]
            
        result = await orchestrator.run_audit(
            data_input,
            request.query,
            request.blockchain_type,
            request.audit_config
        )
        return result
    except Exception as e:
        logger.error(f"RAG report generation failed: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"RAG report generation failed: {str(e)}"
        )


@router.post("/rebuild-index", summary="Rebuild RAG vector index")
async def rebuild_index(incremental: bool = Query(False, description="If true, add new documents. If false, rebuild from scratch.")):
    """
    Rebuild the RAG vector index
    
    Args:
        incremental: If true, only add new documents. If false, rebuild from scratch.
    
    Returns:
        Status of the index rebuild operation
    """
    try:
        global rag_pipeline
        if rag_pipeline is None:
            rag_pipeline = RagPipeline()
            
        logger.info(f"Starting index rebuild (incremental={incremental})")
        success = rag_pipeline.build_index(incremental=incremental)
        
        if success:
            status = rag_pipeline.get_index_status()
            return {
                "success": True,
                "message": f"Index {'updated' if incremental else 'rebuilt'} successfully",
                "status": status
            }
        else:
            raise HTTPException(
                status_code=500,
                detail="Index rebuild failed. Check logs for details."
            )
    except Exception as e:
        logger.error(f"Index rebuild failed: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Index rebuild failed: {str(e)}"
        )


@router.get("/index-status", summary="Get RAG index status")
async def get_index_status():
    """
    Get current status of the RAG vector index
    
    Returns:
        Dict with index status including total_chunks, sources, status
    """
    try:
        global rag_pipeline
        if rag_pipeline is None:
             rag_pipeline = RagPipeline()
             
        status = rag_pipeline.get_index_status()
        return status
    except Exception as e:
        logger.error(f"Failed to get index status: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get index status: {str(e)}"
        )


@router.get("/knowledge-base-files", summary="List knowledge base files")
async def list_knowledge_base_files():
    """
    List all files in the knowledge base directory
    
    Returns:
        List of filenames and their sizes
    """
    try:
        global rag_pipeline
        if rag_pipeline is None:
             rag_pipeline = RagPipeline()
             
        kb_path = rag_pipeline.knowledge_base_path
        
        if not os.path.exists(kb_path):
            return {
                "knowledge_base_path": kb_path,
                "exists": False,
                "files": []
            }
        
        files = []
        for filename in os.listdir(kb_path):
            filepath = os.path.join(kb_path, filename)
            if os.path.isfile(filepath):
                files.append({
                    "filename": filename,
                    "size_bytes": os.path.getsize(filepath),
                    "extension": os.path.splitext(filename)[1]
                })
        
        return {
            "knowledge_base_path": kb_path,
            "exists": True,
            "file_count": len(files),
            "files": files
        }
        
    except Exception as e:
        logger.error(f"Failed to list knowledge base files: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to list knowledge base files: {str(e)}"
        )
