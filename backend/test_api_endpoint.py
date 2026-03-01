"""
Quick test script for the test logs API endpoint.
Story 2.5: Test Log Storage & Retrieval

Run this after starting the FastAPI server to verify the endpoint works.
"""

import requests
import json
from utils.database import db

def test_api_endpoint():
    """Test the test logs API endpoint."""
    
    print("=" * 60)
    print("Testing Test Logs API Endpoint")
    print("=" * 60)
    
    # Step 1: Get a sample rating ID from the database
    print("\n1. Fetching sample rating from database...")
    try:
        response = db.client.table('ratings').select('id, rating, is_published').eq('is_published', True).limit(1).execute()
        
        if not response.data or len(response.data) == 0:
            print("❌ No published ratings found in database")
            print("   Run the migration and sample data scripts first!")
            return
        
        rating = response.data[0]
        rating_id = rating['id']
        print(f"✓ Found rating: {rating_id} (Rating: {rating['rating']})")
        
    except Exception as e:
        print(f"❌ Database error: {e}")
        return
    
    # Step 2: Test the API endpoint
    print(f"\n2. Testing API endpoint: GET /api/test-logs/{rating_id}")
    
    api_url = f"http://localhost:8000/api/test-logs/{rating_id}"
    
    try:
        api_response = requests.get(api_url, timeout=5)
        
        print(f"   Status Code: {api_response.status_code}")
        print(f"   Response Time: {api_response.elapsed.total_seconds() * 1000:.0f}ms")
        
        if api_response.status_code == 200:
            data = api_response.json()
            print("\n✓ API Response successful!")
            print(f"   Tool: {data['tool_name']}")
            print(f"   Category: {data['tool_category']}")
            print(f"   Rating: {data['rating']}")
            print(f"   Steps: {len(data['log_data']['steps'])}")
            print(f"   Observations: {len(data['log_data']['observations'])}")
            print(f"   Errors: {len(data['log_data']['errors'])}")
            print(f"   Screenshots: {len(data['screenshots'])}")
            
            # Check response time requirement (<500ms)
            response_time_ms = api_response.elapsed.total_seconds() * 1000
            if response_time_ms < 500:
                print(f"\n✓ Response time requirement met: {response_time_ms:.0f}ms < 500ms")
            else:
                print(f"\n⚠ Response time exceeded target: {response_time_ms:.0f}ms > 500ms")
            
            # Pretty print a sample of the JSON response
            print("\n3. Sample JSON Response (first step):")
            print(json.dumps({
                "tool_name": data['tool_name'],
                "rating": data['rating'],
                "first_step": data['log_data']['steps'][0] if data['log_data']['steps'] else None
            }, indent=2))
            
            # Generate test log URL
            print("\n4. Test Log Page URL:")
            print(f"   http://localhost:8080/test-log.html?rating_id={rating_id}")
            print(f"   (Run: cd frontend/public && python3 -m http.server 8080)")
            
        else:
            print(f"\n❌ API Error: {api_response.status_code}")
            print(f"   {api_response.text}")
            
    except requests.exceptions.ConnectionError:
        print("\n❌ Connection Error: Could not connect to API")
        print("   Make sure the FastAPI server is running:")
        print("   cd backend && python -m api.main")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
    
    print("\n" + "=" * 60)
    print("Test Complete")
    print("=" * 60)


if __name__ == "__main__":
    test_api_endpoint()
