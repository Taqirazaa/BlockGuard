"""
Ethereum Connector for BlockGuard
Provides async methods to interact with Ethereum blockchain via Infura/RPC
"""

import os
import logging
import asyncio
from typing import Dict, Any, List, Optional
from hexbytes import HexBytes
from blockchain.rpc_client import RpcClient, WEB3_AVAILABLE
from utils.exceptions import BlockchainException

if WEB3_AVAILABLE:
    from web3 import Web3

logger = logging.getLogger(__name__)

class EthereumConnector:
    """
    Async Ethereum blockchain connector
    """
    
    def __init__(self, rpc_url: Optional[str] = None):
        if not WEB3_AVAILABLE:
            raise BlockchainException("Web3 library not available")
        
        self.rpc_client = RpcClient(rpc_url=rpc_url, network="ethereum")
        self.w3 = self.rpc_client.w3
    
    #  FIX: Helper method to make block_number callable for the retry logic
    def _get_block_number(self):
        return self.w3.eth.block_number

    async def get_transaction(self, tx_hash: str) -> Dict[str, Any]:
        """Get transaction details by hash"""
        try:
            if not tx_hash.startswith('0x'):
                tx_hash = '0x' + tx_hash
            
            print(f"DEBUG: get_transaction called with {tx_hash} (type: {type(tx_hash)})")
            
            # Ensure HexBytes for Web3 compatibility
            tx_hash_bytes = HexBytes(tx_hash)
            
            # Fetch tx and receipt concurrently
            tx_task = self.rpc_client.call_with_retry(
                self.w3.eth.get_transaction,
                tx_hash_bytes,
                cache_key=f"tx:{tx_hash}"
            )
            receipt_task = self.rpc_client.call_with_retry(
                self.w3.eth.get_transaction_receipt,
                tx_hash_bytes,
                cache_key=f"receipt:{tx_hash}"
            )
            
            tx, receipt = await asyncio.gather(tx_task, receipt_task)
            
            # Helper to convert HexBytes to str
            def to_hex(val):
                if hasattr(val, 'hex'): return val.hex()
                if isinstance(val, (bytes, bytearray)): return val.hex()
                return val

            # Convert logs
            cleaned_logs = []
            if receipt and 'logs' in receipt:
                for log in receipt['logs']:
                    cleaned_log = dict(log)
                    # scrub HexBytes from log
                    for k, v in cleaned_log.items():
                        if isinstance(v, list): # topics
                            cleaned_log[k] = [to_hex(t) for t in v]
                        else:
                            cleaned_log[k] = to_hex(v)
                    cleaned_logs.append(cleaned_log)

            return {
                'hash': to_hex(tx.get('hash', tx_hash)),
                'from': tx.get('from'),
                'to': tx.get('to'),
                'value': int(tx.get('value', 0)),
                'gas': int(tx.get('gas', 0)),
                'gas_price': int(tx.get('gasPrice', 0)),
                'nonce': int(tx.get('nonce', 0)),
                'block_number': int(tx.get('blockNumber', 0)),
                'input': to_hex(tx.get('input', '0x')),
                'receipt': {
                    'status': int(receipt.get('status', 0)),
                    'gas_used': int(receipt.get('gasUsed', 0)),
                    'contract_address': receipt.get('contractAddress'),
                    'logs': cleaned_logs
                } if receipt else None
            }
            
        except Exception as e:
            logger.error(f"Failed to get transaction {tx_hash}: {e}")
            raise BlockchainException(f"Failed to fetch transaction: {e}")

    async def get_transactions_for_address(
        self, 
        address: str, 
        start_block: int = 0,
        end_block: Optional[int] = None,
        limit: int = 50
    ) -> List[Dict[str, Any]]:
        """
        Get transactions for address with optimized scanning limits
        """
        try:
            address = self.w3.to_checksum_address(address)
            
            if end_block is None:
                
                end_block = await self.rpc_client.call_with_retry(
                    self._get_block_number, 
                    use_cache=False
                )
            
            transactions = []
            # OPTIMIZATION: Reduce block scan limit for serial mode efficiency
            scan_depth = min(100, end_block - start_block + 1)
            target_start = max(start_block, end_block - scan_depth)
            
            logger.info(f"Scanning blocks {target_start} to {end_block} for {address}")

            for block_num in range(end_block, target_start - 1, -1):
                if len(transactions) >= limit: break
                
                try:
                    block = await self.rpc_client.call_with_retry(
                        self.w3.eth.get_block,
                        block_num,
                        True, # full transactions
                        cache_key=f"block:{block_num}"
                    )
                    
                    for tx in block.get('transactions', []):
                        if tx['from'] == address or tx.get('to') == address:
                            transactions.append({
                                'hash': tx.hash.hex(),
                                'from': tx['from'],
                                'to': tx.get('to'),
                                'value': int(tx['value']),
                                'block_number': int(tx['blockNumber']),
                                'timestamp': int(block['timestamp'])
                            })
                            if len(transactions) >= limit: break
                            
                except Exception as e:
                    logger.warning(f"Error reading block {block_num}: {e}")
                    continue
            
            return transactions
            
        except Exception as e:
            logger.error(f"Address fetch failed: {e}")
            raise BlockchainException(f"Failed to fetch address history: {e}")

    async def get_contract_code(self, address: str) -> str:
        """Get contract bytecode"""
        try:
            address = self.w3.to_checksum_address(address)
            code = await self.rpc_client.call_with_retry(
                self.w3.eth.get_code,
                address,
                cache_key=f"code:{address}"
            )
            return code.hex()
        except Exception as e:
            logger.error(f"Failed to get code for {address}: {e}")
            raise BlockchainException(f"Failed to fetch contract code: {e}")