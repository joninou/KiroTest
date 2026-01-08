"""Flask development server for Team Mood Management API."""

from datetime import datetime
from flask import Flask, request, jsonify
from flask_cors import CORS

from src.app import get_app
from src.handlers.request_response_models import (
    SubmitMoodRequest,
    DashboardRequest,
    HistoricalDataRequest,
    AlertsRequest,
)


def create_app():
    """Create and configure the Flask application.

    Returns:
        Flask application instance
    """
    flask_app = Flask(__name__)
    CORS(flask_app)

    # Get the application instance
    app = get_app()

    # ========================================================================
    # Team Member Management Endpoints
    # ========================================================================

    @flask_app.route("/api/team-members", methods=["POST"])
    def create_team_member():
        """Create a new team member.

        Request body:
        {
            "team_id": "team-1",
            "user_id": "user-1",
            "name": "Alice",
            "email": "alice@example.com"
        }

        Returns:
            JSON response with team member data
        """
        try:
            data = request.get_json()

            # Create team member
            member = app.get_team_member_store().add_team_member(
                team_id=data.get("team_id"),
                user_id=data.get("user_id"),
                name=data.get("name"),
                email=data.get("email")
            )

            return jsonify({
                "success": True,
                "data": {
                    "id": member.id,
                    "team_id": member.team_id,
                    "user_id": member.user_id,
                    "name": member.name,
                    "email": member.email,
                    "is_active": member.is_active,
                    "joined_at": member.joined_at.isoformat()
                }
            }), 201

        except ValueError as e:
            return jsonify({"success": False, "error": str(e)}), 400
        except Exception as e:
            return jsonify({"success": False, "error": str(e)}), 500

    @flask_app.route("/api/team-members/<team_id>", methods=["GET"])
    def get_team_members(team_id):
        """Get all team members for a team.

        Returns:
            JSON response with list of team members
        """
        try:
            members = app.get_team_member_store().get_active_team_members(team_id)

            return jsonify({
                "success": True,
                "data": {
                    "team_id": team_id,
                    "members": [
                        {
                            "id": m.id,
                            "name": m.name,
                            "email": m.email,
                            "is_active": m.is_active
                        }
                        for m in members
                    ]
                }
            }), 200

        except Exception as e:
            return jsonify({"success": False, "error": str(e)}), 500

    # ========================================================================
    # Admin Endpoints (for setup and testing)
    # ========================================================================

    @flask_app.route("/api/admin/team-members", methods=["POST"])
    def admin_create_team_member():
        """Create a new team member (admin endpoint).

        Request body:
        {
            "team_id": "team-1",
            "user_id": "user-1",
            "name": "Alice",
            "email": "alice@example.com"
        }

        Returns:
            JSON response with team member data
        """
        try:
            data = request.get_json()

            member = app.get_team_member_store().add_team_member(
                team_id=data.get("team_id"),
                user_id=data.get("user_id"),
                name=data.get("name"),
                email=data.get("email")
            )

            return jsonify({
                "success": True,
                "data": {
                    "id": member.id,
                    "team_id": member.team_id,
                    "user_id": member.user_id,
                    "name": member.name,
                    "email": member.email,
                    "is_active": member.is_active,
                }
            }), 201

        except ValueError as e:
            return jsonify({"success": False, "error": str(e)}), 400
        except Exception as e:
            return jsonify({"success": False, "error": str(e)}), 500

    @flask_app.route("/api/admin/team-members/<team_id>", methods=["GET"])
    def admin_get_team_members(team_id):
        """Get all team members for a team (admin endpoint).

        Returns:
            JSON response with list of team members
        """
        try:
            members = app.get_team_member_store().get_active_team_members(team_id)

            return jsonify({
                "success": True,
                "data": {
                    "team_id": team_id,
                    "members": [
                        {
                            "id": m.id,
                            "name": m.name,
                            "email": m.email,
                            "is_active": m.is_active,
                        }
                        for m in members
                    ]
                }
            }), 200

        except Exception as e:
            return jsonify({"success": False, "error": str(e)}), 500

    # ========================================================================
    # Mood Check-In Endpoints
    # ========================================================================

    @flask_app.route("/api/mood/checkin", methods=["POST"])
    def submit_mood_checkin():
        """Submit or update a mood check-in.

        Request body:
        {
            "team_member_id": "member-id",
            "emoji": "😄",
            "timestamp": "2024-01-15T10:30:00"
        }

        Returns:
            JSON response with check-in data
        """
        try:
            data = request.get_json()

            # Create request object
            checkin_request = SubmitMoodRequest(
                team_member_id=data.get("team_member_id"),
                emoji=data.get("emoji"),
                timestamp=data.get("timestamp", datetime.now().isoformat()),
            )

            # Submit mood
            response = app.get_mood_checkin_handler().submit_mood_checkin(checkin_request)

            return jsonify(
                {
                    "success": True,
                    "data": {
                        "id": response.id,
                        "team_member_id": response.team_member_id,
                        "emoji": response.emoji,
                        "numeric_value": response.numeric_value,
                        "timestamp": response.timestamp,
                        "created_at": response.created_at,
                        "updated_at": response.updated_at,
                    },
                }
            ), 201

        except ValueError as e:
            return jsonify({"success": False, "error": str(e)}), 400
        except Exception as e:
            return jsonify({"success": False, "error": str(e)}), 500

    @flask_app.route("/api/mood/today/<team_member_id>", methods=["GET"])
    def get_today_checkin(team_member_id):
        """Get today's check-in for a team member.

        Returns:
            JSON response with check-in data
        """
        try:
            response = app.get_mood_checkin_handler().get_today_checkin(team_member_id)

            return jsonify(
                {
                    "success": True,
                    "data": {
                        "id": response.id,
                        "team_member_id": response.team_member_id,
                        "emoji": response.emoji,
                        "numeric_value": response.numeric_value,
                        "timestamp": response.timestamp,
                        "created_at": response.created_at,
                        "updated_at": response.updated_at,
                    },
                }
            ), 200

        except ValueError as e:
            return jsonify({"success": False, "error": str(e)}), 404
        except Exception as e:
            return jsonify({"success": False, "error": str(e)}), 500

    # ========================================================================
    # Dashboard Endpoints
    # ========================================================================

    @flask_app.route("/api/dashboard/<team_id>", methods=["GET"])
    def get_dashboard(team_id):
        """Get dashboard data for a team.

        Query parameters:
        - date: Optional date in ISO format (defaults to today)

        Returns:
            JSON response with dashboard data
        """
        try:
            date_param = request.args.get("date")

            dashboard_request = DashboardRequest(team_id=team_id, date=date_param)
            response = app.get_dashboard_handler().get_dashboard_data(dashboard_request)

            return jsonify(
                {
                    "success": True,
                    "data": {
                        "today_stats": {
                            "team_id": response.today_stats.team_id,
                            "date": response.today_stats.date,
                            "average_numeric": response.today_stats.average_numeric,
                            "average_emoji": response.today_stats.average_emoji,
                            "total_submissions": response.today_stats.total_submissions,
                            "total_team_members": response.today_stats.total_team_members,
                            "missing_submissions": response.today_stats.missing_submissions,
                            "below_threshold_count": response.today_stats.below_threshold_count,
                        },
                        "team_members": [
                            {
                                "team_member_id": tm.team_member_id,
                                "name": tm.name,
                                "today_mood": tm.today_mood,
                                "numeric_value": tm.numeric_value,
                                "submitted_at": tm.submitted_at,
                                "consecutive_low_days": tm.consecutive_low_days,
                            }
                            for tm in response.team_members
                        ],
                        "active_alerts": [
                            {
                                "id": alert.id,
                                "team_id": alert.team_id,
                                "triggered_at": alert.triggered_at,
                                "current_average": alert.current_average,
                                "below_threshold_count": alert.below_threshold_count,
                                "status": alert.status,
                                "cleared_at": alert.cleared_at,
                            }
                            for alert in response.active_alerts
                        ],
                        "seven_day_trend": [
                            {
                                "date": trend.date,
                                "average_numeric": trend.average_numeric,
                                "average_emoji": trend.average_emoji,
                                "submission_count": trend.submission_count,
                            }
                            for trend in response.seven_day_trend
                        ],
                    },
                }
            ), 200

        except ValueError as e:
            return jsonify({"success": False, "error": str(e)}), 400
        except Exception as e:
            return jsonify({"success": False, "error": str(e)}), 500

    @flask_app.route("/api/dashboard/<team_id>/history", methods=["GET"])
    def get_historical_data(team_id):
        """Get historical mood data for a team.

        Query parameters:
        - start_date: Start date in ISO format (required)
        - end_date: End date in ISO format (required)

        Returns:
            JSON response with historical data
        """
        try:
            start_date = request.args.get("start_date")
            end_date = request.args.get("end_date")

            if not start_date or not end_date:
                return (
                    jsonify(
                        {
                            "success": False,
                            "error": "start_date and end_date query parameters are required",
                        }
                    ),
                    400,
                )

            historical_request = HistoricalDataRequest(
                team_id=team_id, start_date=start_date, end_date=end_date
            )
            response = app.get_dashboard_handler().get_historical_data(historical_request)

            return jsonify(
                {
                    "success": True,
                    "data": {
                        "date_range": {
                            "start": response.date_range["start"],
                            "end": response.date_range["end"],
                        },
                        "daily_averages": [
                            {
                                "date": avg.date,
                                "average_numeric": avg.average_numeric,
                                "average_emoji": avg.average_emoji,
                                "submission_count": avg.submission_count,
                            }
                            for avg in response.daily_averages
                        ],
                        "member_trends": [
                            {
                                "team_member_id": trend.team_member_id,
                                "name": trend.name,
                                "average_for_period": trend.average_for_period,
                                "trend": trend.trend,
                                "mood_history": [
                                    {
                                        "id": mood.id,
                                        "team_member_id": mood.team_member_id,
                                        "emoji": mood.emoji,
                                        "numeric_value": mood.numeric_value,
                                        "timestamp": mood.timestamp,
                                        "created_at": mood.created_at,
                                        "updated_at": mood.updated_at,
                                    }
                                    for mood in trend.mood_history
                                ],
                            }
                            for trend in response.member_trends
                        ],
                    },
                }
            ), 200

        except ValueError as e:
            return jsonify({"success": False, "error": str(e)}), 400
        except Exception as e:
            return jsonify({"success": False, "error": str(e)}), 500

    # ========================================================================
    # Alert Endpoints
    # ========================================================================

    @flask_app.route("/api/alerts/<team_id>", methods=["GET"])
    def get_alerts(team_id):
        """Get active alerts for a team.

        Returns:
            JSON response with list of active alerts
        """
        try:
            alerts_request = AlertsRequest(team_id=team_id)
            response = app.get_alert_handler().get_active_alerts(alerts_request)

            return jsonify(
                {
                    "success": True,
                    "data": {
                        "team_id": response.team_id,
                        "alerts": [
                            {
                                "id": alert.id,
                                "team_id": alert.team_id,
                                "triggered_at": alert.triggered_at,
                                "current_average": alert.current_average,
                                "below_threshold_count": alert.below_threshold_count,
                                "status": alert.status,
                                "cleared_at": alert.cleared_at,
                            }
                            for alert in response.alerts
                        ],
                    },
                }
            ), 200

        except ValueError as e:
            return jsonify({"success": False, "error": str(e)}), 400
        except Exception as e:
            return jsonify({"success": False, "error": str(e)}), 500

    # ========================================================================
    # Root and Health Check Endpoints
    # ========================================================================

    @flask_app.route("/", methods=["GET"])
    def root():
        """Root endpoint with API information.

        Returns:
            JSON response with API information
        """
        return jsonify({
            "service": "Team Mood Management API",
            "version": "1.0.0",
            "status": "running",
            "endpoints": {
                "health": "/health",
                "team_members": {
                    "create": "POST /api/team-members",
                    "list": "GET /api/team-members/<team_id>"
                },
                "mood_checkin": {
                    "submit": "POST /api/mood/checkin",
                    "get_today": "GET /api/mood/today/<member_id>"
                },
                "dashboard": {
                    "get_data": "GET /api/dashboard/<team_id>",
                    "get_history": "GET /api/dashboard/<team_id>/history"
                },
                "alerts": {
                    "get_active": "GET /api/alerts/<team_id>"
                }
            }
        }), 200

    @flask_app.route("/health", methods=["GET"])
    def health_check():
        """Health check endpoint.

        Returns:
            JSON response indicating server is running
        """
        return jsonify({"status": "healthy", "service": "Team Mood Management API"}), 200

    # ========================================================================
    # Error Handlers
    # ========================================================================

    @flask_app.errorhandler(404)
    def not_found(error):
        """Handle 404 errors."""
        return jsonify({"success": False, "error": "Endpoint not found"}), 404

    @flask_app.errorhandler(500)
    def internal_error(error):
        """Handle 500 errors."""
        return jsonify({"success": False, "error": "Internal server error"}), 500

    return flask_app


if __name__ == "__main__":
    app = create_app()
    print("Starting Team Mood Management API server...")
    print("Server running at http://localhost:5000")
    print("\nAvailable endpoints:")
    print("  POST   /api/mood/checkin              - Submit or update mood")
    print("  GET    /api/mood/today/<member_id>   - Get today's check-in")
    print("  GET    /api/dashboard/<team_id>      - Get dashboard data")
    print("  GET    /api/dashboard/<team_id>/history - Get historical data")
    print("  GET    /api/alerts/<team_id>         - Get active alerts")
    print("  GET    /health                       - Health check")
    print("\nPress Ctrl+C to stop the server")
    app.run(debug=True, host="0.0.0.0", port=5000)
