import requests
import json
import csv
import logging
from datetime import datetime

# --- Configuration ---
API_URL = "http://localhost:8000/api/rag/report"
headers = {"Content-Type": "application/json"}

# Configure logging to save the full API response and script activity
logging.basicConfig(
    filename='audit.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger()

# --- Infura-Sourced Transaction Data (Simulation) ---
# NOTE: This data block must be retrieved using your actual Infura API keys first.
LIVE_TRANSACTION_DATA = {
    "hash": "0x1a2b3c4d5e6f7a8b9c0d1e2f3a4b5c6d7e8f9a0b1c2d3e4f5a6b7c8d9e0f1a2b",
    "from": "0xdeadbeef00000000000000000000000000000001",
    "to": "0xcafebabe00000000000000000000000000000002",
    "value": 1000000000000000000,
    "gas_used": 65000,
    "gas_price": 30000000000,
    "timestamp": int(datetime.now().timestamp()),
    "input_data": "0x095ea7b3...",
    "block_number": 19000000
}

# --- Step 2: Define the Enhanced "Anti-Gravity Prompt" Query ---
RAG_QUERY = (
    "Comprehensive security and compliance evaluation for potential reentrancy, front-running, "
    "unauthorized token transfer, and non-compliance with the latest EIP standards, focusing "
    "specifically on the execution context of this live transaction. Furthermore, provide a "
    "detailed meta-analysis on the audit's confidence level, including a specific evaluation "
    "of the probability of both **false positives (Type I error)** and **false negatives (Type II error)** "
    "for the highest-risk findings."
)

# --- Step 3: Construct the Request Body ---
PAYLOAD = {
    "query": RAG_QUERY,
    "contract_data": [LIVE_TRANSACTION_DATA],
    "blockchain_type": "ethereum",
    "audit_config": {}
}

def run_blockguard_audit():
    """Runs the BlockGuard API call, logs the output, and saves a CSV summary."""
    try:
        response = requests.post(API_URL, headers=headers, json=PAYLOAD, timeout=60)
        response.raise_for_status()
        audit_result = response.json()
        
        # --- Store in Logs File ---
        logger.info("BlockGuard API Call Successful with Confidence Analysis Request.")
        logger.info(f"Full Audit Response:\n{json.dumps(audit_result, indent=4)}")

        # --- Extract Data for CSV ---
        rag_report = audit_result.get("rag_report", {})
        
        # We assume the RAG system places the requested confidence data in the metadata or a dedicated section.
        metadata = rag_report.get("report_metadata", {})
        
        # Example extraction path, based on the prompt's instruction:
        false_positive_risk = metadata.get("false_positive_risk", "N/A - See full log for details.")
        false_negative_risk = metadata.get("false_negative_risk", "N/A - See full log for details.")
        
        # --- Make a CSV File ---
        csv_filename = 'audit_summary_confidence.csv'
        fieldnames = ['Timestamp', 'Transaction_Hash', 'False_Positive_Risk', 'False_Negative_Risk', 'Risk_Score']
        
        with open(csv_filename, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerow({
                'Timestamp': datetime.now().isoformat(),
                'Transaction_Hash': LIVE_TRANSACTION_DATA['hash'],
                'False_Positive_Risk': false_positive_risk,
                'False_Negative_Risk': false_negative_risk,
                'Risk_Score': metadata.get("risk_score", "N/A")
            })
        
        print(f"\n✅ Audit complete. Key summary with confidence metrics saved to: {csv_filename}")
        print(f"✅ Full report details saved to: audit.log")
        print("\n--- Key Report Summary with Confidence ---")
        print(f"False Positive Risk: {false_positive_risk}")
        print(f"False Negative Risk: {false_negative_risk}")
        print(f"Report Snippet:\n{rag_report.get('report', 'Report field not found.')[:400]}...")

    except requests.exceptions.RequestException as err:
        logger.error(f"Error connecting to BlockGuard API: {err}")
        print(f"❌ Could not connect to the BlockGuard API at {API_URL}. Ensure the service is running.")

if __name__ == "__main__":
    run_blockguard_audit()