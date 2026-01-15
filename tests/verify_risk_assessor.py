import asyncio
import logging
import sys
import os

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

sys.path.append(os.getcwd())

from agents.risk_assessor import RiskAssessor

async def test_risk_assessor():
    print("\n--- Testing Risk Assessor ---\n")
    
    assessor = RiskAssessor()
    
    # Mock Inputs
    compliance_results = {
        "violations": [{"severity": "high", "description": "Test Violation"}],
        "checked_transactions": 10,
        "raw_data": {"checked_transactions": 10}
    }
    
    anomaly_results = {
        "anomalies": [],
        "total_transactions": 10
    }
    
    pattern_results = {
        "patterns_detected": ["Reentrancy"],
        "overall_risk": "HIGH",
        "confidence_score": 90
    }
    
    audit_config = {
        "contract_code": "pragma solidity ^0.8.0;"
    }
    
    print(">> Calling assess_risk (async)...")
    try:
        result = await assessor.assess_risk(
            compliance_results,
            anomaly_results,
            audit_config,
            pattern_results
        )
        print("✅ assess_risk completed successfully.")
        print(f"Risk Score: {result['risk_score']}")
        print(f"Overall Risk: {result['overall_risk']}")
        print(f"Issues: {len(result['issues'])}")
        
        # Verify merged issues
        if len(result['issues']) >= 2: # 1 compliance + 1 pattern
             print("✅ Issues merged correctly.")
        else:
             print(f"❌ Issue merging check failed. Got {len(result['issues'])} issues.")

    except Exception as e:
        print(f"❌ Runtime Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_risk_assessor())
