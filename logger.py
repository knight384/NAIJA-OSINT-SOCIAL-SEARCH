import logging
from config import Config

def setup_logger(name="osint_app"):
    logger = logging.getLogger(name)
    
    # Configure level from config
    level = getattr(logging, Config.LOG_LEVEL, logging.INFO)
    if Config.DEBUG:
        level = logging.DEBUG
        
    if not logger.handlers:
        logger.setLevel(level)
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        
        # Console handler
        ch = logging.StreamHandler()
        ch.setFormatter(formatter)
        logger.addHandler(ch)
        
    return logger

logger = setup_logger()
