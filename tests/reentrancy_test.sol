pragma solidity ^0.8.0;

contract ReentrancyTest {
    mapping(address => uint) public balances;

    function deposit() public payable {
        balances[msg.sender] += msg.value;
    }

    function withdraw() public {
        uint balance = balances[msg.sender];
        require(balance > 0, "Insufficient balance");

        // VULNERABILITY: External call before state update
        (bool sent, ) = msg.sender.call{value: balance}("");
        require(sent, "Transfer failed");

        balances[msg.sender] = 0;  // State change AFTER external call
    }

    function getBalance() public view returns (uint) {
        return balances[msg.sender];
    }
}
