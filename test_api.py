"""Simple API test script to verify the development server is working."""

import requests
import json
from datetime import datetime
import time

BASE_URL = "http://localhost:5000"

def test_health():
    """Test health check endpoint."""
    print("Testing health check...")
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}\n")
    return response.status_code == 200

def test_dashboard(team_id):
    """Test dashboard endpoint."""
    print("Testing dashboard...")
    
    response = requests.get(f"{BASE_URL}/api/dashboard/{team_id}")
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Dashboard data:")
    print(f"  - Team average: {data['data']['today_stats']['average_emoji']} ({data['data']['today_stats']['average_numeric']})")
    print(f"  - Total submissions: {data['data']['today_stats']['total_submissions']}")
    print(f"  - Total team members: {data['data']['today_stats']['total_team_members']}")
    print(f"  - Team members with moods: {len(data['data']['team_members'])}")
    print(f"  - Active alerts: {len(data['data']['active_alerts'])}\n")
    return response.status_code == 200

def test_alerts(team_id):
    """Test alerts endpoint."""
    print("Testing alerts...")
    
    response = requests.get(f"{BASE_URL}/api/alerts/{team_id}")
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Active alerts: {len(data['data']['alerts'])}\n")
    return response.status_code == 200

if __name__ == "__main__":
    print("=" * 60)
    print("Team Mood Management API - Development Server Test")
    print("=" * 60 + "\n")
    
    try:
        # Give the server a moment to start
        time.sleep(1)
        
        results = []
        results.append(("Health Check", test_health()))
        results.append(("Dashboard", test_dashboard("team-1")))
        results.append(("Alerts", test_alerts("team-1")))
        
        print("=" * 60)
        print("Test Results:")
        for test_name, passed in results:
            status = "✓ PASS" if passed else "✗ FAIL"
            print(f"  {status}: {test_name}")
        print("=" * 60)
        
    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()
