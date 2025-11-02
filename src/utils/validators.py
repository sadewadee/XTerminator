"""Data validation utilities"""

import re
from typing import Optional
from urllib.parse import urlparse


def validate_url(url: str) -> bool:
    """Validate URL format"""
    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc])
    except:
        return False


def validate_keyword(keyword: str) -> bool:
    """Validate keyword format"""
    if not keyword or len(keyword.strip()) == 0:
        return False
    if len(keyword) > 500:
        return False
    return True


def sanitize_filename(filename: str) -> str:
    """Sanitize filename to remove invalid characters"""
    # Remove invalid characters
    filename = re.sub(r'[<>:"/\|?*]', '', filename)
    # Replace spaces with hyphens
    filename = filename.replace(' ', '-')
    # Lowercase
    filename = filename.lower()
    return filename
