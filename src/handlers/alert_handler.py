"""Handler for alert API endpoints."""

from src.handlers.request_response_models import (
    AlertResponse,
    AlertsRequest,
    AlertsResponse,
)
from src.storage.alert_store import AlertStore


class AlertHandler:
    """Handler for alert operations."""

    def __init__(self, alert_store: AlertStore):
        """Initialize the alert handler.

        Args:
            alert_store: Store for alerts
        """
        self.alert_store = alert_store

    def get_active_alerts(self, request: AlertsRequest) -> AlertsResponse:
        """Get active alerts for a team.

        Handles GET /api/alerts requests. Returns all active (non-cleared)
        alerts for the specified team.

        Args:
            request: AlertsRequest with team_id

        Returns:
            AlertsResponse with list of active alerts

        Raises:
            ValueError: If validation fails

        **Validates: Requirements 4.2, 5.5**
        """
        # Validate request
        request.validate()

        # Get active alerts from store
        alerts = self.alert_store.get_active_alerts(request.team_id)

        # Convert to response models
        alert_responses = [AlertResponse.from_model(alert) for alert in alerts]

        return AlertsResponse(team_id=request.team_id, alerts=alert_responses)
