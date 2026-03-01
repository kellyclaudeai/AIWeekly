"""
AI Weekly - Tools API Routes
Story 1.6: Manual Submission Form - Backend API

REST API endpoints for tool discovery and submission.
"""

import logging
from fastapi import APIRouter, Request, HTTPException, status
from slowapi import Limiter
from slowapi.util import get_remote_address

from models.tool import (
    ToolSubmissionRequest,
    ToolSubmissionResponse,
    ToolErrorResponse,
    Tool
)
from utils.database import db
from utils.url_validator import normalize_url, is_url_accessible, is_valid_tool_url

logger = logging.getLogger(__name__)
limiter = Limiter(key_func=get_remote_address)

router = APIRouter()


@router.post(
    "/tools/discover",
    response_model=ToolSubmissionResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        201: {
            "description": "Tool submitted successfully",
            "model": ToolSubmissionResponse
        },
        400: {
            "description": "Invalid input data",
            "model": ToolErrorResponse
        },
        409: {
            "description": "Tool already exists (duplicate URL)",
            "model": ToolErrorResponse
        },
        429: {
            "description": "Rate limit exceeded (max 5 submissions per hour per IP)",
            "model": ToolErrorResponse
        },
        500: {
            "description": "Internal server error",
            "model": ToolErrorResponse
        }
    },
    summary="Submit a new AI tool for review",
    description="""
    Submit a new AI tool for testing and review.
    
    This endpoint accepts manual tool submissions from the public web form.
    Each submission is validated, checked for duplicates, and queued for testing.
    
    **Rate Limit:** 5 submissions per hour per IP address
    
    **Process:**
    1. Input validation (name, URL, category, email)
    2. URL accessibility check (HTTP HEAD request)
    3. Duplicate detection (by normalized URL)
    4. Database insertion with status='pending' and priority=3
    5. Return tool ID and slug
    
    **Testing Timeline:**
    Submitted tools are typically tested within 2-3 days and will appear
    in the next newsletter after testing is complete.
    """
)
@limiter.limit("5/hour")  # Rate limit: 5 submissions per hour per IP
async def submit_tool(
    request: Request,
    submission: ToolSubmissionRequest
) -> ToolSubmissionResponse:
    """
    Submit a new AI tool for review.
    
    Args:
        request: FastAPI request object (for rate limiting)
        submission: Tool submission data
        
    Returns:
        ToolSubmissionResponse with tool ID and slug
        
    Raises:
        HTTPException 400: Invalid input data
        HTTPException 409: Duplicate tool (URL already exists)
        HTTPException 500: Database error
    """
    
    # Step 1: Validate URL format and accessibility
    logger.info(f"Processing tool submission: {submission.name} ({submission.url})")
    
    # Check if URL is appropriate for a tool (not a social media post, etc.)
    is_valid, validation_error = is_valid_tool_url(str(submission.url))
    if not is_valid:
        logger.warning(f"Invalid tool URL: {validation_error}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "error": "invalid_url",
                "message": validation_error,
                "field": "url"
            }
        )
    
    # Check if URL is accessible
    is_accessible, accessibility_error = is_url_accessible(str(submission.url))
    if not is_accessible:
        logger.warning(f"URL not accessible: {accessibility_error}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "error": "url_not_accessible",
                "message": f"Unable to access the provided URL. {accessibility_error}",
                "field": "url"
            }
        )
    
    # Step 2: Normalize URL and check for duplicates
    normalized_url = normalize_url(str(submission.url))
    logger.info(f"Normalized URL: {normalized_url}")
    
    try:
        existing_tool = await db.find_duplicate_by_url(normalized_url)
        
        if existing_tool:
            logger.info(f"Duplicate tool found: {existing_tool['name']} (ID: {existing_tool['id']})")
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail={
                    "error": "duplicate_tool",
                    "message": f"A tool with this URL already exists: {existing_tool['name']}",
                    "existing_tool": {
                        "id": existing_tool['id'],
                        "slug": existing_tool['slug'],
                        "name": existing_tool['name'],
                        "status": existing_tool['status']
                    }
                }
            )
    
    except HTTPException:
        # Re-raise HTTP exceptions (duplicate, etc.)
        raise
    except Exception as e:
        logger.error(f"Error checking for duplicates: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "database_error",
                "message": "An error occurred while checking for duplicates. Please try again later."
            }
        )
    
    # Step 3: Generate slug and prepare tool data
    slug = Tool.generate_slug(submission.name)
    logger.info(f"Generated slug: {slug}")
    
    # Check if slug already exists (rare, but possible with similar names)
    try:
        existing_slug_tool = await db.get_tool_by_slug(slug)
        if existing_slug_tool:
            # Append a number to make slug unique
            counter = 1
            while existing_slug_tool:
                new_slug = f"{slug}-{counter}"
                existing_slug_tool = await db.get_tool_by_slug(new_slug)
                counter += 1
            slug = f"{slug}-{counter - 1}"
            logger.info(f"Slug collision resolved, using: {slug}")
    except Exception as e:
        logger.error(f"Error checking slug uniqueness: {e}", exc_info=True)
        # Continue anyway - database will enforce uniqueness
    
    tool_data = {
        "slug": slug,
        "name": submission.name,
        "url": normalized_url,
        "description": submission.description,
        "category": submission.category,
        "source": "manual_submission",
        "source_url": None,
        "status": "pending",
        "priority": 3,  # Lower priority than social discoveries
        "metadata": {
            "submitted_by": submission.submitted_by_email,
            "original_url": str(submission.url),  # Keep original URL before normalization
            "submission_ip": get_remote_address(request)
        }
    }
    
    # Step 4: Insert tool into database
    try:
        inserted_tool = await db.insert_tool(tool_data)
        
        logger.info(f"Tool submitted successfully: {inserted_tool['name']} (ID: {inserted_tool['id']})")
        
        return ToolSubmissionResponse(
            id=inserted_tool['id'],
            slug=inserted_tool['slug'],
            status=inserted_tool['status'],
            message="Tool submitted successfully. We'll test it within 2-3 days and notify you when the review is published."
        )
    
    except Exception as e:
        logger.error(f"Error inserting tool: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "database_error",
                "message": "An error occurred while saving your submission. Please try again later."
            }
        )


@router.get(
    "/tools/discover/status",
    summary="Check rate limit status",
    description="Check current rate limit status for tool submissions"
)
async def check_rate_limit_status(request: Request):
    """
    Check rate limit status for the current IP.
    
    Returns information about remaining submissions allowed.
    """
    # This is a placeholder - slowapi doesn't expose remaining count easily
    # In production, you'd query Redis directly
    return {
        "rate_limit": "5 submissions per hour",
        "message": "Check response headers for X-RateLimit-* information"
    }
