import os
import logging
import csv
import time
from datetime import datetime

# Configuration
EVAL_DIR = "evaluation"
LOG_FILE = os.path.join(EVAL_DIR, "evaluation.log")
UNIFIED_CSV = os.path.join(EVAL_DIR, "unified_metrics.csv")

# Standard Schema
CSV_HEADERS = [
    "Timestamp", 
    "Test_Module", 
    "Operation", 
    "Status", 
    "Duration_ms", 
    "Throughput_Metric",
    "Tokens_Sec",
    "Input_Bytes", 
    "Output_Bytes", 
    "Metric_Name", 
    "Metric_Value"
]

def setup_logging():
    """Configures logging to file and stdout."""
    if not os.path.exists(EVAL_DIR):
        os.makedirs(EVAL_DIR)

    # Initialize Unified CSV with headers if it doesn't exist
    if not os.path.exists(UNIFIED_CSV):
        with open(UNIFIED_CSV, mode='w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=CSV_HEADERS)
            writer.writeheader()

    # Create a custom logger
    logger = logging.getLogger("BlockGuardEval")
    logger.setLevel(logging.INFO)
    
    # Clear existing handlers to avoid duplicates
    if logger.hasHandlers():
        logger.handlers.clear()

    # File Handler
    file_handler = logging.FileHandler(LOG_FILE)
    file_formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
    file_handler.setFormatter(file_formatter)
    logger.addHandler(file_handler)

    # Console Handler
    console_handler = logging.StreamHandler()
    console_formatter = logging.Formatter('%(message)s') # Simpler for console
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)

    return logger

logger = setup_logging()

def log_event(event_type: str, details: dict):
    """Logs a structured event."""
    msg = f"[{event_type}] {details}"
    logger.info(msg)

def append_to_csv(filename: str, headers: list, row: dict):
    """
    DEPRECATED: Use log_to_unified_csv instead.
    """
    pass

def log_to_unified_csv(
    test_module: str,
    operation: str,
    status: str = "Success",
    duration_ms: float = 0.0,
    throughput: float = 0.0,
    input_bytes: int = 0,
    output_bytes: int = 0,
    metric_name: str = "",
    metric_value: float = 0.0
):
    """Appends a row to the unified metrics CSV."""
    row = {
        "Timestamp": datetime.now().isoformat(),
        "Test_Module": test_module,
        "Operation": operation,
        "Status": status,
        "Duration_ms": f"{duration_ms:.2f}",
        "Throughput_Metric": "tokens/sec" if throughput > 0 else "",
        "Tokens_Sec": f"{throughput:.2f}" if throughput > 0 else "0.00",
        "Input_Bytes": input_bytes,
        "Output_Bytes": output_bytes,
        "Metric_Name": metric_name,
        "Metric_Value": f"{metric_value:.4f}"
    }
    
    with open(UNIFIED_CSV, mode='a', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=CSV_HEADERS)
        writer.writerow(row)

def get_timestamp():
    """Returns current ISO timestamp."""
    return datetime.now().isoformat()
