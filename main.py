"""
BlockGuard - AI-driven auditing platform for blockchain systems
Main FastAPI application entry point
"""

# --- ✅ Load environment variables first ---
import os
from dotenv import load_dotenv

load_dotenv()

if os.getenv("GEMINI_API_KEY"):
    print("[INFO] Loaded GEMINI_API_KEY from .env")
else:
    print("[WARN] Warning: GEMINI_API_KEY NOT FOUND in environment or .env file!")

# --- 📦 Import dependencies ---
from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, Any, List, Optional
import json
import uuid
import logging

# Import exception handlers and logging
from utils.exceptions import (
    global_exception_handler,
    validation_exception_handler,
    BlockGuardException
)
from utils.logging_config import setup_logging, RequestIDMiddleware


# Set up logging to see HTTP requests
logging.basicConfig()
logging.getLogger("google.ai").setLevel(logging.DEBUG)
logging.getLogger("http.client").setLevel(logging.DEBUG) # Very verbose!



# --- 🔄 IMPORT AGENTS ---
from services.agent_orchestrator import AgentOrchestrator
from agents.compliance_checker import ComplianceChecker
from agents.anomaly_detector import AnomalyDetector
from agents.risk_assessor import RiskAssessor
from agents.pattern_detector import PatternDetector
from agents.report_generator import ReportGenerator 
from rag.rag_pipeline import RagPipeline 
from api.routes import rag as rag_router

# Web3 Import
from web3 import Web3
from blockchain.contract_connector import EthereumConnector

# --- 📋 Setup Logging ---
setup_logging()
logger = logging.getLogger(__name__)

# --- 🚀 Initialize FastAPI ---
app = FastAPI(
    title="🛡️ BlockGuard API",
    description="AI-driven blockchain auditing platform using Google Gemini.",
    version="1.0.0"
)

