import json
import os
import random

# Templates for different contract types
TEMPLATES = {
    "reentrancy": """
    pragma solidity ^0.8.0;
    contract ReentrancyVuln {{
        mapping(address => uint) public balances;
        function withdraw(uint _amount) public {{
            require(balances[msg.sender] >= _amount);
            (bool sent, ) = msg.sender.call{{value: _amount}}("");
            require(sent, "Failed to send Ether");
            balances[msg.sender] -= _amount;
        }}
    }}
    """,
    "access_control": """
    pragma solidity ^0.8.0;
    contract AccessControlVuln {{
        address public owner;
        function setOwner(address _newOwner) public {{
            // Missing require(msg.sender == owner);
            owner = _newOwner;
        }}
    }}
    """,
    "clean": """
    pragma solidity ^0.8.0;
    contract SafeContract {{
        mapping(address => uint) public balances;
        function deposit() public payable {{
            balances[msg.sender] += msg.value;
        }}
    }}
    """
}

def generate_dataset():
    dataset = []
    
    # Generate 50 samples
    # 20 Reentrancy
    # 20 Access Control
    # 10 Clean
    
    for i in range(50):
        if i < 20:
            vuln_type = "reentrancy"
            risk = "CRITICAL"
        elif i < 40:
            vuln_type = "access_control"
            risk = "HIGH"
        else:
            vuln_type = "clean"
            risk = "LOW"
            
        sample = {
            "id": f"sample_{i+1:03d}",
            "contract_source": TEMPLATES[vuln_type].strip(),
            "ground_truth": {
                "vulnerabilities": [vuln_type] if vuln_type != "clean" else [],
                "risk_level": risk
            },
            "transaction_data": [{
                "hash": f"0x{random.randbytes(32).hex()}",
                "from": f"0x{random.randbytes(20).hex()}",
                "to": f"0x{random.randbytes(20).hex()}",
                "value": random.randint(0, 1000),
                "input": "0x",
                "contract_source": TEMPLATES[vuln_type].strip() # Redundant but safe
            }]
        }
        dataset.append(sample)
        
    os.makedirs("data", exist_ok=True)
    with open("data/vulnerability_dataset.json", "w") as f:
        json.dump(dataset, f, indent=2)
        
    print(f"Generated {len(dataset)} samples in data/vulnerability_dataset.json")

if __name__ == "__main__":
    generate_dataset()
