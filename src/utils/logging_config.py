import os
import logging
import json
from datetime import datetime

def setup_logger(logger_name: str, log_file: str) -> logging.Logger:
    """
    Set up a logger with file handler that ensures the logs directory exists.
    
    Args:
        logger_name (str): Name of the logger
        log_file (str): Name of the log file (e.g., 'preprocessing.log')
        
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
    
    # Create formatter that includes timestamp
    formatter = logging.Formatter('%(message)s')
    file_handler.setFormatter(formatter)
    
    # Add handler to logger
    logger.addHandler(file_handler)
    
    return logger

def log_preprocessing(logger: logging.Logger, song_name: str, needs_web_search: bool, result: dict):
    """Helper function to format preprocessing logs."""
    status = "✓ Web Search Used" if needs_web_search else "✓ Direct Analysis"
    logger.info(f"""
{'='*80}
Procesamiento de canción completado
{'='*80}
Canción: {song_name}
Estado: {status}

Resultado completo:
{json.dumps(result, indent=2, ensure_ascii=False)}
{'='*80}""") 