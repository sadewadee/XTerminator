"""
XHumans - AI-Powered Content Generation & SEO Automation System
"""

__version__ = "1.0.0"
__author__ = "XHumans Team"
__email__ = "dev@xhumans.ai"

from src.config.settings import Settings

# Initialize global configuration
settings = Settings()

__all__ = ["settings", "__version__"]
