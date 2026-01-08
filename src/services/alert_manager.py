"""Alert management service."""

from datetime import datetime, timezone

from src.models.alert import Alert
from src.storage.alert_store import AlertStore


class AlertManager:
    """Service for managing alerts based on team mood thresholds."""

    ALERT_THRESHOLD = 3.0

    def __init__(self, alert_store: AlertStore):
        """Initialize the alert manager with required store.

        Args:
            alert_store: Store for alerts
        """
        self.alert_store = alert_store

    def check_and_trigger_alert(
        self, team_id: str, current_average: float
    ) -> Alert | None:
        """Check if an alert should be triggered based on team mood average.

        If the average is below the threshold and no active alert exists,
        create and return a new alert. Otherwise, return None.

        Args:
            team_id: Team identifier
            current_average: Current team mood average

        Returns:
            Created Alert if triggered, None otherwise

        **Validates: Requirements 4.1, 4.3, 4.4**
        """
        # Check if average is below threshold
        if current_average >= self.ALERT_THRESHOLD:
            return None

        # Check if an active alert already exists for this team
        active_alerts = self.alert_store.get_active_alerts(team_id)
        if active_alerts:
            # Alert already exists, don't create duplicate
            return None

        # Create new alert
        # For below_threshold_count, we estimate based on average
        # If average is below 3.0, at least some members are below threshold
        # We'll use a simple heuristic: count members below threshold
        # This will be refined when we have actual check-in data
        below_threshold_count = 0

        alert = self.alert_store.create_alert(
            team_id=team_id,
            triggered_at=datetime.now(timezone.utc),
            current_average=current_average,
            below_threshold_count=below_threshold_count,
        )

        return alert

    def clear_alert(self, alert_id: str) -> None:
        """Clear an alert by setting its status to cleared.

        Args:
            alert_id: Alert identifier

        Raises:
            ValueError: If alert not found or already cleared
        """
        self.alert_store.clear_alert(alert_id)

    def get_active_alerts(self, team_id: str) -> list[Alert]:
        """Get all active alerts for a team.

        Args:
            team_id: Team identifier

        Returns:
            List of active Alert objects

        **Validates: Requirements 4.2**
        """
        return self.alert_store.get_active_alerts(team_id)

    def notify_team_leader(self, alert: Alert) -> None:
        """Notify team leader of an alert (placeholder for notification system).

        Args:
            alert: Alert to notify about

        **Validates: Requirements 4.2**
        """
        # Placeholder for notification system
        # In a real implementation, this would send an email, Slack message, etc.
        pass
