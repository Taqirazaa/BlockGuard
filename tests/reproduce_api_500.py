import requests
import json

def test_audit_api():
    url = "http://localhost:8000/audit/process"
    
    payload = {
        "contract_source_code": "pragma solidity ^0.8.0; contract Test { function pay() public payable {} }",
        "blockchain_type": "ethereum"
    }
    
    print(f"Sending request to {url}...")
    try:
        # Note: requests.post(..., data=payload) sends form-encoded data, which matches FormData
        response = requests.post(url, data=payload)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.text}")
    except Exception as e:
        print(f"Request failed: {e}")

if __name__ == "__main__":
    test_audit_api()
