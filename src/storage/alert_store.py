"""Storage layer for Alert data."""

from typing import Optional

from src.models.alert import Alert


class AlertStore:
    """In-memory store for alert data."""

    def __init__(self):
        """Initialize the store."""
        # Store alerts by id for quick lookup
        self._alerts_by_id: dict[str, Alert] = {}
        # Store alerts by team_id for team queries
        self._alerts_by_team: dict[str, list[Alert]] = {}

    def create_alert(
        self, team_id: str, triggered_at, current_average: float, below_threshold_count: int
    ) -> Alert:
        """Create a new alert.

        Args:
            team_id: Team identifier
            triggered_at: Datetime when alert was triggered
            current_average: Current team mood average
            below_threshold_count: Number of team members below threshold

        Returns:
            Created Alert

        Raises:
            ValueError: If required fields are invalid
        """
        alert = Alert(
            team_id=team_id,
            triggered_at=triggered_at,
            current_average=current_average,
            below_threshold_count=below_threshold_count,
        )

        # Store by id
        self._alerts_by_id[alert.id] = alert

        # Store by team
        if team_id not in self._alerts_by_team:
            self._alerts_by_team[team_id] = []
        self._alerts_by_team[team_id].append(alert)

        return alert

    def clear_alert(self, alert_id: str) -> Alert:
        """Clear an alert by setting its status to cleared.

        Args:
            alert_id: Alert identifier

        Returns:
            Updated Alert

        Raises:
            ValueError: If alert not found or already cleared
        """
        if alert_id not in self._alerts_by_id:
            raise ValueError(f"Alert not found: {alert_id}")

        alert = self._alerts_by_id[alert_id]
        alert.clear()
        return alert

    def get_alert_by_id(self, alert_id: str) -> Optional[Alert]:
        """Get an alert by id.

        Args:
            alert_id: Alert identifier

        Returns:
            Alert if exists, None otherwise
        """
        return self._alerts_by_id.get(alert_id)

    def get_active_alerts(self, team_id: str) -> list[Alert]:
        """Get all active alerts for a team.

        Args:
            team_id: Team identifier

        Returns:
            List of active Alert objects
        """
        alerts = self._alerts_by_team.get(team_id, [])
        return [a for a in alerts if a.status == "active"]

    def get_all_alerts(self, team_id: str) -> list[Alert]:
        """Get all alerts (active and cleared) for a team.

        Args:
            team_id: Team identifier

        Returns:
            List of Alert objects
        """
        return self._alerts_by_team.get(team_id, [])

    def clear(self) -> None:
        """Clear all stored alerts (for testing)."""
        self._alerts_by_id.clear()
        self._alerts_by_team.clear()