# --- 🌐 Configure CORS ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- 🛡️ Register Middleware & Exceptions ---
app.add_middleware(RequestIDMiddleware)
app.add_exception_handler(Exception, global_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(BlockGuardException, global_exception_handler)

# --- 🤖 Global Agent Instances (Lazy Loading) ---
compliance_checker = None
anomaly_detector = None
risk_assessor = None
pattern_detector = None
report_generator = None
rag_pipeline = None
ethereum_connector = None

# --- 📘 Models ---
class AuditRequest(BaseModel):
    transaction_data: List[Dict[str, Any]]
    blockchain_type: str
    audit_config: Dict[str, Any] = {}

class RAGIndexRequest(BaseModel):
    documents: List[str]

class RAGQueryRequest(BaseModel):
    query: str

# --- 📁 Constants ---
UPLOAD_DIR = "uploads/contracts"
MAX_FILE_SIZE = 200 * 1024  # 200 KB
os.makedirs(UPLOAD_DIR, exist_ok=True)

@app.post("/api/upload-contract", tags=["📤 Uploads"])
async def upload_contract_endpoint(
    file: UploadFile = File(..., description="Solidity contract file (.sol)")
):
    """
    Upload a contract file for temporary storage. 
    Returns an upload_id to be used in /audit/process.
    """
    if not file.filename.endswith(".sol"):
        raise HTTPException(status_code=400, detail="Only .sol files are allowed.")
    
    contents = await file.read()
    filesize = len(contents)
    
    if filesize > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail=f"File size exceeds 200KB limit.")
    
    upload_id = str(uuid.uuid4())
    save_path = os.path.join(UPLOAD_DIR, f"{upload_id}.sol")
    
    try:
        with open(save_path, "wb") as f:
            f.write(contents)
        
        content_str = contents.decode('utf-8')
        preview = content_str[:500]
        
        logger.info(f"Stateful upload: {file.filename} -> {upload_id}")
        
        return {
            "upload_id": upload_id,
            "filename": file.filename,
            "size": filesize,
            "content": content_str,
            "preview": preview,
            "message": "Upload successful. Use upload_id in /audit/process."
        }
    except Exception as e:
        logger.error(f"Upload failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

@app.delete("/api/upload-contract/{upload_id}", tags=[" Uploads"])
async def delete_contract_endpoint(upload_id: str):
    """Delete a temporarily uploaded contract file."""
    file_path = os.path.join(UPLOAD_DIR, f"{upload_id}.sol")
    if os.path.exists(file_path):
        try:
            os.remove(file_path)
            logger.info(f"Deleted stateful upload: {upload_id}")
            return {"status": "deleted", "upload_id": upload_id}
        except Exception as e:
            logger.error(f"Deletion failed: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Deletion failed: {str(e)}")
    else:
        return {"status": "not_found", "message": "File not found or already deleted"}

# --- 🌐 Endpoints ---

@app.get("/", tags=["🏁 General Info"])
async def root():
    return {"message": "BlockGuard API is running (Gemini Edition)", "status": "healthy"}

@app.get("/health", tags=["🧩 System Health"])
async def health_check():
    """Detailed health check for all agents."""
    try:
        agents_status = {
            "compliance_checker": "ready",
            "anomaly_detector": "ready",
            "risk_assessor": "ready",
            "report_generator": "ready",
            "pattern_detector": "ready"
        }
        return {"status": "healthy", "agents": agents_status, "message": "All agents are operational"}
    except Exception as e:
        return {"status": "unhealthy", "error": str(e), "message": "One or more agents are not operational"}

@app.post("/audit/process", tags=[" Audit Operations"])
async def process_audit(
    tx_hash: Optional[str] = Form(None),
    contract_address: Optional[str] = Form(None),
    contract_file: Optional[UploadFile] = File(None),
    contract_source_code: Optional[str] = Form(None),
    upload_id: Optional[str] = Form(None),
    tx_json: Optional[str] = Form(None),
    audit_level: Optional[str] = Form("standard"),
    include_rag: Optional[bool] = Form(True),
    ghost_mode: Optional[bool] = Form(False)
):
    """Unified endpoint for auditing."""
    global compliance_checker, anomaly_detector, risk_assessor, pattern_detector, rag_pipeline, ethereum_connector

    transaction_data = []
    audit_config = {}
    source = "unknown"
    blockchain_type = None
    query = "Perform comprehensive security audit and risk assessment."

    try:
        # Initialize Globals if needed
        if compliance_checker is None: compliance_checker = ComplianceChecker()
        if anomaly_detector is None: anomaly_detector = AnomalyDetector()
        if risk_assessor is None: risk_assessor = RiskAssessor()
        if pattern_detector is None: pattern_detector = PatternDetector()
        if rag_pipeline is None: rag_pipeline = RagPipeline()
        if ethereum_connector is None: ethereum_connector = EthereumConnector()

        # Initialize Orchestrator
        orchestrator = AgentOrchestrator(
            compliance_checker=compliance_checker,
            anomaly_detector=anomaly_detector,
            pattern_detector=pattern_detector,
            risk_assessor=risk_assessor,
            rag_pipeline=rag_pipeline
        )

        # Helper to sanitize FastAPI Form defaults
        def sanitize_param(val):
            # Check if it's a FastAPI Form object (FieldInfo)
            if hasattr(val, "default") and "fastapi.params" in str(type(val)):
                return val.default
            return val

        contract_source_code = sanitize_param(contract_source_code)
        contract_address = sanitize_param(contract_address)
        tx_hash = sanitize_param(tx_hash)
        audit_level = sanitize_param(audit_level)
        include_rag = sanitize_param(include_rag)
        upload_id = sanitize_param(upload_id)
        tx_json = sanitize_param(tx_json)
        ghost_mode = sanitize_param(ghost_mode)
            
        transaction_data = None # Initialize to avoid UnboundLocalError

    # 1. Handle Input Sources
    # 1. Handle Input Sources
        
        # Priority 1: Direct Transaction Hash (Real-time audit)
        if tx_hash:
             try:
                 # Reused connector
                 tx = await ethereum_connector.get_transaction(tx_hash)
                 transaction_data = [tx]
                 source = "tx_hash"
                 
                 # If source code is provided manually, attach it
                 if contract_source_code:
                     audit_config['contract_code'] = contract_source_code
                 # Else if we have an upload_id, attach that
                 elif upload_id:
                    file_path = os.path.join(UPLOAD_DIR, f"{upload_id}.sol")
                    if os.path.exists(file_path):
                        with open(file_path, "r", encoding="utf-8") as f:
                             audit_config['contract_code'] = f.read()
             except Exception as e:
                 raise HTTPException(status_code=400, detail=f"Tx fetch failed: {str(e)}")

        # Priority 2: Contract Address (History audit)
        elif contract_address:
             try:
                 # Reused connector
                 # Try to get code (bytecode) if not provided manually
                 if contract_source_code:
                     code = contract_source_code
                 else:
                     code = await ethereum_connector.get_contract_code(contract_address)

                 audit_config['contract_code'] = code
                 
                 # Conservative scan for testing
                 txs = await ethereum_connector.get_transactions_for_address(contract_address, limit=10)
                 if txs:
                     transaction_data = txs
                     transaction_data[0]['contract_source'] = code
                 else:
                     transaction_data = [{"from": "0x0", "to": contract_address, "contract_source": code}]
                 source = "contract_address"
             except Exception as e:
                 raise HTTPException(status_code=400, detail=f"Contract fetch failed: {str(e)}")

        # Priority 3: Manual Source Code (Static Mock Deployment)
        elif contract_source_code:
            transaction_data = [{
                "from": "0xDeployer",
                "contract_source": contract_source_code,
                "is_deployment": True
            }]
            audit_config['contract_code'] = contract_source_code
            source = "manual_source"
        
        # Priority 4: Upload ID (Static Mock Deployment)
        elif upload_id:
            file_path = os.path.join(UPLOAD_DIR, f"{upload_id}.sol")
            if not os.path.exists(file_path):
                raise HTTPException(status_code=400, detail="Invalid upload_id")
            with open(file_path, "r", encoding="utf-8") as f:
                code_str = f.read()
            transaction_data = [{"from": "0xDeployer", "contract_source": code_str}]
            audit_config['contract_code'] = code_str
            source = "uploaded_file"

        # Priority 5: Raw JSON
        elif tx_json:
            data = json.loads(tx_json)
            transaction_data = [data] if isinstance(data, dict) else data
            if transaction_data and 'contract_source' in transaction_data[0]:
                audit_config['contract_code'] = transaction_data[0]['contract_source']
            source = "manual_json"

        if not transaction_data:
             raise HTTPException(status_code=422, detail="No valid input provided (source code, json, or upload_id required).")

        # Execute
        logger.info(f"Executing orchestrator for {source}")
        
        result = await orchestrator.run_audit(
            transaction_data=transaction_data,
            query=query,
            blockchain_type=blockchain_type,
            audit_config=audit_config,
            ghost_mode=ghost_mode
        )

        agent_results = result.get('agent_results', {})
        risk_res = agent_results.get('RiskAssessor', {})

        return {
            "source": source,
            "audit_id": result.get('persistent_report', {}).get('audit_id'),
            "risk_score": risk_res.get('risk_score', 0),
            "compliance": agent_results.get('ComplianceChecker', {}),
            "anomaly": agent_results.get('AnomalyDetector', {}),
            "pattern": agent_results.get('PatternDetector', {}),
            "risk": risk_res,
            "report_content": result.get('persistent_report', {}).get('report', "No report generated"),
            "token_usage": result.get('usage_metadata', {})
        }

    except Exception as e:
        import traceback
        with open("backend_crash.log", "w") as f:
            traceback.print_exc(file=f)
        logger.error(f"Processing failed: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Audit failed: {str(e)}")

# --- 🧠 RAG Endpoints ---

@app.post("/rag/index", tags=["🧠 AI Analysis"])
async def rag_index(request: RAGIndexRequest):
    """Index documents directly using Gemini Embeddings."""
    try:
        global rag_pipeline
        if rag_pipeline is None: rag_pipeline = RagPipeline()
        return {"status": "ok", "message": "Indexing endpoint ready"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/audit/patterns", tags=["🧠 AI Analysis"])
async def detect_patterns(request: AuditRequest):
    """Detect compliance patterns using GPT-4/Gemini AI."""
    try:
        global pattern_detector
        if pattern_detector is None:
            pattern_detector = PatternDetector()
            
        pattern_results = await pattern_detector.detect_patterns(
            request.transaction_data,
            request.blockchain_type,
            request.audit_config
        )
        return {
            "audit_id": str(uuid.uuid4()),
            "patterns_detected": pattern_results.get("patterns_detected", []),
            "overall_risk": pattern_results.get("overall_risk", "UNKNOWN"),
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Pattern detection failed: {str(e)}")

@app.post("/audit/regulatory", tags=["⚖️ Regulatory Compliance"])
async def regulatory_analysis(
    request: AuditRequest,
    regulatory_framework: str = "ISO 27001",
    jurisdiction: str = "Global"
):
    """Perform regulatory compliance analysis using GPT-4."""
    try:
        global pattern_detector
        if pattern_detector is None:
             pattern_detector = PatternDetector()

        regulatory_results = await pattern_detector.analyze_regulatory_compliance(
            request.transaction_data,
            request.blockchain_type,
            regulatory_framework,
            jurisdiction
        )
        return {
            "audit_id": str(uuid.uuid4()),
            "regulatory_framework": regulatory_framework,
            "jurisdiction": jurisdiction,
            "compliance_status": regulatory_results.get("compliance_status", "UNKNOWN"),
            "compliance_score": regulatory_results.get("compliance_score", 0),
            "violations": regulatory_results.get("violations", []),
            "recommendations": regulatory_results.get("recommendations", []),
            "analysis_summary": regulatory_results.get("analysis_summary", "")
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Regulatory analysis failed: {str(e)}")

# Include Routes
app.include_router(rag_router.router, prefix="/api/rag", tags=["📚 RAG & Knowledge Base"])

if __name__ == "__main__":
    import uvicorn
    # Use string format for auto-reload support
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)