"""Handler for dashboard API endpoints."""

from datetime import date

from src.handlers.request_response_models import (
    DashboardRequest,
    DashboardResponse,
    HistoricalDataRequest,
    HistoricalDataResponse,
)
from src.services.dashboard_service import DashboardService


class DashboardHandler:
    """Handler for dashboard operations."""

    def __init__(self, dashboard_service: DashboardService):
        """Initialize the dashboard handler.

        Args:
            dashboard_service: DashboardService for aggregating data
        """
        self.dashboard_service = dashboard_service

    def get_dashboard_data(self, request: DashboardRequest) -> DashboardResponse:
        """Get dashboard data for a team.

        Handles GET /api/dashboard requests. Returns today's team mood stats,
        individual team member moods, active alerts, and 7-day trend data.

        Args:
            request: DashboardRequest with team_id and optional date

        Returns:
            DashboardResponse with aggregated dashboard data

        Raises:
            ValueError: If validation fails

        **Validates: Requirements 5.1, 5.2, 5.3, 5.4, 5.5**
        """
        # Validate request
        request.validate()

        # Determine target date
        if request.date:
            target_date = date.fromisoformat(request.date)
        else:
            target_date = date.today()

        # Get dashboard data from service
        dashboard_data = self.dashboard_service.get_dashboard_data(
            request.team_id, target_date
        )

        # Convert to response model
        return DashboardResponse.from_model(dashboard_data)

    def get_historical_data(self, request: HistoricalDataRequest) -> HistoricalDataResponse:
        """Get historical mood data for a team.

        Handles GET /api/dashboard/history requests. Returns daily averages
        for the date range and member-specific trend data.

        Args:
            request: HistoricalDataRequest with team_id, start_date, and end_date

        Returns:
            HistoricalDataResponse with historical data

        Raises:
            ValueError: If validation fails or date range is invalid

        **Validates: Requirements 6.1, 6.2, 6.3, 6.4, 6.5**
        """
        # Validate request
        request.validate()

        # Parse dates
        start_date = date.fromisoformat(request.start_date)
        end_date = date.fromisoformat(request.end_date)

        # Get historical data from service
        historical_data = self.dashboard_service.get_historical_data(
            request.team_id, start_date, end_date
        )

        # Convert to response model
        return HistoricalDataResponse.from_model(historical_data)
