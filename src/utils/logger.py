"""Custom logger utilities"""

from loguru import logger

def get_logger(name: str):
    """Get logger instance for module"""
    return logger.bind(module=name)
