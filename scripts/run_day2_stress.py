import asyncio
import sys
import os
import time
import csv
import glob

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import process_audit
from blockchain.contract_connector import EthereumConnector

# CONFIGURATION
OUTPUT_FILE = "audit_metrics_day2.csv"
TARGET_COUNT = 300
RATE_LIMIT_SLEEP = 15
LOCAL_CONTRACTS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "smart_contracts")

# Known Vulnerable Addresses (Source: SmartBugs / Etherscan Label Cloud)
VULNERABLE_ADDRESSES = [
    "0xbb9bc244d798123fde783fcc1c72d3bb8c189413", # The DAO (Reentrancy)
    "0xb5a5F22694352C1E8AE538EC05BF540076E0B9f0", # Reentrancy Victim
    "0x957cD4Ff9b3894FC78b5134A8DC72b032fFbC464", # HoneyPot
    "0x8d12A197cB00D4747a1fe03395095ce2A5CC6819", # EtherDelta Hack
    "0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2"  # WETH (Complex Logic)
]

async def run_day2():
    print(f"🔥 [DAY 2] Starting Stress Test (Malicious Targets)")
    print(f"   Goal: {TARGET_COUNT} Audits (Mixed Static & Dynamic)")

    file_exists = os.path.isfile(OUTPUT_FILE)
    with open(OUTPUT_FILE, "a", newline="") as csvfile:
        fieldnames = ["target_id", "audit_type", "risk_score", "latency_seconds", "tokens_used", "status"]
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        if not file_exists:
            writer.writeheader()
        
        run_count = 0

        # --- PHASE A: Local File Audits (Static Analysis) ---
        print("\n--- Phase A: Auditing Local Vulnerable Files ---")
        # Automatically find all .sol files in data/smart_contracts
        local_files = glob.glob(os.path.join(LOCAL_CONTRACTS_DIR, "*.sol"))
        
        if not local_files:
            print(f"⚠️ No .sol files found in {LOCAL_CONTRACTS_DIR}. Skipping Phase A.")
        
        for file_path in local_files:
            filename = os.path.basename(file_path)
            print(f"   Auditing File: {filename}...", end="", flush=True)
            
            start_time = time.time()
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    source = f.read()
                
                # Audit Source Code
                result = await process_audit(contract_source_code=source)
                
                latency = round(time.time() - start_time, 2)
                risk = result.get("risk_score", 0)
                tokens = result.get("token_usage", {}).get("total_tokens", 0)

                writer.writerow({
                    "target_id": filename,
                    "audit_type": "STATIC_FILE",
                    "risk_score": risk,
                    "latency_seconds": latency,
                    "tokens_used": tokens,
                    "status": "SUCCESS"
                })
                print(f" DONE (Risk: {risk}, Time: {latency}s)")
                run_count += 1
            except Exception as e:
                print(f" FAILED: {e}")
                writer.writerow({"target_id": filename, "audit_type": "STATIC_FILE", "status": f"FAILED: {e}"})
            
            time.sleep(RATE_LIMIT_SLEEP)

        # --- PHASE B: Live Vulnerable Transactions (Dynamic Analysis) ---
        print("\n--- Phase B: Auditing Historical Hacks (To reach 300 limit) ---")
        
        connector = EthereumConnector()
        # Fetch history for each vulnerable contract
        tx_pool = []
        for address in VULNERABLE_ADDRESSES:
            try:
                print(f"   Fetching history for {address}...")
                txs = await connector.get_transactions_for_address(address, limit=60) # Split load
                tx_pool.extend(txs)
            except Exception as e:
                print(f"   ⚠️ Could not fetch for {address}: {e}")

        # Loop through pooled transactions
        for tx in tx_pool:
            if run_count >= TARGET_COUNT: break
            
            tx_hash = tx['hash']
            print(f"   [{run_count+1}/{TARGET_COUNT}] Auditing {tx_hash}...", end="", flush=True)
            
            start_time = time.time()
            try:
                result = await process_audit(tx_hash=tx_hash)
                
                latency = round(time.time() - start_time, 2)
                risk = result.get("risk_score", 0)
                tokens = result.get("token_usage", {}).get("total_tokens", 0)

                writer.writerow({
                    "target_id": tx_hash,
                    "audit_type": "LIVE_TX",
                    "risk_score": risk,
                    "latency_seconds": latency,
                    "tokens_used": tokens,
                    "status": "SUCCESS"
                })
                print(f" DONE (Risk: {risk}, Time: {latency}s)")
                run_count += 1
            except Exception as e:
                print(f" FAILED: {e}")
                writer.writerow({"target_id": tx_hash, "audit_type": "LIVE_TX", "status": f"FAILED: {e}"})

            time.sleep(RATE_LIMIT_SLEEP)

if __name__ == "__main__":
    asyncio.run(run_day2())
