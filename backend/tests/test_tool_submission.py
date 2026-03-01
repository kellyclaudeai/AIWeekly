"""
AI Weekly - Tool Submission API Tests
Story 1.6: Manual Submission Form - Backend API

Integration tests for the tool submission endpoint.
"""

import pytest
from fastapi.testclient import TestClient
from api.main import app

client = TestClient(app)


class TestToolSubmissionAPI:
    """Test suite for POST /api/tools/discover endpoint."""
    
    def test_successful_submission(self):
        """Test successful tool submission with valid data."""
        payload = {
            "name": "TestAI Tool",
            "url": "https://github.com/test/ai-tool",
            "category": "code_generation",
            "description": "A test AI tool for unit testing",
            "submitted_by_email": "test@example.com"
        }
        
        response = client.post("/api/tools/discover", json=payload)
        
        assert response.status_code == 201
        data = response.json()
        assert "id" in data
        assert "slug" in data
        assert data["status"] == "pending"
        assert "successfully" in data["message"].lower()
    
    def test_invalid_name_too_short(self):
        """Test validation error when name is too short."""
        payload = {
            "name": "AI",  # Only 2 characters, minimum is 3
            "url": "https://github.com/test/ai-tool",
            "category": "code_generation",
            "description": "A test AI tool",
            "submitted_by_email": "test@example.com"
        }
        
        response = client.post("/api/tools/discover", json=payload)
        
        assert response.status_code == 422  # Validation error
        data = response.json()
        assert "detail" in data
    
    def test_invalid_name_too_long(self):
        """Test validation error when name is too long."""
        payload = {
            "name": "A" * 101,  # 101 characters, maximum is 100
            "url": "https://github.com/test/ai-tool",
            "category": "code_generation",
            "description": "A test AI tool",
            "submitted_by_email": "test@example.com"
        }
        
        response = client.post("/api/tools/discover", json=payload)
        
        assert response.status_code == 422
    
    def test_invalid_url_format(self):
        """Test validation error for invalid URL format."""
        payload = {
            "name": "TestAI Tool",
            "url": "not-a-valid-url",
            "category": "code_generation",
            "description": "A test AI tool",
            "submitted_by_email": "test@example.com"
        }
        
        response = client.post("/api/tools/discover", json=payload)
        
        assert response.status_code == 422
    
    def test_invalid_category(self):
        """Test validation error for invalid category."""
        payload = {
            "name": "TestAI Tool",
            "url": "https://github.com/test/ai-tool",
            "category": "invalid_category",
            "description": "A test AI tool",
            "submitted_by_email": "test@example.com"
        }
        
        response = client.post("/api/tools/discover", json=payload)
        
        assert response.status_code == 422
    
    def test_invalid_email(self):
        """Test validation error for invalid email format."""
        payload = {
            "name": "TestAI Tool",
            "url": "https://github.com/test/ai-tool",
            "category": "code_generation",
            "description": "A test AI tool",
            "submitted_by_email": "not-an-email"
        }
        
        response = client.post("/api/tools/discover", json=payload)
        
        assert response.status_code == 422
    
    def test_missing_required_field(self):
        """Test validation error when required field is missing."""
        payload = {
            "name": "TestAI Tool",
            # url is missing
            "category": "code_generation",
            "description": "A test AI tool",
            "submitted_by_email": "test@example.com"
        }
        
        response = client.post("/api/tools/discover", json=payload)
        
        assert response.status_code == 422
    
    def test_description_optional(self):
        """Test that description field is optional."""
        payload = {
            "name": "TestAI Tool",
            "url": "https://github.com/test/another-tool",
            "category": "productivity",
            "submitted_by_email": "test@example.com"
            # description is omitted
        }
        
        response = client.post("/api/tools/discover", json=payload)
        
        # Should succeed even without description
        assert response.status_code in [201, 409]  # 409 if duplicate
    
    def test_description_max_length(self):
        """Test validation error when description exceeds max length."""
        payload = {
            "name": "TestAI Tool",
            "url": "https://github.com/test/ai-tool",
            "category": "code_generation",
            "description": "A" * 501,  # 501 characters, maximum is 500
            "submitted_by_email": "test@example.com"
        }
        
        response = client.post("/api/tools/discover", json=payload)
        
        assert response.status_code == 422
    
    def test_social_media_url_rejected(self):
        """Test that social media post URLs are rejected."""
        # Test Reddit post URL
        payload = {
            "name": "TestAI Tool",
            "url": "https://reddit.com/r/MachineLearning/comments/abc123/test",
            "category": "code_generation",
            "description": "A test",
            "submitted_by_email": "test@example.com"
        }
        
        response = client.post("/api/tools/discover", json=payload)
        assert response.status_code == 400
        
        # Test Twitter post URL
        payload["url"] = "https://twitter.com/user/status/123456"
        response = client.post("/api/tools/discover", json=payload)
        assert response.status_code == 400
    
    def test_localhost_url_rejected(self):
        """Test that localhost URLs are rejected."""
        payload = {
            "name": "TestAI Tool",
            "url": "http://localhost:3000",
            "category": "code_generation",
            "description": "A test",
            "submitted_by_email": "test@example.com"
        }
        
        response = client.post("/api/tools/discover", json=payload)
        assert response.status_code == 400


class TestAPIHealthChecks:
    """Test suite for health check endpoints."""
    
    def test_root_endpoint(self):
        """Test root endpoint returns API information."""
        response = client.get("/")
        
        assert response.status_code == 200
        data = response.json()
        assert data["service"] == "AI Weekly API"
        assert data["status"] == "healthy"
    
    def test_health_check_endpoint(self):
        """Test health check endpoint."""
        response = client.get("/health")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
    
    def test_openapi_documentation(self):
        """Test that OpenAPI documentation is accessible."""
        response = client.get("/openapi.json")
        
        assert response.status_code == 200
        data = response.json()
        assert "openapi" in data
        assert data["info"]["title"] == "AI Weekly API"


# Run tests with: pytest tests/test_tool_submission.py -v
