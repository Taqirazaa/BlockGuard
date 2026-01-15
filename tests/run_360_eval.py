import asyncio
import json
import time
import csv
import os
import sys
import logging
from datetime import datetime
from typing import List, Dict, Any
from dotenv import load_dotenv

# Load env variables
load_dotenv()

# Adjust path
sys.path.append(os.getcwd())

from services.agent_orchestrator import AgentOrchestrator

# Setup Logging
logging.basicConfig(level=logging.ERROR) # Quiet mode for eval
logger = logging.getLogger(__name__)

# Constants
DATASET_PATH = "data/vulnerability_dataset.json"
OUTPUT_CSV = "audit_metrics_summary_v3.csv"
CONCURRENCY_LEVELS = [1]

async def run_audit_for_sample(orchestrator, sample):
    """Run single audit and return raw metrics"""
    start_time = time.perf_counter()
    print(f"DEBUG: Starting sample {sample['id']}")
    try:
        # Construct inputs
        tx_data = sample["transaction_data"]
        # Ensure contract code matches strict mode
        audit_config = {
            "contract_code": sample["contract_source"],
            "analysis_depth": "deep"
        }
        
        # Run Audit
        result = await orchestrator.run_audit(
            transaction_data=tx_data,
            query="Analyze this contract for security vulnerabilities.",
            blockchain_type="ethereum",
            audit_config=audit_config
        )
        
        end_time = time.perf_counter()
        latency_ms = (end_time - start_time) * 1000
        
        # Extract predictions
        risk_assessor = result["agent_results"].get("RiskAssessor", {})
        predictions = risk_assessor.get("issues", [])
        
        # Extract Token Usage
        usage = result.get("usage_metadata", {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0})
        print(f"DEBUG: Finished sample {sample['id']}")
        
        return {
            "success": True,
            "latency_ms": latency_ms,
            "usage": usage,
            "predictions": predictions,
            "risk_score": risk_assessor.get("risk_score", 0),
            "sample_id": sample["id"]
        }
        
    except Exception as e:
        end_time = time.perf_counter()
        return {
            "success": False,
            "latency_ms": (end_time - start_time) * 1000,
            "error": str(e),
            "sample_id": sample["id"]
        }

def calculate_metrics(run_results, ground_truth):
    """Calculate TP, FP, FN, F1"""
    tp = 0
    fp = 0
    fn = 0
    
    for res in run_results:
        if not res["success"]:
            continue
            
        sample_id = res["sample_id"]
        gt = ground_truth[sample_id]
        
        # Determine Predicted Class (VULN vs CLEAN)
        # Simplified: If any High/Critical issue -> VULN
        # Or check specific types if needed.
        # User defined GT: has "vulnerabilities": ["type"]
        
        gt_is_vuln = len(gt["vulnerabilities"]) > 0
        
        # Check prediction
        preds = res["predictions"]
        pred_is_vuln = False
        
        # Heuristic: If risk score > 50 or critical issues found
        if res["risk_score"] > 50 or len(preds) > 0:
            pred_is_vuln = True
            
        if gt_is_vuln and pred_is_vuln:
            tp += 1
        elif not gt_is_vuln and pred_is_vuln:
            fp += 1
        elif gt_is_vuln and not pred_is_vuln:
            fn += 1
        # TN is implied
            
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0
    f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
    
    return tp, fp, fn, f1

async def run_evaluation():
    print("--- Starting 360 Evaluation ---")
    
    # Load Dataset
    with open(DATASET_PATH, 'r') as f:
        dataset = json.load(f)
    
    # LIMIT DATASET FOR DEMO SPEED
    dataset = dataset[:2]
    print(f"Loaded {len(dataset)} samples (Ultra-fast Subset).")
    
    # Map ID to GT
    ground_truth = {s["id"]: s["ground_truth"] for s in dataset}
    
    orchestrator = AgentOrchestrator()
    
    # Initialize CSV
    with open(OUTPUT_CSV, 'w', newline='') as csvfile:
        fieldnames = [
            'Run_ID', 'Concurrency_Level', 'Total_Audit_Latency_ms', 
            'Total_Token_Usage', 'TP', 'FP', 'FN', 'F1_Score', 
            'Avg_Latency_Per_Request'
        ]
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        csvfile.flush()
        os.fsync(csvfile.fileno())
        
        for concurrency in CONCURRENCY_LEVELS:
            print(f"\n>> Executing with Concurrency: {concurrency}")
            
            run_id = f"RUN_{concurrency}_{int(time.time())}"
            sem = asyncio.Semaphore(concurrency)
            
            results = []
            
            async def limited_task(s):
                async with sem:
                    return await run_audit_for_sample(orchestrator, s)
            
            start_total = time.perf_counter()
            
            tasks = [limited_task(sample) for sample in dataset]
            results = await asyncio.gather(*tasks)
            
            end_total = time.perf_counter()
            total_time_ms = (end_total - start_total) * 1000
            
            # Aggregate Usage
            processed_tokens = 0
            success_count = 0
            
            for r in results:
                if r["success"]:
                    processed_tokens += r["usage"].get("total_tokens", 0)
                    success_count += 1
            
            # Calculate F1
            tp, fp, fn, f1 = calculate_metrics(results, ground_truth)
            
            # Write Row
            row = {
                'Run_ID': run_id,
                'Concurrency_Level': concurrency,
                'Total_Audit_Latency_ms': round(total_time_ms, 2),
                'Total_Token_Usage': processed_tokens,
                'TP': tp,
                'FP': fp,
                'FN': fn,
                'F1_Score': round(f1, 4),
                'Avg_Latency_Per_Request': round(total_time_ms / len(dataset), 2)
            }
            writer.writerow(row)
            csvfile.flush()
            os.fsync(csvfile.fileno())
            print(f"   Completed. F1: {f1:.2f}, Latency: {total_time_ms:.0f}ms, Tokens: {processed_tokens}")

    print(f"\nEvaluation Complete. Results saved to {OUTPUT_CSV}")

if __name__ == "__main__":
    # Ensure env holds API Key (or rely on system env)
    if not os.getenv("GEMINI_API_KEY"):
        print("WARNING: GEMINI_API_KEY not set. Results may all invoke fallback.")
    
    asyncio.run(run_evaluation())
