"""
RPC Client for blockchain interactions
Provides retry logic, caching, and timeout handling for Infura API calls
"""

import os
import time
import asyncio
import logging
from typing import Dict, Any, Optional
from functools import lru_cache
from datetime import datetime, timedelta

try:
    from web3 import Web3
    from web3.exceptions import Web3Exception
    WEB3_AVAILABLE = True
except ImportError:
    Web3 = None
    Web3Exception = Exception
    WEB3_AVAILABLE = False

from utils.exceptions import BlockchainException, TimeoutException

logger = logging.getLogger(__name__)


class RpcClient:
    """
    Base RPC client for blockchain interactions using Infura
    Implements retry logic, timeout handling, and caching
    """
    
    def __init__(self, rpc_url: Optional[str] = None, network: str = "ethereum"):
        """
        Initialize RPC client
        
        Args:
            rpc_url: RPC endpoint URL (defaults to INFURA_URL from env)
            network: Network name (ethereum, polygon, etc.)
        """
        if not WEB3_AVAILABLE:
            raise BlockchainException("Web3 library not available")
        
        # Get RPC URL from parameter or environment
        # Get RPC URL from parameter
        self.rpc_url = rpc_url
        
        # If no explicit URL provided, look for environment variables
        if not self.rpc_url:
            # Check for specific HTTPS endpoint first (Historical Data)
            self.rpc_url = os.getenv('INFURA_URL_HTTPS')
            
            # Fallback to generic URL or API Key logic
            if not self.rpc_url:
                api_key = os.getenv('INFURA_API_KEY')
                infura_url = os.getenv('INFURA_URL')
                
                # Logic: If specific network requested (not mainnet), try to build URL from Key
                is_default_network = network.lower() in ['ethereum', 'mainnet']
                
                if api_key and (not is_default_network or not infura_url):
                    network_map = {
                        'ethereum': 'mainnet',
                        'mainnet': 'mainnet',
                        'sepolia': 'sepolia',
                        'holesky': 'holesky',
                        'hoodi': 'holesky'
                    }
                    subdomain = network_map.get(network.lower(), 'mainnet')
                    self.rpc_url = f"https://{subdomain}.infura.io/v3/{api_key}"
                
                if not self.rpc_url:
                    self.rpc_url = infura_url
            
            # Check for generic ETHEREUM_RPC_URL
            if not self.rpc_url and is_default_network:
                self.rpc_url = os.getenv('ETHEREUM_RPC_URL')

        if not self.rpc_url:
            raise BlockchainException(
                "No INFURA_URL_HTTPS, INFURA_URL, INFURA_API_KEY, or ETHEREUM_RPC_URL found. Please check configuration."
            )
        
        self.network = network
        self.max_retries = 3
        self.retry_delays = [1, 2, 4]
        self.timeout = 10
        
        # Initialize Web3 connection with Protocol Detection
        try:
            if self.rpc_url.startswith('wss://') or self.rpc_url.startswith('ws://'):
                # Use WebSocket Provider for Live Data
                self.w3 = Web3(Web3.WebSocketProvider(self.rpc_url, websocket_timeout=self.timeout))
                logger.info(f"Connected to {network} via WebSocket (WSS)")
            else:
                # Use HTTP Provider for Historical Data
                self.w3 = Web3(Web3.HTTPProvider(self.rpc_url, request_kwargs={'timeout': self.timeout}))
                logger.info(f"Connected to {network} via HTTP/HTTPS")
            
            if not self.w3.is_connected():
                raise BlockchainException("Failed to connect to Infura endpoint")

        except Exception as e:
            raise BlockchainException(f"Failed to initialize Web3 connection: {str(e)}")
        
        # Simple in-memory cache
        self._cache: Dict[str, tuple] = {}  # key -> (value, expiry_time)
        self._cache_ttl = 300  # 5 minutes
        self._cache_max_size = 100
    
    async def call_with_retry(
        self, 
        func, 
        *args, 
        use_cache: bool = True,
        cache_key: Optional[str] = None,
        **kwargs
    ) -> Any:
        """
        Call a function with retry logic and optional caching
        
        Args:
            func: Function to call
            *args: Positional arguments for the function
            use_cache: Whether to use caching
            cache_key: Custom cache key (auto-generated if not provided)
            **kwargs: Keyword arguments for the function
            
        Returns:
            Function result
            
        Raises:
            TimeoutException: If all retries fail due to timeout
            BlockchainException: If call fails after retries
        """
        # Check cache first
        if use_cache:
            if cache_key is None:
                cache_key = self._generate_cache_key(func.__name__, args, kwargs)
            
            cached_value = self._get_from_cache(cache_key)
            if cached_value is not None:
                logger.debug(f"Cache hit for {cache_key}")
                return cached_value
        
        # Retry logic
        last_exception = None
        for attempt in range(self.max_retries):
            try:
                # Execute the function (sync or async)
                if asyncio.iscoroutinefunction(func):
                    result = await asyncio.wait_for(
                        func(*args, **kwargs),
                        timeout=self.timeout
                    )
                else:
                    result = await asyncio.wait_for(
                        asyncio.to_thread(func, *args, **kwargs),
                        timeout=self.timeout
                    )
                
                # Cache the result
                if use_cache and cache_key:
                    self._add_to_cache(cache_key, result)
                
                return result
                
            except asyncio.TimeoutError:
                last_exception = TimeoutException(
                    f"RPC call timed out after {self.timeout}s (attempt {attempt + 1}/{self.max_retries})"
                )
                logger.warning(str(last_exception))
                
            except Web3Exception as e:
                last_exception = BlockchainException(f"Web3 error: {str(e)}")
                logger.warning(f"Web3 error on attempt {attempt + 1}/{self.max_retries}: {str(e)}")
                
            except Exception as e:
                last_exception = BlockchainException(f"RPC call failed: {str(e)}")
                logger.warning(f"Error on attempt {attempt + 1}/{self.max_retries}: {str(e)}")
            
            # Wait before retry (except on last attempt)
            if attempt < self.max_retries - 1:
                delay = self.retry_delays[attempt]
                logger.info(f"Retrying in {delay}s...")
                await asyncio.sleep(delay)
        
        # All retries failed
        logger.error(f"All {self.max_retries} retry attempts failed")
        raise last_exception
    
    def _generate_cache_key(self, func_name: str, args: tuple, kwargs: dict) -> str:
        """
        Generate cache key from function name and arguments
        
        Args:
            func_name: Name of the function
            args: Positional arguments
            kwargs: Keyword arguments
            
        Returns:
            Cache key string
        """
        # Simple cache key generation
        key_parts = [func_name]
        key_parts.extend(str(arg) for arg in args)
        key_parts.extend(f"{k}={v}" for k, v in sorted(kwargs.items()))
        return ":".join(key_parts)
    
    def _get_from_cache(self, key: str) -> Optional[Any]:
        """
        Get value from cache if not expired
        
        Args:
            key: Cache key
            
        Returns:
            Cached value or None if not found/expired
        """
        if key in self._cache:
            value, expiry = self._cache[key]
            if datetime.now() < expiry:
                return value
            else:
                # Remove expired entry
                del self._cache[key]
        return None
    
    def _add_to_cache(self, key: str, value: Any) -> None:
        """
        Add value to cache with TTL
        
        Args:
            key: Cache key
            value: Value to cache
        """
        # Implement simple LRU by removing oldest if cache is full
        if len(self._cache) >= self._cache_max_size:
            # Remove oldest entry
            oldest_key = min(self._cache.keys(), key=lambda k: self._cache[k][1])
            del self._cache[oldest_key]
        
        expiry = datetime.now() + timedelta(seconds=self._cache_ttl)
        self._cache[key] = (value, expiry)
        logger.debug(f"Cached {key} until {expiry}")
    
    def clear_cache(self) -> None:
        """Clear all cached entries"""
        self._cache.clear()
        logger.info("Cache cleared")
    
    def get_cache_stats(self) -> Dict[str, int]:
        """
        Get cache statistics
        
        Returns:
            Dictionary with cache stats
        """
        return {
            "size": len(self._cache),
            "max_size": self._cache_max_size,
            "ttl_seconds": self._cache_ttl
        }
