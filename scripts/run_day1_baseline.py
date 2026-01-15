import asyncio
import sys
import os
import time
import csv

# Add parent directory to path to import BlockGuard modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import process_audit
from blockchain.contract_connector import EthereumConnector

# CONFIGURATION
# USDT (Tether) - Verified, Safe, High Volume
TARGET_CONTRACT = "0xdAC17F958D2ee523a2206206994597C13D831ec7"
OUTPUT_FILE = "audit_metrics_day1.csv"
TARGET_COUNT = 300
RATE_LIMIT_SLEEP = 15  # Increased to 15s to be absolutely safe with Gemini limits

# Minimal USDT Source Stub for Strict Mode Compliance
USDT_SOURCE_STUB = """
pragma solidity ^0.8.0;

contract TetherToken {
    string public name = "Tether USD";
    string public symbol = "USDT";
    uint public decimals = 6;
    mapping (address => uint) public balances;
    
    function transfer(address _to, uint _value) public {}
    function transferFrom(address _from, address _to, uint _value) public {}
    function approve(address _spender, uint _value) public {}
    function issue(uint amount) public {}
    function redeem(uint amount) public {}
}
"""

async def run_day1():
    print(f"[DAY 1] Starting Baseline Audit on USDT ({TARGET_CONTRACT})")
    print(f"   Goal: {TARGET_COUNT} Safe Transactions for False Positive Analysis")

    # 1. Fetch Transaction History
    try:
        connector = EthereumConnector()
        print(f"   Fetching recent transactions from Infura...")
        # Fetch slightly more than needed to ensure we have enough successful ones
        transactions = await connector.get_transactions_for_address(
            TARGET_CONTRACT, 
            limit=TARGET_COUNT + 20 
        )
        print(f"   ✅ Fetched {len(transactions)} transactions.")
    except Exception as e:
        import traceback
        traceback.print_exc()
        print(f"   ❌ Critical Error fetching transactions: {e}")
        return

    # 2. Open CSV for Real-Time Logging
    file_exists = os.path.isfile(OUTPUT_FILE)
    with open(OUTPUT_FILE, "a", newline="") as csvfile:  # Use 'a' to append if script crashes
        fieldnames = ["tx_hash", "risk_score", "latency_seconds", "tokens_used", "status", "timestamp"]
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        
        if not file_exists:
            writer.writeheader()

        # 3. Execution Loop
        count = 0
        for tx in transactions:
            if count >= TARGET_COUNT: break
            
            tx_hash = tx['hash']
            print(f"\n   [{count+1}/{TARGET_COUNT}] Auditing {tx_hash} (Type: {type(tx_hash)})")
            
            start_time = time.time()
            try:
                # --- CORE AUDIT CALL ---
                result = await process_audit(
                    tx_hash=tx_hash,
                    contract_source_code=USDT_SOURCE_STUB
                )
                # -----------------------
                # -----------------------

                # Metrics Extraction
                latency = round(time.time() - start_time, 2)
                risk = result.get("risk_score", 0)
                tokens = result.get("token_usage", {}).get("total_tokens", 0)
                
                writer.writerow({
                    "tx_hash": tx_hash,
                    "risk_score": risk,
                    "latency_seconds": latency,
                    "tokens_used": tokens,
                    "status": "SUCCESS",
                    "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
                })
                print(f" DONE (Risk: {risk}, Time: {latency}s, Tokens: {tokens})")
                count += 1
                
            except Exception as e:
                print(f" FAILED ({str(e)})")
                writer.writerow({
                    "tx_hash": tx_hash, 
                    "risk_score": 0, 
                    "latency_seconds": 0, 
                    "tokens_used": 0, 
                    "status": f"FAILED: {str(e)}",
                    "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
                })

            # 🛑 ANTI-GRAVITY RATE LIMIT 🛑
            time.sleep(RATE_LIMIT_SLEEP)

if __name__ == "__main__":
    try:
        asyncio.run(run_day1())
    except KeyboardInterrupt:
        print("\n[STOP] Execution stopped by user.")
    except Exception as e:
        import traceback
        traceback.print_exc()
        print(f"\n[CRITICAL] Script crashed: {e}")
        # Append crash to CSV if possible
        with open(OUTPUT_FILE, "a", newline="") as f:
            f.write(f"CRASH,,,,FAILED: {str(e)},{time.strftime('%Y-%m-%d %H:%M:%S')}\n")
