"""
AI Weekly - Test Logs API Routes
Story 2.5: Test Log Storage & Retrieval

REST API endpoints for retrieving detailed test execution logs.
"""

import logging
from typing import Optional, Dict, Any
from fastapi import APIRouter, HTTPException, status, Path
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from utils.database import db

logger = logging.getLogger(__name__)

router = APIRouter()


class TestLogResponse(BaseModel):
    """Response model for test log data."""
    rating_id: str = Field(..., description="UUID of the rating this log belongs to")
    tool_name: str = Field(..., description="Name of the tested tool")
    tool_slug: str = Field(..., description="URL slug of the tool")
    tool_category: str = Field(..., description="Tool category")
    rating: str = Field(..., description="Rating (green/yellow/red)")
    one_sentence_take: str = Field(..., description="Brief rating explanation")
    log_data: Dict[str, Any] = Field(..., description="Structured test execution log")
    screenshots: list[str] = Field(default_factory=list, description="Screenshot URLs")
    execution_time_ms: Optional[int] = Field(None, description="Total execution time in milliseconds")
    test_duration_seconds: Optional[int] = Field(None, description="Test duration in seconds")
    container_id: Optional[str] = Field(None, description="Docker container ID")
    exit_code: Optional[int] = Field(None, description="Container exit code")
    error_message: Optional[str] = Field(None, description="Error message if test failed")
    tested_at: str = Field(..., description="Timestamp when tool was tested")
    created_at: str = Field(..., description="Timestamp when log was created")


class TestLogErrorResponse(BaseModel):
    """Error response model."""
    error: str = Field(..., description="Error type")
    message: str = Field(..., description="Human-readable error message")


@router.get(
    "/test-logs/{rating_id}",
    response_model=TestLogResponse,
    status_code=status.HTTP_200_OK,
    responses={
        200: {
            "description": "Test log retrieved successfully",
            "model": TestLogResponse
        },
        404: {
            "description": "Test log not found or not published",
            "model": TestLogErrorResponse
        },
        500: {
            "description": "Internal server error",
            "model": TestLogErrorResponse
        }
    },
    summary="Retrieve detailed test log for a rating",
    description="""
    Retrieve the complete test execution log for a specific rating.
    
    This endpoint returns detailed information about how a tool was tested,
    including step-by-step execution logs, observations, errors, and screenshots.
    
    **Public Access:** Only published ratings have publicly accessible logs.
    Unpublished ratings return 404 (requires authentication in the future).
    
    **Performance:** Response time target <500ms
    
    **Use Cases:**
    - Transparency: Users can verify how ratings were determined
    - Debugging: Developers can see what went wrong during testing
    - Archive: Historical record of all test executions
    """
)
async def get_test_log(
    rating_id: str = Path(..., description="UUID of the rating to retrieve logs for")
) -> TestLogResponse:
    """
    Retrieve test log for a specific rating.
    
    Args:
        rating_id: UUID of the rating
        
    Returns:
        TestLogResponse with complete test execution details
        
    Raises:
        HTTPException 404: Test log not found or not published
        HTTPException 500: Database error
    """
    
    try:
        logger.info(f"Fetching test log for rating_id: {rating_id}")
        
        # Query the database for test log with rating and tool information
        # Join test_logs -> ratings -> tools to get all necessary data
        response = db.client.table('test_logs').select(
            '''
            rating_id,
            log_data,
            screenshots,
            execution_time_ms,
            container_id,
            exit_code,
            error_message,
            created_at,
            ratings!inner(
                rating,
                one_sentence_take,
                test_duration_seconds,
                tested_at,
                is_published,
                tools!inner(
                    name,
                    slug,
                    category
                )
            )
            '''
        ).eq('rating_id', rating_id).limit(1).execute()
        
        # Check if test log exists
        if not response.data or len(response.data) == 0:
            logger.warning(f"Test log not found for rating_id: {rating_id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={
                    "error": "not_found",
                    "message": f"Test log not found for rating ID: {rating_id}"
                }
            )
        
        log = response.data[0]
        rating = log['ratings']
        tool = rating['tools']
        
        # Check if rating is published (enforce public access rule)
        if not rating['is_published']:
            logger.warning(f"Attempted access to unpublished test log: {rating_id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={
                    "error": "not_found",
                    "message": "Test log not found or not yet published"
                }
            )
        
        # Build response
        test_log_response = TestLogResponse(
            rating_id=log['rating_id'],
            tool_name=tool['name'],
            tool_slug=tool['slug'],
            tool_category=tool['category'],
            rating=rating['rating'],
            one_sentence_take=rating['one_sentence_take'],
            log_data=log['log_data'],
            screenshots=log['screenshots'] or [],
            execution_time_ms=log['execution_time_ms'],
            test_duration_seconds=rating['test_duration_seconds'],
            container_id=log['container_id'],
            exit_code=log['exit_code'],
            error_message=log['error_message'],
            tested_at=rating['tested_at'],
            created_at=log['created_at']
        )
        
        logger.info(f"Successfully retrieved test log for {tool['name']} (rating_id: {rating_id})")
        return test_log_response
        
    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise
        
    except Exception as e:
        logger.error(f"Error retrieving test log for rating_id {rating_id}: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "internal_server_error",
                "message": "An error occurred while retrieving the test log. Please try again later."
            }
        )
