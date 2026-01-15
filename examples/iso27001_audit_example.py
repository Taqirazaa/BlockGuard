"""
ISO 27001 Compliance Audit Example
Demonstrates how to use BlockGuard for ISO 27001 compliance auditing
"""

import asyncio
import json
import sys
import os

# Add the parent directory to the path to import agents
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.pattern_detector import PatternDetector

async def iso27001_audit_example():
    """Example of ISO 27001 compliance audit for blockchain transactions"""
    
    # Sample blockchain transaction data
    transaction_data = [
        {
            "hash": "0x1234567890abcdef",
            "from": "0x1111111111111111111111111111111111111111",
            "to": "0x2222222222222222222222222222222222222222",
            "value": 1000,
            "gas_used": 21000,
            "gas_price": 20,
            "timestamp": 1640995200,
            "block_number": 12345678,
            "contract_address": "0x3333333333333333333333333333333333333333"
        },
        {
            "hash": "0xabcdef1234567890",
            "from": "0x4444444444444444444444444444444444444444",
            "to": "0x5555555555555555555555555555555555555555",
            "value": 5000,
            "gas_used": 100000,
            "gas_price": 50,
            "timestamp": 1640995260,
            "block_number": 12345679,
            "contract_address": None
        }
    ]
    
    # Initialize pattern detector (will work without API key for demo)
    pattern_detector = PatternDetector()
    
    print("BlockGuard ISO 27001 Compliance Audit Example")
    print("=" * 50)
    
    # 1. General pattern detection
    print("\n1. General Security Pattern Detection:")
    print("-" * 40)
    
    pattern_results = await pattern_detector.detect_patterns(
        transaction_data, 
        "ethereum", 
        {"audit_type": "iso27001", "organization": "BlockchainCorp"}
    )
    
    print(f"Overall Risk: {pattern_results.get('overall_risk', 'UNKNOWN')}")
    print(f"Compliance Status: {pattern_results.get('compliance_status', 'UNKNOWN')}")
    print(f"Patterns Detected: {len(pattern_results.get('patterns_detected', []))}")
    print(f"Analysis Summary: {pattern_results.get('analysis_summary', 'N/A')}")
    
    # 2. ISO 27001 specific compliance analysis
    print("\n2. ISO 27001 Compliance Analysis:")
    print("-" * 40)
    
    iso_results = await pattern_detector.analyze_regulatory_compliance(
        transaction_data, 
        "ethereum", 
        "ISO 27001", 
        "Global"
    )
    
    print(f"Regulatory Framework: {iso_results.get('regulatory_framework', 'N/A')}")
    print(f"Compliance Status: {iso_results.get('compliance_status', 'UNKNOWN')}")
    print(f"Compliance Score: {iso_results.get('compliance_score', 0)}/100")
    print(f"Requirements Met: {len(iso_results.get('requirements_met', []))}")
    print(f"Requirements Failed: {len(iso_results.get('requirements_failed', []))}")
    print(f"Violations: {len(iso_results.get('violations', []))}")
    
    # 3. Display recommendations
    print("\n3. Security Recommendations:")
    print("-" * 40)
    
    recommendations = pattern_results.get('recommendations', [])
    if recommendations:
        for i, rec in enumerate(recommendations, 1):
            print(f"{i}. {rec}")
    else:
        print("No specific recommendations at this time.")
    
    # 4. ISO 27001 Annex A Controls Check
    print("\n4. ISO 27001 Annex A Controls Assessment:")
    print("-" * 40)
    
    requirements_met = iso_results.get('requirements_met', [])
    requirements_failed = iso_results.get('requirements_failed', [])
    
    if requirements_met:
        print("Controls Implemented:")
        for req in requirements_met:
            print(f"   - {req}")
    
    if requirements_failed:
        print("\nControls Needing Attention:")
        for req in requirements_failed:
            print(f"   - {req}")
    
    print("\n" + "=" * 50)
    print("ISO 27001 compliance audit completed!")
    print("For full functionality, configure your OpenAI API key.")

if __name__ == "__main__":
    asyncio.run(iso27001_audit_example())
