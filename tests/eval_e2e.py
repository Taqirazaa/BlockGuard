from fastapi.testclient import TestClient
import time
import json
import asyncio
from main import app
from tests.eval_utils import log_event, log_to_unified_csv, get_timestamp

client = TestClient(app)

def run_e2e_eval():
    log_event("TEST_START", {"test": "End-to-End Pipeline Evaluation"})
    
    num_iterations = 20 # Increased to 20
    
    log_event("INFO", {"msg": f"Running {num_iterations} E2E iterations..."})
    
    for i in range(num_iterations):
        # Test /audit/process
        start_time = time.time()
        status = "Success"
        try:
            response = client.post("/audit/process", data={"tx_json": json.dumps({"from": "0x123", "to": "0x456", "value": 100})})
            latency = (time.time() - start_time) * 1000
            if response.status_code != 200:
                status = "Failure"
        except Exception as e:
            latency = (time.time() - start_time) * 1000
            status = "Error"
            log_event("ERROR", {"msg": f"E2E /audit/process failed: {e}"})

        log_to_unified_csv(
            test_module="E2E_Pipeline",
            operation="Audit_Process",
            status=status,
            duration_ms=latency
        )
        
        # Test /audit/patterns
        req_data = {
            "transaction_data": [{"from": "0x123", "to": "0x456", "value": 100}],
            "blockchain_type": "ethereum",
            "audit_config": {}
        }
        
        start_time = time.time()
        status_patterns = "Success"
        try:
            response_patterns = client.post("/audit/patterns", json=req_data)
            latency_patterns = (time.time() - start_time) * 1000
            if response_patterns.status_code != 200:
                status_patterns = "Failure"
        except Exception as e:
            latency_patterns = (time.time() - start_time) * 1000
            status_patterns = "Error"
            log_event("ERROR", {"msg": f"E2E /audit/patterns failed: {e}"})
        
        log_to_unified_csv(
            test_module="E2E_Pipeline",
            operation="Pattern_Detect",
            status=status_patterns,
            duration_ms=latency_patterns
        )

if __name__ == "__main__":
    run_e2e_eval()

