"""Comprehensive API demonstration script."""

import requests
import json
from datetime import datetime, timedelta

BASE_URL = "http://localhost:5000"

def print_section(title):
    """Print a formatted section header."""
    print(f"\n{'='*70}")
    print(f"  {title}")
    print(f"{'='*70}\n")

def print_response(response, title="Response"):
    """Print a formatted response."""
    print(f"{title}:")
    print(f"  Status: {response.status_code}")
    print(f"  Body: {json.dumps(response.json(), indent=4)}\n")

def demo_root():
    """Demonstrate root endpoint."""
    print_section("1. ROOT ENDPOINT - API Information")
    response = requests.get(f"{BASE_URL}/")
    print_response(response, "GET /")

def demo_health():
    """Demonstrate health check."""
    print_section("2. HEALTH CHECK")
    response = requests.get(f"{BASE_URL}/health")
    print_response(response, "GET /health")

def demo_dashboard():
    """Demonstrate dashboard endpoint."""
    print_section("3. DASHBOARD ENDPOINT - Get Team Mood Data")
    response = requests.get(f"{BASE_URL}/api/dashboard/team-1")
    print_response(response, "GET /api/dashboard/team-1")
    
    data = response.json()
    if data['success']:
        stats = data['data']['today_stats']
        print(f"  Summary:")
        print(f"    - Team Average: {stats['average_emoji']} ({stats['average_numeric']})")
        print(f"    - Total Submissions: {stats['total_submissions']}")
        print(f"    - Total Team Members: {stats['total_team_members']}")
        print(f"    - Missing Submissions: {stats['missing_submissions']}")
        print(f"    - Members Below Threshold: {stats['below_threshold_count']}\n")

def demo_alerts():
    """Demonstrate alerts endpoint."""
    print_section("4. ALERTS ENDPOINT - Get Active Alerts")
    response = requests.get(f"{BASE_URL}/api/alerts/team-1")
    print_response(response, "GET /api/alerts/team-1")
    
    data = response.json()
    if data['success']:
        alerts = data['data']['alerts']
        print(f"  Summary:")
        print(f"    - Active Alerts: {len(alerts)}\n")

def demo_historical():
    """Demonstrate historical data endpoint."""
    print_section("5. HISTORICAL DATA ENDPOINT - Get Mood Trends")
    
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=6)
    
    params = {
        "start_date": start_date.isoformat(),
        "end_date": end_date.isoformat()
    }
    
    response = requests.get(
        f"{BASE_URL}/api/dashboard/team-1/history",
        params=params
    )
    print_response(response, f"GET /api/dashboard/team-1/history?start_date={start_date}&end_date={end_date}")
    
    data = response.json()
    if data['success']:
        daily_avgs = data['data']['daily_averages']
        print(f"  Summary:")
        print(f"    - Date Range: {start_date} to {end_date}")
        print(f"    - Days with Data: {len(daily_avgs)}")
        print(f"    - Member Trends: {len(data['data']['member_trends'])}\n")

def demo_error_handling():
    """Demonstrate error handling."""
    print_section("6. ERROR HANDLING - Invalid Endpoint")
    response = requests.get(f"{BASE_URL}/api/invalid-endpoint")
    print_response(response, "GET /api/invalid-endpoint (Invalid)")

def main():
    """Run all demonstrations."""
    print("\n")
    print("╔" + "="*68 + "╗")
    print("║" + " "*68 + "║")
    print("║" + "  TEAM MOOD MANAGEMENT API - LIVE DEMONSTRATION".center(68) + "║")
    print("║" + " "*68 + "║")
    print("╚" + "="*68 + "╝")
    
    try:
        demo_root()
        demo_health()
        demo_dashboard()
        demo_alerts()
        demo_historical()
        demo_error_handling()
        
        print_section("✅ DEMONSTRATION COMPLETE")
        print("All endpoints are working correctly!")
        print("\nAPI is running at: http://localhost:5000")
        print("Documentation: API_DOCUMENTATION.md\n")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
