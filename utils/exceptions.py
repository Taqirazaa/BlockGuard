"""
Custom exceptions and global exception handler for BlockGuard
"""

from fastapi import Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from pydantic import ValidationError
import traceback
import logging
import re
from datetime import datetime
from typing import Union

logger = logging.getLogger(__name__)


class BlockGuardException(Exception):
    """Base exception for BlockGuard"""
    def __init__(self, message: str, status_code: int = 500):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)


class TimeoutException(BlockGuardException):
    """Raised when an operation times out"""
    def __init__(self, message: str = "Operation timed out"):
        super().__init__(message, status_code=504)


class BlockchainException(BlockGuardException):
    """Raised when blockchain operations fail"""
    def __init__(self, message: str = "Blockchain operation failed"):
        super().__init__(message, status_code=503)


class AgentException(BlockGuardException):
    """Raised when an agent fails"""
    def __init__(self, message: str = "Agent execution failed"):
        super().__init__(message, status_code=500)


class RAGException(BlockGuardException):
    """Raised when RAG operations fail"""
    def __init__(self, message: str = "RAG operation failed"):
        super().__init__(message, status_code=500)


def sanitize_error_message(message: str) -> str:
    """
    Sanitize error messages to remove sensitive information
    
    Args:
        message: Error message to sanitize
        
    Returns:
        Sanitized error message
    """
    # Pattern to match API keys, addresses, and other sensitive data
    patterns = [
        (r'sk-[a-zA-Z0-9]{32,}', '[API_KEY]'),  # OpenAI/similar API keys
        (r'AIza[a-zA-Z0-9_-]{35}', '[API_KEY]'),  # Google API keys
        (r'0x[a-fA-F0-9]{40}', '[ADDRESS]'),  # Ethereum addresses
        (r'0x[a-fA-F0-9]{64}', '[HASH]'),  # Transaction hashes
        (r'bearer\s+[a-zA-Z0-9_-]+', 'bearer [TOKEN]', re.IGNORECASE),  # Bearer tokens
        (r'password["\']?\s*[:=]\s*["\']?[^"\'}\s]+', 'password=[REDACTED]', re.IGNORECASE),
    ]
    
    sanitized = message
    for pattern, replacement, *flags in patterns:
        flag = flags[0] if flags else 0
        sanitized = re.sub(pattern, replacement, sanitized, flags=flag)
    
    return sanitized


def get_sanitized_traceback() -> str:
    """
    Get current traceback with sensitive information sanitized
    
    Returns:
        Sanitized traceback string
    """
    tb = traceback.format_exc()
    return sanitize_error_message(tb)


async def global_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """
    Global exception handler for FastAPI application
    
    Maps exceptions to appropriate HTTP status codes and returns
    structured error responses.
    
    Args:
        request: FastAPI request object
        exc: Exception that was raised
        
    Returns:
        JSONResponse with error details
    """
    # Default values
    status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
    error_type = "InternalServerError"
    detail = "An internal error occurred"
    
    # Map exception types to status codes
    if isinstance(exc, RequestValidationError) or isinstance(exc, ValidationError):
        status_code = status.HTTP_422_UNPROCESSABLE_ENTITY
        error_type = "ValidationError"
        detail = str(exc)
    elif isinstance(exc, ValueError):
        status_code = status.HTTP_400_BAD_REQUEST
        error_type = "ValueError"
        detail = str(exc)
    elif isinstance(exc, TimeoutException):
        status_code = exc.status_code
        error_type = "TimeoutError"
        detail = exc.message
    elif isinstance(exc, BlockchainException):
        status_code = exc.status_code
        error_type = "BlockchainError"
        detail = exc.message
    elif isinstance(exc, AgentException):
        status_code = exc.status_code
        error_type = "AgentError"
        detail = exc.message
    elif isinstance(exc, RAGException):
        status_code = exc.status_code
        error_type = "RAGError"
        detail = exc.message
    elif isinstance(exc, BlockGuardException):
        status_code = exc.status_code
        error_type = type(exc).__name__
        detail = exc.message
    else:
        # Generic exception
        error_type = type(exc).__name__
        detail = str(exc)
    
    # Sanitize detail message
    sanitized_detail = sanitize_error_message(detail)
    
    # Log the error with sanitized traceback
    logger.error(
        f"Exception occurred: {error_type} - {sanitized_detail}",
        extra={
            "error_type": error_type,
            "status_code": status_code,
            "path": request.url.path,
            "method": request.method,
            "traceback": get_sanitized_traceback()
        }
    )
    
    # Build error response
    error_response = {
        "error": error_type,
        "detail": sanitized_detail,
        "status_code": status_code,
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "path": request.url.path
    }
    
    return JSONResponse(
        status_code=status_code,
        content=error_response
    )


async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    """
    Handler specifically for request validation errors
    
    Args:
        request: FastAPI request object
        exc: Validation error that was raised
        
    Returns:
        JSONResponse with validation error details
    """
    errors = []
    for error in exc.errors():
        errors.append({
            "loc": error["loc"],
            "msg": error["msg"],
            "type": error["type"]
        })
    
    logger.warning(
        f"Validation error on {request.url.path}",
        extra={
            "errors": errors,
            "path": request.url.path,
            "method": request.method
        }
    )
    
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "error": "ValidationError",
            "detail": "Request validation failed",
            "status_code": 422,
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "path": request.url.path,
            "errors": errors
        }
    )
