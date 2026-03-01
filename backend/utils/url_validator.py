"""
AI Weekly - URL Validation Utilities
Story 1.6: Manual Submission Form - Backend API

Utilities for validating URL accessibility and normalizing URLs for deduplication.
"""

import re
import requests
from typing import Tuple
from urllib.parse import urlparse, urlunparse


def normalize_url(url: str) -> str:
    """
    Normalize URL for deduplication checking.
    
    - Convert to lowercase
    - Remove trailing slash
    - Remove www. prefix
    - Keep query parameters (they might be significant for some tools)
    
    Args:
        url: Raw URL string
        
    Returns:
        Normalized URL string
    """
    parsed = urlparse(url.lower())
    
    # Remove www. from hostname
    hostname = parsed.netloc
    if hostname.startswith('www.'):
        hostname = hostname[4:]
    
    # Remove trailing slash from path
    path = parsed.path.rstrip('/')
    if not path:
        path = '/'
    
    # Reconstruct URL
    normalized = urlunparse((
        parsed.scheme,
        hostname,
        path,
        parsed.params,
        parsed.query,
        ''  # Remove fragment
    ))
    
    return normalized


def is_url_accessible(url: str, timeout: int = 5) -> Tuple[bool, str]:
    """
    Check if URL is accessible via HTTP HEAD request.
    
    Args:
        url: URL to check
        timeout: Request timeout in seconds
        
    Returns:
        Tuple of (is_accessible: bool, error_message: str)
    """
    try:
        # Use HEAD request for efficiency (doesn't download full page)
        response = requests.head(
            str(url),
            timeout=timeout,
            allow_redirects=True,
            headers={'User-Agent': 'AIWeekly-Bot/1.0'}
        )
        
        # Consider 2xx and 3xx status codes as accessible
        # Some sites block HEAD requests but allow GET
        if response.status_code >= 400:
            # Retry with GET request
            response = requests.get(
                str(url),
                timeout=timeout,
                allow_redirects=True,
                headers={'User-Agent': 'AIWeekly-Bot/1.0'},
                stream=True  # Don't download full content
            )
            response.close()
        
        if 200 <= response.status_code < 400:
            return True, ""
        else:
            return False, f"URL returned status code {response.status_code}"
            
    except requests.exceptions.Timeout:
        return False, "URL request timed out (server not responding)"
    
    except requests.exceptions.ConnectionError:
        return False, "Unable to connect to URL (domain may not exist)"
    
    except requests.exceptions.TooManyRedirects:
        return False, "URL has too many redirects (possible redirect loop)"
    
    except requests.exceptions.RequestException as e:
        return False, f"URL validation failed: {str(e)}"
    
    except Exception as e:
        return False, f"Unexpected error validating URL: {str(e)}"


def is_valid_tool_url(url: str) -> Tuple[bool, str]:
    """
    Validate that URL is appropriate for a tool submission.
    
    Rejects common non-tool URLs (social media posts, search results, etc.)
    
    Args:
        url: URL to validate
        
    Returns:
        Tuple of (is_valid: bool, error_message: str)
    """
    url_lower = url.lower()
    
    # Reject social media post URLs (should be in source_url, not main url)
    social_patterns = [
        r'reddit\.com/r/.*/comments',
        r'twitter\.com/.*/status',
        r'x\.com/.*/status',
        r'facebook\.com/.*/posts',
        r'linkedin\.com/posts'
    ]
    
    for pattern in social_patterns:
        if re.search(pattern, url_lower):
            return False, "URL appears to be a social media post. Please provide the actual tool URL."
    
    # Reject search engine result URLs
    search_patterns = [
        r'google\.com/search',
        r'bing\.com/search',
        r'duckduckgo\.com/\?q='
    ]
    
    for pattern in search_patterns:
        if re.search(pattern, url_lower):
            return False, "URL appears to be a search result. Please provide the direct tool URL."
    
    # Reject obviously invalid URLs
    if url_lower in ['http://localhost', 'https://localhost', 'http://127.0.0.1', 'https://127.0.0.1']:
        return False, "Local URLs are not allowed"
    
    if url_lower in ['http://example.com', 'https://example.com']:
        return False, "Example URLs are not allowed"
    
    return True, ""
