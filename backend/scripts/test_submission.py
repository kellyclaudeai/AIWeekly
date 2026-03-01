#!/usr/bin/env python3
"""
AI Weekly - Manual Tool Submission Test Script
Story 1.6: Manual Submission Form - Backend API

Demonstrates manual tool submission via the API endpoint.
Tests various scenarios including valid submissions, duplicates, and errors.
"""

import requests
import json
from typing import Dict, Any


# Configuration
API_BASE_URL = "http://localhost:8000"  # Change to production URL when deployed
DISCOVER_ENDPOINT = f"{API_BASE_URL}/api/tools/discover"


def print_response(title: str, response: requests.Response):
    """Pretty print API response."""
    print(f"\n{'=' * 80}")
    print(f"{title}")
    print(f"{'=' * 80}")
    print(f"Status Code: {response.status_code}")
    print(f"Headers: {dict(response.headers)}")
    print(f"\nResponse Body:")
    try:
        print(json.dumps(response.json(), indent=2))
    except:
        print(response.text)
    print(f"{'=' * 80}\n")


def test_successful_submission():
    """Test 1: Successful tool submission."""
    print("\n🧪 TEST 1: Successful Tool Submission")
    
    payload = {
        "name": "GPT-4 Turbo",
        "url": "https://platform.openai.com/docs/models/gpt-4-turbo",
        "category": "chatbots",
        "description": "OpenAI's latest GPT-4 Turbo model with improved performance and lower cost",
        "submitted_by_email": "demo@aiweekly.com"
    }
    
    try:
        response = requests.post(DISCOVER_ENDPOINT, json=payload)
        print_response("✅ Successful Submission", response)
        
        if response.status_code == 201:
            print("✅ PASS: Tool submitted successfully")
            return response.json()
        elif response.status_code == 409:
            print("⚠️  NOTICE: Tool already exists (duplicate)")
            return None
        else:
            print(f"❌ FAIL: Unexpected status code {response.status_code}")
            return None
    except Exception as e:
        print(f"❌ ERROR: {e}")
        return None


def test_duplicate_submission(tool_url: str):
    """Test 2: Duplicate tool submission (should return 409 Conflict)."""
    print("\n🧪 TEST 2: Duplicate Tool Submission")
    
    payload = {
        "name": "GPT-4 Turbo Duplicate",
        "url": tool_url,
        "category": "chatbots",
        "description": "This is a duplicate submission",
        "submitted_by_email": "duplicate@example.com"
    }
    
    try:
        response = requests.post(DISCOVER_ENDPOINT, json=payload)
        print_response("🔁 Duplicate Submission", response)
        
        if response.status_code == 409:
            print("✅ PASS: Duplicate correctly detected")
        else:
            print(f"❌ FAIL: Expected 409, got {response.status_code}")
    except Exception as e:
        print(f"❌ ERROR: {e}")


def test_invalid_category():
    """Test 3: Invalid category (should return 422 Validation Error)."""
    print("\n🧪 TEST 3: Invalid Category")
    
    payload = {
        "name": "BadCategoryTool",
        "url": "https://example.com/tool",
        "category": "invalid_category",  # Invalid category
        "description": "Testing invalid category",
        "submitted_by_email": "test@example.com"
    }
    
    try:
        response = requests.post(DISCOVER_ENDPOINT, json=payload)
        print_response("❌ Invalid Category", response)
        
        if response.status_code == 422:
            print("✅ PASS: Invalid category correctly rejected")
        else:
            print(f"❌ FAIL: Expected 422, got {response.status_code}")
    except Exception as e:
        print(f"❌ ERROR: {e}")


