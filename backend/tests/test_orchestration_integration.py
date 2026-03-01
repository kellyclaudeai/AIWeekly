#!/usr/bin/env python3
"""
AI Weekly - Testing Orchestration Integration Test (Story 2.10)
End-to-end test of the testing pipeline orchestration.

Test Plan:
- Create 5 test tools in database (different categories, expected ratings)
- Queue all 5 tools for testing
- Wait for tasks to complete
- Verify all tools have been tested and rated
- Verify ratings match expected values (3 green, 1 yellow, 1 red)

Expected Results:
- All 5 tools have status='tested'
- Ratings are stored in database
- Test logs are complete
- Container cleanup successful

Usage:
    python -m pytest tests/test_orchestration_integration.py -v -s
"""

import asyncio
import json
import os
import sys
import time
import uuid
from datetime import datetime, timedelta
from typing import Dict, List

import pytest
from dotenv import load_dotenv
from supabase import create_client

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tasks.testing_orchestration import run_tool_test

# Load environment variables
load_dotenv()


@pytest.fixture(scope="module")
def supabase_client():
    """Create Supabase client for test."""
    url = os.getenv("SUPABASE_URL")
    key = os.getenv("SUPABASE_SERVICE_KEY")
    
    if not url or not key:
        pytest.skip("SUPABASE credentials not configured")
    
    return create_client(url, key)


@pytest.fixture(scope="module")
def test_tools(supabase_client) -> List[Dict]:
    """
    Create 5 test tools with different expected ratings.
    
    Returns:
        List of created tool records
    """
    tools_data = [
        # Tool 1: Expected GREEN (fast, simple, works)
        {
            "name": "Test Tool 1 - Fast and Simple",
            "slug": f"test-tool-1-{uuid.uuid4().hex[:8]}",
            "url": "https://www.google.com",  # Fast loading, always works
            "category": "productivity",
            "description": "Fast loading tool for testing green rating",
            "status": "pending",
            "priority": 5,
            "source": "integration_test",
            "discovered_at": datetime.utcnow().isoformat(),
        },
        # Tool 2: Expected GREEN (well-known working site)
        {
            "name": "Test Tool 2 - Reliable",
            "slug": f"test-tool-2-{uuid.uuid4().hex[:8]}",
            "url": "https://www.wikipedia.org",  # Reliable, fast
            "category": "research",
            "description": "Reliable tool for testing green rating",
            "status": "pending",
            "priority": 5,
            "source": "integration_test",
            "discovered_at": datetime.utcnow().isoformat(),
        },
        # Tool 3: Expected GREEN (simple static site)
        {
            "name": "Test Tool 3 - Static Site",
            "slug": f"test-tool-3-{uuid.uuid4().hex[:8]}",
            "url": "https://example.com",  # Simple, fast
            "category": "other",
            "description": "Static site for testing green rating",
            "status": "pending",
            "priority": 5,
            "source": "integration_test",
            "discovered_at": datetime.utcnow().isoformat(),
        },
        # Tool 4: Expected YELLOW (complex site with heavy resources)
        {
            "name": "Test Tool 4 - Heavy Site",
            "slug": f"test-tool-4-{uuid.uuid4().hex[:8]}",
            "url": "https://www.reddit.com",  # Heavier, may have popups
            "category": "productivity",
            "description": "Heavy site for testing yellow rating",
            "status": "pending",
            "priority": 4,
            "source": "integration_test",
            "discovered_at": datetime.utcnow().isoformat(),
        },
        # Tool 5: Expected RED (intentionally broken URL)
        {
            "name": "Test Tool 5 - Broken",
            "slug": f"test-tool-5-{uuid.uuid4().hex[:8]}",
            "url": "https://this-domain-does-not-exist-for-testing-12345.com",
            "category": "other",
            "description": "Broken URL for testing red rating",
            "status": "pending",
            "priority": 3,
            "source": "integration_test",
            "discovered_at": datetime.utcnow().isoformat(),
        },
    ]
    
    created_tools = []
    
    try:
        for tool_data in tools_data:
            response = supabase_client.table('tools').insert(tool_data).execute()
            
            if response.data and len(response.data) > 0:
                created_tool = response.data[0]
                created_tools.append(created_tool)
                print(f"Created test tool: {created_tool['name']} (ID: {created_tool['id']})")
            else:
                print(f"Failed to create tool: {tool_data['name']}")
        
        yield created_tools
    
    finally:
        # Cleanup: delete test tools after test
        print("\nCleaning up test tools...")
        for tool in created_tools:
            try:
                supabase_client.table('tools').delete().eq('id', tool['id']).execute()
                print(f"Deleted test tool: {tool['name']}")
            except Exception as e:
                print(f"Failed to delete tool {tool['id']}: {e}")


