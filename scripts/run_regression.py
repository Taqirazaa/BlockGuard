import requests
import subprocess
import sys
import os
import json

def check_backend():
    print("[*] Checking Backend Health...")
    try:
        r = requests.get("http://localhost:8000/health", timeout=5)
        if r.status_code == 200:
            print("   [PASS] Backend is healthy.")
            return True
        else:
            print(f"   [FAIL] Backend returned {r.status_code}")
            return False
    except Exception as e:
        print(f"   [FAIL] Connection failed: {e}")
        return False

def check_solc():
    print("\n[*] Checking solc version...")
    try:
        # Check if solc is in path
        result = subprocess.run(["solc", "--version"], capture_output=True, text=True)
        if "0.4.26" in result.stdout:
            print("   [PASS] solc version is 0.4.26")
            return True
        else:
            print(f"   [FAIL] Unexpected solc version output: {result.stdout.splitlines()[0] if result.stdout else 'None'}")
            return False
    except FileNotFoundError:
        print("   [FAIL] solc not found in PATH")
        return False

def check_slither():
    print("\n[*] Checking Slither analysis (quick test)...")
    contract = "data/smart_contracts/reentrancy.sol"
    if not os.path.exists(contract):
        print(f"   [SKIP] {contract} not found")
        return True
        
    try:
        # Simple run to check if slither works on 0.4.26 contract
        # Using shell=True for windows if needed, but array pref
        # Note: solc 0.4.26 must be active
        cmd = ["slither", contract, "--print", "human-summary"]
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        # Slither often writes to stderr even on success or warnings
        # We check for return code or known success keywords
        if result.returncode == 0:
            print("   [PASS] Slither ran successfully.")
            return True
        else:
            # Slither might return non-zero on findings, but we just want it to run without crashing
            # If it found issues, that's fine. If it crashed/timed out, that's bad.
            if "Compiled with" in result.stderr or "Compiled with" in result.stdout:
                 print("   [PASS] Slither compiled and ran (findings present).")
                 return True
            
            print(f"   [FAIL] Slither failed with code {result.returncode}")
            print(f"   Stderr: {result.stderr[:200]}...")
            return False
    except Exception as e:
        print(f"   [FAIL] Slither execution error: {e}")
        return False

def check_accuracy_script():
    print("\n[*] Checking Accuracy Script integrity...")
    if os.path.exists("scripts/run_accuracy.py"):
         print("   [PASS] scripts/run_accuracy.py exists.")
         return True
    else:
         print("   [FAIL] scripts/run_accuracy.py missing.")
         return False

def main():
    print("=== BLOCKGUARD REGRESSION SUITE ===\n")
    
    checks = [
        check_backend(),
        check_solc(),
        check_slither(),
        check_accuracy_script()
    ]
    
    if all(checks):
        print("\n=== ALL REGRESSION TESTS PASSED ===")
        sys.exit(0)
    else:
        print("\n=== REGRESSION TESTS FAILED ===")
        sys.exit(1)

if __name__ == "__main__":
    main()
