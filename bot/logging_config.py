import logging
import os

def setup_logging(log_filename="trading_bot.log"):
    """
    Sets up file logging for detailed API requests, responses, and errors,
    while keeping console logging clean or disabled so the CLI controls the UX.
    """
    logger = logging.getLogger("trading_bot")
    logger.setLevel(logging.DEBUG)
    
    # Avoid duplicate handlers if setup_logging is called multiple times
    if not logger.handlers:
        # Create file handler which logs debug messages
        file_handler = logging.FileHandler(log_filename, encoding="utf-8")
        file_handler.setLevel(logging.DEBUG)
        
        # Create formatter and add it to the handler
        formatter = logging.Formatter(
            "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
        )
        file_handler.setFormatter(formatter)
        
        # Add handler to the logger
        logger.addHandler(file_handler)
        
    return logger

logger = setup_logging()
