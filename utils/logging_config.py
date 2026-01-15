"""
Logging configuration for BlockGuard
Provides structured JSON logging with rotating file handlers and request ID tracking
"""

import logging
import logging.handlers
import json
import os
import re
from datetime import datetime
from typing import Dict, Any
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
import uuid


class JSONFormatter(logging.Formatter):
    """
    Custom formatter to output logs in JSON format
    """
    
    SENSITIVE_PATTERNS = [
        (r'sk-[a-zA-Z0-9]{32,}', '[API_KEY]'),
        (r'AIza[a-zA-Z0-9_-]{35}', '[API_KEY]'),
        (r'0x[a-fA-F0-9]{40}', '[ADDRESS]'),
        (r'0x[a-fA-F0-9]{64}', '[HASH]'),
        (r'bearer\s+[a-zA-Z0-9_-]+', 'bearer [TOKEN]', re.IGNORECASE),
        (r'password["\']?\s*[:=]\s*["\']?[^"\'}\s]+', 'password=[REDACTED]', re.IGNORECASE),
    ]
    
    def format(self, record: logging.LogRecord) -> str:
        """
        Format log record as JSON
        
        Args:
            record: Log record to format
            
        Returns:
            JSON formatted log string
        """
        # Build base log entry
        log_entry = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "level": record.levelname,
            "logger": record.name,
            "message": self.mask_sensitive_data(record.getMessage()),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno
        }
        
        # Add request ID if available
        if hasattr(record, 'request_id'):
            log_entry['request_id'] = record.request_id
        
        # Add exception info if available
        if record.exc_info:
            log_entry['exception'] = self.mask_sensitive_data(
                self.formatException(record.exc_info)
            )
        
        # Add extra fields
        if hasattr(record, 'extra_data'):
            for key, value in record.extra_data.items():
                if isinstance(value, str):
                    log_entry[key] = self.mask_sensitive_data(value)
                else:
                    log_entry[key] = value
        
        return json.dumps(log_entry)
    
    def mask_sensitive_data(self, text: str) -> str:
        """
        Mask sensitive data in log messages
        
        Args:
            text: Text to mask
            
        Returns:
            Masked text
        """
        if not isinstance(text, str):
            return text
        
        masked = text
        for pattern, replacement, *flags in self.SENSITIVE_PATTERNS:
            flag = flags[0] if flags else 0
            masked = re.sub(pattern, replacement, masked, flags=flag)
        
        return masked


class RequestIDFilter(logging.Filter):
    """
    Filter to inject request ID into log records
    """
    
    def __init__(self):
        super().__init__()
        self.request_id = None
    
    def filter(self, record: logging.LogRecord) -> bool:
        """
        Add request ID to log record
        
        Args:
            record: Log record to modify
            
        Returns:
            Always True to allow all records through
        """
        if not hasattr(record, 'request_id'):
            record.request_id = self.request_id or 'no-request-id'
        return True


def setup_logging(environment: str = None) -> None:
    """
    Configure logging for BlockGuard
    
    Args:
        environment: Environment name (development, production, etc.)
    """
    # Get environment from env var if not provided
    if environment is None:
        environment = os.getenv('ENVIRONMENT', 'development')
    
    # Create logs directory if it doesn't exist
    log_dir = 'logs'
    os.makedirs(log_dir, exist_ok=True)
    
    # Configure root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)
    
    # Clear existing handlers
    root_logger.handlers.clear()
    
    # JSON formatter
    json_formatter = JSONFormatter()
    
    # Rotating file handler for info logs
    info_handler = logging.handlers.RotatingFileHandler(
        os.path.join(log_dir, 'info.log'),
        maxBytes=10 * 1024 * 1024,  # 10MB
        backupCount=5
    )
    info_handler.setLevel(logging.INFO)
    info_handler.setFormatter(json_formatter)
    root_logger.addHandler(info_handler)
    
    # Rotating file handler for error logs
    error_handler = logging.handlers.RotatingFileHandler(
        os.path.join(log_dir, 'error.log'),
        maxBytes=10 * 1024 * 1024,  # 10MB
        backupCount=5
    )
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(json_formatter)
    root_logger.addHandler(error_handler)
    
    # Console handler (only in development)
    if environment.lower() in ['development', 'dev', 'local']:
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        
        class CustomColorFormatter(logging.Formatter):
            """Custom formatter with colors for console output"""
            
            grey = "\x1b[38;20m"
            green = "\x1b[32;20m"
            yellow = "\x1b[33;20m"
            red = "\x1b[31;20m"
            bold_red = "\x1b[31;1m"
            reset = "\x1b[0m"
            
            def format(self, record):
                # Custom coloring based on content patterns
                msg = record.getMessage()
                
                if "✅" in msg or "Success" in msg or "Complete" in msg:
                    color = self.green
                elif "❌" in msg or "Fail" in msg or "Error" in msg:
                    color = self.red
                elif "⚠️" in msg or "Warning" in msg:
                    color = self.yellow
                elif record.levelno == logging.WARNING:
                    color = self.yellow
                elif record.levelno == logging.ERROR:
                    color = self.red
                elif record.levelno == logging.CRITICAL:
                    color = self.bold_red
                else:
                    color = self.grey
                
                # Format: [TIME] [LEVEL] MESSAGE
                timestamp = datetime.now().strftime('%H:%M:%S')
                return f"{self.grey}[{timestamp}]{self.reset} {color}{msg}{self.reset}"

        console_handler.setFormatter(CustomColorFormatter())
        root_logger.addHandler(console_handler)
    
    logging.info(f"Logging configured for {environment} environment")


class RequestIDMiddleware(BaseHTTPMiddleware):
    """
    Middleware to inject X-Request-ID header and track requests
    """
    
    async def dispatch(self, request: Request, call_next):
        """
        Process request and inject request ID
        
        Args:
            request: Incoming request
            call_next: Next middleware/handler
            
        Returns:
            Response with X-Request-ID header
        """
        # Get or generate request ID
        request_id = request.headers.get('X-Request-ID')
        if not request_id:
            request_id = str(uuid.uuid4())
        
        # Store request ID in request state
        request.state.request_id = request_id
        
        # Update logging filter
        for handler in logging.getLogger().handlers:
            for filter in handler.filters:
                if isinstance(filter, RequestIDFilter):
                    filter.request_id = request_id
        
        # Log request
        logger = logging.getLogger(__name__)
        logger.info(
            f"Request started: {request.method} {request.url.path}",
            extra={
                'extra_data': {
                    'request_id': request_id,
                    'method': request.method,
                    'path': request.url.path,
                    'client': request.client.host if request.client else 'unknown'
                }
            }
        )
        
        # Process request
        try:
            response = await call_next(request)
        except Exception as e:
            logger.error(
                f"Request failed: {str(e)}",
                extra={
                    'extra_data': {
                        'request_id': request_id,
                        'error': str(e)
                    }
                },
                exc_info=True
            )
            raise
        
        # Add request ID to response headers
        response.headers['X-Request-ID'] = request_id
        
        # Log response
        logger.info(
            f"Request completed: {request.method} {request.url.path}",
            extra={
                'extra_data': {
                    'request_id': request_id,
                    'status_code': response.status_code
                }
            }
        )
        
        return response


def get_logger(name: str) -> logging.Logger:
    """
    Get a logger instance with request ID support
    
    Args:
        name: Logger name
        
    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)
    
    # Add request ID filter if not already present
    has_filter = any(isinstance(f, RequestIDFilter) for f in logger.filters)
    if not has_filter:
        logger.addFilter(RequestIDFilter())
    
    return logger
