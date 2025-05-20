import os
import logging
import json
from datetime import datetime

class JsonFormatter(logging.Formatter):
    def format(self, record):
        if isinstance(record.msg, dict):
            return json.dumps(record.msg, ensure_ascii=False)
        return json.dumps({
            "message": record.getMessage(),
            "timestamp": datetime.now().isoformat()
        }, ensure_ascii=False)

def setup_logger(logger_name: str, log_file: str) -> logging.Logger:
    """
    Set up a logger with JSON formatting that ensures the logs directory exists.
    
    Args:
        logger_name (str): Name of the logger
        log_file (str): Name of the log file (e.g., 'song_analysis.log')
        
    Returns:
        logging.Logger: Configured logger instance
    """
    # Create logs directory if it doesn't exist
    logs_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'logs')
    os.makedirs(logs_dir, exist_ok=True)
    
    # Create full path for log file
    log_path = os.path.join(logs_dir, log_file)
    
    # Create logger
    logger = logging.getLogger(logger_name)
    logger.setLevel(logging.INFO)
    
    # Remove any existing handlers
    logger.handlers = []
    
    # Create file handler
    file_handler = logging.FileHandler(log_path, mode='w', encoding='utf-8')
    file_handler.setLevel(logging.INFO)
    
    # Create formatter
    formatter = JsonFormatter()
    file_handler.setFormatter(formatter)
    
    # Add handler to logger
    logger.addHandler(file_handler)
    
    return logger 