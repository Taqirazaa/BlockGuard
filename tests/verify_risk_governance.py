import asyncio
import sys
import os

# Ensure import path
sys.path.append(os.getcwd())

from agents.risk_assessor import RiskAssessor

async def test_critical_override():
    assessor = RiskAssessor()
    
    # SCENARIO 1: High Pattern Risk (should trigger override)
    print("--- Testing Critical Override ---")
    compliance_results = {"violations": [], "checked_transactions": 10} # Low risk
    anomaly_results = {"anomalies": [], "total_transactions": 10} # Low risk
    audit_config = {}
    
    # Mock pattern results with HIGH risk (mapped to > 0.8 internally, let's see)
    # RiskAssessor mapping: 'CRITICAL': 1.0, 'HIGH': 0.8
    # If we pass overall_risk="CRITICAL" and high confidence, it should hit >= 0.90
    pattern_results = {
        "overall_risk": "CRITICAL",  # Base 1.0
        "patterns_detected": ["Reentrancy"], # + factor
        "confidence_score": 95 # High confidence
    }
    
    result = await assessor.assess_risk(
        compliance_results, anomaly_results, audit_config, pattern_results
    )
    
    print(f"Pattern Risk Input: CRITICAL/95%")
    print(f"Overall Risk Output: {result['overall_risk']}")
    print(f"Risk Score Output: {result['risk_score']}")
    print(f"Explanation: {result['raw_data']['breakdown']}")
    
    if result['overall_risk'] == "CRITICAL" and result['risk_score'] >= 99.0:
        print("PASS: Critical Override worked.")
    else:
        print("FAIL: Critical Override did NOT trigger.")

async def test_thresholds():
    assessor = RiskAssessor()
    print("\n--- Testing Thresholds (Medium) ---")
    # Scenario: Medium risk score (e.g. 0.3-0.4)
    # We force some violations to get score up
    compliance_results = {
        "violations": [{"severity": "medium"}], 
        "checked_transactions": 1
    } 
    # Weighted violation for 1 med in 1 tx = 0.6 / 1 = 0.6 compliance risk
    # Weight is 0.4 -> 0.24 contribution. 
    # Should land in MEDIUM (>= 0.20) or HIGH (>= 0.50) depending on others.
    
    result = await assessor.assess_risk(
        compliance_results, {"anomalies": []}, {}, None
    )
    
    score = result['raw_data']['risk_score_normalized']
    grade = result['overall_risk']
    print(f"Calculated Score: {score}")
    print(f"Grade: {grade}")
    
    if 0.20 <= score < 0.50:
        if grade == "MEDIUM":
            print("PASS: Threshold MEDIUM correct.")
        else:
            print(f"FAIL: Expected MEDIUM, got {grade}")
    elif score >= 0.50:
        if grade == "HIGH":
             print("PASS: Threshold HIGH correct (score was high).")

if __name__ == "__main__":
    asyncio.run(test_critical_override())
    asyncio.run(test_thresholds())
