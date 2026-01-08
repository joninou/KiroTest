# Team Mood Management API - Documentation

## Overview

The Team Mood Management API is a Flask-based REST API for managing team mood check-ins, calculating team mood statistics, and triggering alerts when team morale drops below acceptable levels.

**Server Status**: ✅ Running on `http://localhost:5000`

## Quick Start

### Starting the Development Server

```bash
python -m src.server
```

The server will start on `http://localhost:5000` with debug mode enabled.

### Health Check

```bash
curl http://localhost:5000/health
```

Response:
```json
{
  "status": "healthy",
  "service": "Team Mood Management API"
}
```

## API Endpoints

### 1. Mood Check-In Endpoints

#### Submit or Update Mood Check-In

**Endpoint**: `POST /api/mood/checkin`

**Description**: Submit a new mood check-in or update an existing one for a team member.

**Request Body**:
```json
{
  "team_member_id": "member-uuid",
  "emoji": "😄",
  "timestamp": "2024-01-15T10:30:00"
}
```

**Valid Emojis**:
- `😢` - Very sad (1)
- `😕` - Sad (2)
- `😐` - Neutral (3)
- `🙂` - Happy (4)
- `😄` - Very happy (5)

**Response** (201 Created):
```json
{
  "success": true,
  "data": {
    "id": "checkin-uuid",
    "team_member_id": "member-uuid",
    "emoji": "😄",
    "numeric_value": 5,
    "timestamp": "2024-01-15T10:30:00",
    "created_at": "2024-01-15T10:30:00",
    "updated_at": "2024-01-15T10:30:00"
  }
}
```

**Error Response** (400 Bad Request):
```json
{
  "success": false,
  "error": "Team member not found: member-uuid"
}
```

---

#### Get Today's Check-In

**Endpoint**: `GET /api/mood/today/<team_member_id>`

**Description**: Retrieve today's mood check-in for a specific team member.

**Response** (200 OK):
```json
{
  "success": true,
  "data": {
    "id": "checkin-uuid",
    "team_member_id": "member-uuid",
    "emoji": "😄",
    "numeric_value": 5,
    "timestamp": "2024-01-15T10:30:00",
    "created_at": "2024-01-15T10:30:00",
    "updated_at": "2024-01-15T10:30:00"
  }
}
```

**Error Response** (404 Not Found):
```json
{
  "success": false,
  "error": "No mood check-in found for team member member-uuid on 2024-01-15"
}
```

---

### 2. Dashboard Endpoints

#### Get Dashboard Data

**Endpoint**: `GET /api/dashboard/<team_id>`

**Description**: Get aggregated dashboard data for a team, including today's mood stats, individual member moods, active alerts, and 7-day trend.

**Query Parameters**:
- `date` (optional): Date in ISO format (defaults to today). Example: `?date=2024-01-15`

**Response** (200 OK):
```json
{
  "success": true,
  "data": {
    "today_stats": {
      "team_id": "team-1",
      "date": "2024-01-15",
      "average_numeric": 3.5,
      "average_emoji": "🙂",
      "total_submissions": 8,
      "total_team_members": 10,
      "missing_submissions": 2,
      "below_threshold_count": 1
    },
    "team_members": [
      {
        "team_member_id": "member-1",
        "name": "Alice",
        "today_mood": "😄",
        "numeric_value": 5,
        "submitted_at": "2024-01-15T09:00:00",
        "consecutive_low_days": 0
      }
    ],
    "active_alerts": [
      {
        "id": "alert-uuid",
        "team_id": "team-1",
        "triggered_at": "2024-01-15T10:00:00",
        "current_average": 2.5,
        "below_threshold_count": 3,
        "status": "active",
        "cleared_at": null
      }
    ],
    "seven_day_trend": [
      {
        "date": "2024-01-15",
        "average_numeric": 3.5,
        "average_emoji": "🙂",
        "submission_count": 8
      }
    ]
  }
}
```

---

#### Get Historical Data

**Endpoint**: `GET /api/dashboard/<team_id>/history`

**Description**: Get historical mood data for a team over a date range, including daily averages and member trends.

**Query Parameters** (Required):
- `start_date`: Start date in ISO format. Example: `?start_date=2024-01-08`
- `end_date`: End date in ISO format. Example: `&end_date=2024-01-15`

**Response** (200 OK):
```json
{
  "success": true,
  "data": {
    "date_range": {
      "start": "2024-01-08",
      "end": "2024-01-15"
    },
    "daily_averages": [
      {
        "date": "2024-01-08",
        "average_numeric": 3.2,
        "average_emoji": "😐",
        "submission_count": 7
      }
    ],
    "member_trends": [
      {
        "team_member_id": "member-1",
        "name": "Alice",
        "average_for_period": 3.8,
        "trend": "improving",
        "mood_history": [
          {
            "id": "checkin-uuid",
            "team_member_id": "member-1",
            "emoji": "😢",
            "numeric_value": 1,
            "timestamp": "2024-01-08T09:00:00",
            "created_at": "2024-01-08T09:00:00",
            "updated_at": "2024-01-08T09:00:00"
          }
        ]
      }
    ]
  }
}
```