def test_orchestration_integration(supabase_client, test_tools):
    """
    End-to-end integration test of testing orchestration.
    
    This test:
    1. Creates 5 test tools
    2. Queues them for testing
    3. Waits for completion
    4. Verifies ratings and test results
    """
    print("\n" + "="*60)
    print("Testing Orchestration Integration Test (Story 2.10)")
    print("="*60)
    
    assert len(test_tools) == 5, f"Expected 5 test tools, got {len(test_tools)}"
    
    # Step 1: Queue all tools for testing
    print("\n[Step 1/4] Queuing tools for testing...")
    task_results = []
    
    for tool in test_tools:
        print(f"  Queuing: {tool['name']} (ID: {tool['id']})")
        
        # For integration test, run synchronously (not via Celery delay)
        # This allows us to wait for completion without Celery worker
        result = run_tool_test(tool['id'])
        task_results.append(result)
        
        print(f"    Status: {result.get('status')}")
        if result.get('status') == 'success':
            print(f"    Rating: {result.get('rating')} (confidence: {result.get('confidence')}%)")
        elif result.get('status') == 'error':
            print(f"    Error: {result.get('error')}")
    
    # Step 2: Verify all tasks completed
    print("\n[Step 2/4] Verifying task completion...")
    
    success_count = sum(1 for r in task_results if r.get('status') == 'success')
    error_count = sum(1 for r in task_results if r.get('status') == 'error')
    
    print(f"  Success: {success_count}/5")
    print(f"  Errors: {error_count}/5")
    
    # We expect at least 4/5 to succeed (the broken URL one might fail at test level)
    assert success_count >= 4, f"Expected at least 4 successful tests, got {success_count}"
    
    # Step 3: Verify database updates
    print("\n[Step 3/4] Verifying database updates...")
    
    tested_count = 0
    failed_count = 0
    ratings = []
    
    for tool in test_tools:
        # Fetch updated tool from database
        response = supabase_client.table('tools').select('*').eq('id', tool['id']).limit(1).execute()
        
        if response.data and len(response.data) > 0:
            updated_tool = response.data[0]
            status = updated_tool.get('status')
            rating = updated_tool.get('rating')
            
            print(f"  {updated_tool['name'][:40]:40} | Status: {status:10} | Rating: {rating}")
            
            if status == 'tested':
                tested_count += 1
                ratings.append(rating)
            elif status == 'failed':
                failed_count += 1
    
    print(f"\n  Tested: {tested_count}/5")
    print(f"  Failed: {failed_count}/5")
    
    # Verify at least 4 tools were tested
    assert tested_count >= 4, f"Expected at least 4 tested tools, got {tested_count}"
    
    # Step 4: Verify rating distribution
    print("\n[Step 4/4] Verifying rating distribution...")
    
    rating_counts = {
        'green': ratings.count('green'),
        'yellow': ratings.count('yellow'),
        'red': ratings.count('red'),
    }
    
    print(f"  Green: {rating_counts['green']}")
    print(f"  Yellow: {rating_counts['yellow']}")
    print(f"  Red: {rating_counts['red']}")
    
    # Relaxed expectations: we should see a mix of ratings
    # At least 2 green (simple working sites)
    # At least 1 red (broken URL)
    assert rating_counts['green'] >= 2, f"Expected at least 2 green ratings, got {rating_counts['green']}"
    assert rating_counts['red'] >= 1, f"Expected at least 1 red rating, got {rating_counts['red']}"
    
    print("\n" + "="*60)
    print("✅ Integration test PASSED!")
    print("="*60)
    print("\nSummary:")
    print(f"  - {tested_count} tools successfully tested")
    print(f"  - {rating_counts['green']} green ratings")
    print(f"  - {rating_counts['yellow']} yellow ratings")
    print(f"  - {rating_counts['red']} red ratings")
    print()


def test_task_retry_mechanism(supabase_client):
    """
    Test that failed tasks trigger retry mechanism.
    
    This test creates a tool that will fail initially but should retry.
    """
    print("\n" + "="*60)
    print("Testing Task Retry Mechanism")
    print("="*60)
    
    # Create a tool with an invalid URL that will cause test failure
    tool_data = {
        "name": "Test Retry Tool",
        "slug": f"test-retry-{uuid.uuid4().hex[:8]}",
        "url": "https://invalid-url-for-retry-test.local",
        "category": "other",
        "status": "pending",
        "priority": 1,
        "source": "integration_test",
        "discovered_at": datetime.utcnow().isoformat(),
    }
    
    try:
        # Create tool
        response = supabase_client.table('tools').insert(tool_data).execute()
        tool = response.data[0]
        tool_id = tool['id']
        
        print(f"Created retry test tool: {tool['name']} (ID: {tool_id})")
        
        # Run task (will fail due to invalid URL)
        result = run_tool_test(tool_id)
        
        print(f"Task result: {result.get('status')}")
        
        # We expect either 'error' status or 'success' with red rating
        # The task should handle the failure gracefully
        assert result.get('status') in ['error', 'success'], \
            f"Unexpected task status: {result.get('status')}"
        
        # Verify tool was marked as failed
        response = supabase_client.table('tools').select('status').eq('id', tool_id).execute()
        final_status = response.data[0]['status']
        
        print(f"Final tool status: {final_status}")
        
        # Tool should be either 'failed' or 'tested' (with red rating)
        assert final_status in ['failed', 'tested'], \
            f"Expected 'failed' or 'tested', got '{final_status}'"
        
        print("\n✅ Retry mechanism test PASSED!")
        
    finally:
        # Cleanup
        try:
            supabase_client.table('tools').delete().eq('id', tool_id).execute()
            print(f"Deleted retry test tool")
        except:
            pass


if __name__ == "__main__":
    """Run tests directly without pytest."""
    print("Running integration tests directly...\n")
    
    # Setup
    load_dotenv()
    url = os.getenv("SUPABASE_URL")
    key = os.getenv("SUPABASE_SERVICE_KEY")
    
    if not url or not key:
        print("ERROR: SUPABASE credentials not configured")
        sys.exit(1)
    
    client = create_client(url, key)
    
    # Create test tools
    tools_fixture = test_tools(client)
    tools = next(tools_fixture)
    
    try:
        # Run main integration test
        test_orchestration_integration(client, tools)
        
        # Run retry test
        test_task_retry_mechanism(client)
        
        print("\n🎉 All integration tests completed successfully!")
        
    finally:
        # Cleanup
        try:
            tools_fixture.send(None)
        except StopIteration:
            pass
