"""PostgreSQL-backed storage for Alert data."""

from datetime import datetime
from typing import Optional

from src.models.alert import Alert
from src.storage.database import DatabaseConnection
from src.storage.orm_models import AlertORM


class PostgresAlertStore:
    """PostgreSQL-backed store for alert data."""

    def __init__(self, db_connection: DatabaseConnection):
        """Initialize the store with a database connection.

        Args:
            db_connection: DatabaseConnection instance
        """
        self.db_connection = db_connection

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
        session = self.db_connection.get_session()
        try:
            alert = Alert(
                team_id=team_id,
                triggered_at=triggered_at,
                current_average=current_average,
                below_threshold_count=below_threshold_count,
            )

            orm_alert = AlertORM(
                id=alert.id,
                team_id=team_id,
                triggered_at=triggered_at,
                current_average=current_average,
                below_threshold_count=below_threshold_count,
                status=alert.status,
                cleared_at=alert.cleared_at,
                created_at=alert.created_at,
                updated_at=alert.updated_at,
            )

            session.add(orm_alert)
            session.commit()
            return alert

        finally:
            session.close()

    def clear_alert(self, alert_id: str) -> Alert:
        """Clear an alert by setting its status to cleared.

        Args:
            alert_id: Alert identifier

        Returns:
            Updated Alert

        Raises:
            ValueError: If alert not found or already cleared
        """
        session = self.db_connection.get_session()
        try:
            orm_alert = session.query(AlertORM).filter(
                AlertORM.id == alert_id
            ).first()

            if not orm_alert:
                raise ValueError(f"Alert not found: {alert_id}")

            cleared_at = datetime.utcnow()
            orm_alert.status = "cleared"
            orm_alert.cleared_at = cleared_at
            orm_alert.updated_at = cleared_at
            session.commit()

            return Alert(
                id=orm_alert.id,
                team_id=orm_alert.team_id,
                triggered_at=orm_alert.triggered_at,
                current_average=orm_alert.current_average,
                below_threshold_count=orm_alert.below_threshold_count,
                status=orm_alert.status,
                cleared_at=orm_alert.cleared_at,
                created_at=orm_alert.created_at,
                updated_at=orm_alert.updated_at,
            )

        finally:
            session.close()

    def get_alert_by_id(self, alert_id: str) -> Optional[Alert]:
        """Get an alert by id.

        Args:
            alert_id: Alert identifier

        Returns:
            Alert if exists, None otherwise
        """
        session = self.db_connection.get_session()
        try:
            orm_alert = session.query(AlertORM).filter(
                AlertORM.id == alert_id
            ).first()

            if not orm_alert:
                return None

            return Alert(
                id=orm_alert.id,
                team_id=orm_alert.team_id,
                triggered_at=orm_alert.triggered_at,
                current_average=orm_alert.current_average,
                below_threshold_count=orm_alert.below_threshold_count,
                status=orm_alert.status,
                cleared_at=orm_alert.cleared_at,
                created_at=orm_alert.created_at,
                updated_at=orm_alert.updated_at,
            )

        finally:
            session.close()

    def get_active_alerts(self, team_id: str) -> list[Alert]:
        """Get all active alerts for a team.

        Args:
            team_id: Team identifier

        Returns:
            List of active Alert objects
        """
        session = self.db_connection.get_session()
        try:
            orm_alerts = session.query(AlertORM).filter(
                AlertORM.team_id == team_id,
                AlertORM.status == "active",
            ).all()

            return [
                Alert(
                    id=orm.id,
                    team_id=orm.team_id,
                    triggered_at=orm.triggered_at,
                    current_average=orm.current_average,
                    below_threshold_count=orm.below_threshold_count,
                    status=orm.status,
                    cleared_at=orm.cleared_at,
                    created_at=orm.created_at,
                    updated_at=orm.updated_at,
                )
                for orm in orm_alerts
            ]

        finally:
            session.close()

    def get_all_alerts(self, team_id: str) -> list[Alert]:
        """Get all alerts (active and cleared) for a team.

        Args:
            team_id: Team identifier

        Returns:
            List of Alert objects
        """
        session = self.db_connection.get_session()
        try:
            orm_alerts = session.query(AlertORM).filter(
                AlertORM.team_id == team_id
            ).all()

            return [
                Alert(
                    id=orm.id,
                    team_id=orm.team_id,
                    triggered_at=orm.triggered_at,
                    current_average=orm.current_average,
                    below_threshold_count=orm.below_threshold_count,
                    status=orm.status,
                    cleared_at=orm.cleared_at,
                    created_at=orm.created_at,
                    updated_at=orm.updated_at,
                )
                for orm in orm_alerts
            ]

        finally:
            session.close()

    def clear(self) -> None:
        """Clear all stored alerts (for testing)."""
        session = self.db_connection.get_session()
        try:
            session.query(AlertORM).delete()
            session.commit()
        finally:
            session.close()