def test_invalid_email():
    """Test 4: Invalid email format (should return 422 Validation Error)."""
    print("\n🧪 TEST 4: Invalid Email Format")
    
    payload = {
        "name": "BadEmailTool",
        "url": "https://example.com/tool2",
        "category": "productivity",
        "description": "Testing invalid email",
        "submitted_by_email": "not-an-email"  # Invalid email
    }
    
    try:
        response = requests.post(DISCOVER_ENDPOINT, json=payload)
        print_response("❌ Invalid Email", response)
        
        if response.status_code == 422:
            print("✅ PASS: Invalid email correctly rejected")
        else:
            print(f"❌ FAIL: Expected 422, got {response.status_code}")
    except Exception as e:
        print(f"❌ ERROR: {e}")


def test_social_media_url():
    """Test 5: Social media URL (should return 400 Bad Request)."""
    print("\n🧪 TEST 5: Social Media URL Rejection")
    
    payload = {
        "name": "RedditPostTool",
        "url": "https://reddit.com/r/MachineLearning/comments/abc123/cool-tool",
        "category": "research",
        "description": "Testing social media URL",
        "submitted_by_email": "test@example.com"
    }
    
    try:
        response = requests.post(DISCOVER_ENDPOINT, json=payload)
        print_response("❌ Social Media URL", response)
        
        if response.status_code == 400:
            print("✅ PASS: Social media URL correctly rejected")
        else:
            print(f"❌ FAIL: Expected 400, got {response.status_code}")
    except Exception as e:
        print(f"❌ ERROR: {e}")


def test_rate_limiting():
    """Test 6: Rate limiting (5 submissions per hour)."""
    print("\n🧪 TEST 6: Rate Limiting (6 rapid submissions)")
    
    for i in range(6):
        payload = {
            "name": f"RateLimitTest{i}",
            "url": f"https://example.com/rate-test-{i}",
            "category": "other",
            "description": f"Rate limit test #{i}",
            "submitted_by_email": "ratelimit@example.com"
        }
        
        try:
            response = requests.post(DISCOVER_ENDPOINT, json=payload)
            print(f"\nSubmission {i+1}/6: Status {response.status_code}")
            
            if i < 5:
                if response.status_code in [201, 400, 409]:
                    print(f"  ✅ Submission {i+1} accepted/processed")
            else:
                # 6th submission should be rate limited
                if response.status_code == 429:
                    print(f"  ✅ PASS: Rate limit enforced on submission {i+1}")
                    print_response("🚫 Rate Limited", response)
                else:
                    print(f"  ⚠️  Expected 429, got {response.status_code}")
        except Exception as e:
            print(f"  ❌ ERROR: {e}")


def test_api_health():
    """Test 7: API health check."""
    print("\n🧪 TEST 7: API Health Check")
    
    try:
        response = requests.get(f"{API_BASE_URL}/health")
        print_response("❤️  Health Check", response)
        
        if response.status_code == 200:
            print("✅ PASS: API is healthy")
        else:
            print(f"❌ FAIL: Unexpected status code {response.status_code}")
    except Exception as e:
        print(f"❌ ERROR: API may not be running - {e}")


def main():
    """Run all tests."""
    print("""
╔════════════════════════════════════════════════════════════════════════════╗
║                   AI WEEKLY - API SUBMISSION TEST SUITE                    ║
║                         Story 1.6: Backend API                             ║
╚════════════════════════════════════════════════════════════════════════════╝
""")
    
    print(f"API Base URL: {API_BASE_URL}")
    print(f"Endpoint: {DISCOVER_ENDPOINT}")
    
    # Run tests
    test_api_health()
    
    submitted_tool = test_successful_submission()
    
    if submitted_tool:
        test_duplicate_submission(submitted_tool.get("url", ""))
    
    test_invalid_category()
    test_invalid_email()
    test_social_media_url()
    test_rate_limiting()
    
    print("""
╔════════════════════════════════════════════════════════════════════════════╗
║                            TEST SUITE COMPLETE                             ║
╚════════════════════════════════════════════════════════════════════════════╝
""")


if __name__ == "__main__":
    main()