**Trend Values**:
- `"improving"` - Mood is getting better
- `"declining"` - Mood is getting worse
- `"stable"` - Mood is relatively stable

---

### 3. Alert Endpoints

#### Get Active Alerts

**Endpoint**: `GET /api/alerts/<team_id>`

**Description**: Get all active (non-cleared) alerts for a team.

**Response** (200 OK):
```json
{
  "success": true,
  "data": {
    "team_id": "team-1",
    "alerts": [
      {
        "id": "alert-uuid",
        "team_id": "team-1",
        "triggered_at": "2024-01-15T10:00:00",
        "current_average": 2.5,
        "below_threshold_count": 3,
        "status": "active",
        "cleared_at": null
      }
    ]
  }
}
```

**Alert Threshold**: Team mood average < 3.0 (below neutral)

---

## Example Usage

### Complete Workflow

```bash
# 1. Check server health
curl http://localhost:5000/health

# 2. Get dashboard for team
curl http://localhost:5000/api/dashboard/team-1

# 3. Get historical data for past week
curl "http://localhost:5000/api/dashboard/team-1/history?start_date=2024-01-08&end_date=2024-01-15"

# 4. Get active alerts
curl http://localhost:5000/api/alerts/team-1
```

### Python Example

```python
import requests
from datetime import datetime

BASE_URL = "http://localhost:5000"

# Submit a mood check-in
response = requests.post(
    f"{BASE_URL}/api/mood/checkin",
    json={
        "team_member_id": "member-123",
        "emoji": "😄",
        "timestamp": datetime.now().isoformat()
    }
)
print(response.json())

# Get dashboard data
response = requests.get(f"{BASE_URL}/api/dashboard/team-1")
dashboard = response.json()
print(f"Team average: {dashboard['data']['today_stats']['average_emoji']}")
```

---

## Error Handling

All error responses follow this format:

```json
{
  "success": false,
  "error": "Error message describing what went wrong"
}
```

**Common HTTP Status Codes**:
- `200 OK` - Request successful
- `201 Created` - Resource created successfully
- `400 Bad Request` - Invalid request parameters
- `404 Not Found` - Resource not found
- `500 Internal Server Error` - Server error

---

## Data Models

### Mood Enum

| Emoji | Name | Numeric Value |
|-------|------|---------------|
| 😢 | Very Sad | 1 |
| 😕 | Sad | 2 |
| 😐 | Neutral | 3 |
| 🙂 | Happy | 4 |
| 😄 | Very Happy | 5 |

### Alert Status

- `"active"` - Alert is currently active
- `"cleared"` - Alert has been cleared

---

## Testing

Run the API test suite:

```bash
python test_api.py
```

This will test:
- Health check endpoint
- Dashboard endpoint
- Alerts endpoint

---

## Architecture

The API is built with:
- **Framework**: Flask 3.0+
- **CORS**: Flask-CORS for cross-origin requests
- **Backend**: Python 3.14+
- **Testing**: Pytest with Hypothesis for property-based testing

### Component Structure

```
src/
├── app.py                    # Application wiring and dependency injection
├── server.py                 # Flask development server
├── models/                   # Data models
│   ├── mood.py
│   ├── mood_checkin.py
│   ├── team_member.py
│   └── alert.py
├── services/                 # Business logic
│   ├── mood_converter.py
│   ├── team_mood_calculator.py
│   ├── alert_manager.py
│   └── dashboard_service.py
├── handlers/                 # API request handlers
│   ├── mood_checkin_handler.py
│   ├── dashboard_handler.py
│   ├── alert_handler.py
│   └── request_response_models.py
└── storage/                  # Data persistence
    ├── mood_checkin_store.py
    ├── team_member_store.py
    └── alert_store.py
```

---

## Development

### Running Tests

```bash
# Run all tests
python -m pytest tests/ -v

# Run specific test file
python -m pytest tests/test_mood_converter.py -v

# Run with coverage
python -m pytest tests/ --cov=src
```

### Code Quality

```bash
# Format code
black src/ tests/

# Lint code
pylint src/

# Type checking
mypy src/
```

---

## Notes

- The API uses in-memory storage for development. For production, integrate a database.
- All timestamps are in ISO 8601 format with UTC timezone.
- The alert threshold is fixed at 3.0 (below neutral mood).
- Team members must be created before submitting mood check-ins.
- Daily check-ins are unique per team member per day (updates replace previous submissions).

---

## Support

For issues or questions, refer to the specification documents:
- Requirements: `.kiro/specs/team-mood-management/requirements.md`
- Design: `.kiro/specs/team-mood-management/design.md`
- Tasks: `.kiro/specs/team-mood-management/tasks.md`
