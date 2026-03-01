"""
AI Weekly - Tool Data Models
Story 1.6: Manual Submission Form - Backend API

Pydantic models for tool submission validation and response serialization.
"""

from datetime import datetime
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field, HttpUrl, EmailStr, field_validator
from slugify import slugify


class ToolSubmissionRequest(BaseModel):
    """
    Request schema for manual tool submissions.
    
    Validates user input from the public submission form.
    """
    name: str = Field(
        ...,
        min_length=3,
        max_length=100,
        description="Name of the AI tool (3-100 characters)"
    )
    url: HttpUrl = Field(
        ...,
        description="Valid HTTP/HTTPS URL of the tool"
    )
    category: str = Field(
        ...,
        description="Tool category (must match predefined enum)"
    )
    description: Optional[str] = Field(
        None,
        max_length=500,
        description="Brief description of the tool (max 500 characters)"
    )
    submitted_by_email: EmailStr = Field(
        ...,
        description="Valid email address of the submitter"
    )
    
    @field_validator('category')
    @classmethod
    def validate_category(cls, v: str) -> str:
        """Validate category against allowed values."""
        allowed_categories = [
            'code_generation',
            'image_video',
            'data_analysis',
            'research',
            'productivity',
            'chatbots',
            'other'
        ]
        if v not in allowed_categories:
            raise ValueError(
                f"Invalid category. Must be one of: {', '.join(allowed_categories)}"
            )
        return v
    
    @field_validator('name')
    @classmethod
    def validate_name(cls, v: str) -> str:
        """Validate name contains meaningful content."""
        # Remove extra whitespace
        v = ' '.join(v.split())
        
        # Check for minimum meaningful content (not just special characters)
        if not any(c.isalnum() for c in v):
            raise ValueError("Name must contain at least one alphanumeric character")
        
        return v
    
    class Config:
        json_schema_extra = {
            "example": {
                "name": "AwesomeAI",
                "url": "https://awesomeai.com",
                "category": "code_generation",
                "description": "AI pair programming tool for developers",
                "submitted_by_email": "user@example.com"
            }
        }


class ToolSubmissionResponse(BaseModel):
    """
    Response schema for successful tool submission.
    
    Returns tool ID, slug, and confirmation message.
    """
    id: str = Field(..., description="UUID of the created tool")
    slug: str = Field(..., description="URL-friendly slug for the tool")
    status: str = Field(default="pending", description="Processing status")
    message: str = Field(
        default="Tool submitted successfully. We'll test it within 2-3 days.",
        description="Confirmation message for user"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "id": "f47ac10b-58cc-4372-a567-0e02b2c3d479",
                "slug": "awesomeai",
                "status": "pending",
                "message": "Tool submitted successfully. We'll test it within 2-3 days."
            }
        }


class ToolErrorResponse(BaseModel):
    """
    Error response schema for validation failures.
    
    Returns detailed error information with field-level errors.
    """
    error: str = Field(..., description="Error type")
    message: str = Field(..., description="Human-readable error message")
    details: Optional[Dict[str, Any]] = Field(
        None,
        description="Additional error details (e.g., field-level validation errors)"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "error": "validation_error",
                "message": "Invalid input data",
                "details": {
                    "name": "Field must be between 3 and 100 characters",
                    "url": "Invalid URL format"
                }
            }
        }


class Tool(BaseModel):
    """
    Database model for tools (for internal use).
    
    Matches the Supabase tools table schema.
    """
    id: Optional[str] = None
    slug: str
    name: str
    url: str
    description: Optional[str] = None
    category: str
    source: str = "manual_submission"
    source_url: Optional[str] = None
    discovered_at: Optional[datetime] = None
    status: str = "pending"
    priority: int = 3  # Lower priority for manual submissions
    metadata: Dict[str, Any] = {}
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    @staticmethod
    def generate_slug(name: str) -> str:
        """Generate URL-friendly slug from tool name."""
        return slugify(name, max_length=100)
