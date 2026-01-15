import asyncio
import time
import logging
from unittest.mock import MagicMock, AsyncMock
import sys
import os
from dotenv import load_dotenv

# Load env
load_dotenv()

# Adjust path
sys.path.append(os.getcwd())

from services.agent_orchestrator import AgentOrchestrator

# Setup Logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')
logger = logging.getLogger(__name__)

async def mock_agent_method(*args, **kwargs):
    """Mock agent method that takes 1s to complete"""
    # logger.info("  -> Agent task STARTED") # Reduce noise
    await asyncio.sleep(1.0)
    # logger.info("  <- Agent task FINISHED")
    return {"status": "success"}

async def verify_semaphore():
    print("--- Verifying AgentOrchestrator Semaphore ---")
    
    # Initialize Orchestrator (default concurrency=4)
    # Ensure clean state
    orchestrator = AgentOrchestrator()
    
    # Mock the agents
    orchestrator.compliance_checker.check_compliance = mock_agent_method
    orchestrator.anomaly_detector.detect_anomalies = mock_agent_method
    orchestrator.pattern_detector.detect_patterns = mock_agent_method
    orchestrator.risk_assessor.assess_risk = AsyncMock(return_value={"risk_score": 0})
    orchestrator._run_rag_with_timeout = AsyncMock(return_value={})
    orchestrator.report_generator.generate_report = AsyncMock(return_value={})
    
    # Run 10 audits concurrently.
    # In Static Mode (triggered by 'pragma'), only PatternDetector runs (1 task/audit).
    # Total effective tasks = 10.
    # Limit = 4.
    # Expected batches: 4, 4, 2 -> 3 seconds.
    
    print("Launching 10 concurrent audits...")
    start_time = time.perf_counter()
    
    tasks = []
    for i in range(10):
        tasks.append(orchestrator.run_audit(
            transaction_data=[{"hash": "0x123", "contract_source": "pragma solidity ^0.8.0;"}], 
            query="test",
            audit_config={"contract_code": "pragma solidity ^0.8.0;"}
        ))
        
    results = await asyncio.gather(*tasks, return_exceptions=True)
    
    end_time = time.perf_counter()
    duration = end_time - start_time
    
    print(f"\nTotal Duration: {duration:.4f}s")
    
    if duration > 2.2:
        print(f"✅ Throttling CONFIRMED (Duration {duration:.4f}s > 2.2s)")
    else:
        print(f"❌ Throttling FAILED (Duration {duration:.4f}s < 2.2s)")
        print(f"   Effective concurrency seems to be: {10 / duration}")

if __name__ == "__main__":
    asyncio.run(verify_semaphore())
