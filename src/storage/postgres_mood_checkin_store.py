"""PostgreSQL-backed storage for MoodCheckIn data."""

from datetime import date, datetime
from typing import Optional
from sqlalchemy.orm import Session

from src.models.mood_checkin import MoodCheckIn
from src.storage.database import DatabaseConnection
from src.storage.orm_models import MoodCheckInORM


class PostgresMoodCheckInStore:
    """PostgreSQL-backed store for mood check-in data."""

    def __init__(self, db_connection: DatabaseConnection):
        """Initialize the store with a database connection.

        Args:
            db_connection: DatabaseConnection instance
        """
        self.db_connection = db_connection

    def submit_mood_checkin(
        self, team_id: str, team_member_id: str, emoji: str, timestamp: datetime
    ) -> MoodCheckIn:
        """Submit or update a mood check-in.

        If a check-in already exists for this team member on this date,
        it will be updated instead of creating a new one.

        Args:
            team_id: Team identifier
            team_member_id: Team member identifier
            emoji: Mood emoji
            timestamp: Submission timestamp

        Returns:
            Created or updated MoodCheckIn

        Raises:
            ValueError: If emoji is invalid
        """
        session = self.db_connection.get_session()
        try:
            checkin_date = timestamp.date()

            # Check if check-in already exists for this member on this date
            existing = session.query(MoodCheckInORM).filter(
                MoodCheckInORM.team_member_id == team_member_id,
                MoodCheckInORM.timestamp >= datetime.combine(checkin_date, datetime.min.time()),
                MoodCheckInORM.timestamp < datetime.combine(checkin_date, datetime.max.time()),
            ).first()

            if existing:
                # Update existing check-in
                checkin = MoodCheckIn(
                    id=existing.id,
                    team_member_id=existing.team_member_id,
                    emoji=emoji,
                    timestamp=existing.timestamp,
                    created_at=existing.created_at,
                    updated_at=datetime.utcnow(),
                )
                existing.emoji = emoji
                existing.numeric_value = checkin.numeric_value
                existing.updated_at = datetime.utcnow()
                session.commit()
                return checkin

            # Create new check-in
            checkin = MoodCheckIn(
                team_member_id=team_member_id,
                emoji=emoji,
                timestamp=timestamp,
            )

            orm_checkin = MoodCheckInORM(
                id=checkin.id,
                team_id=team_id,
                team_member_id=team_member_id,
                emoji=checkin.emoji,
                numeric_value=checkin.numeric_value,
                timestamp=timestamp,
                created_at=checkin.created_at,
                updated_at=checkin.updated_at,
            )

            session.add(orm_checkin)
            session.commit()
            return checkin

        finally:
            session.close()

    def update_mood_checkin(self, checkin_id: str, new_emoji: str) -> MoodCheckIn:
        """Update an existing mood check-in.

        Args:
            checkin_id: Check-in identifier
            new_emoji: New mood emoji

        Returns:
            Updated MoodCheckIn

        Raises:
            ValueError: If check-in not found or emoji is invalid
        """
        session = self.db_connection.get_session()
        try:
            orm_checkin = session.query(MoodCheckInORM).filter(
                MoodCheckInORM.id == checkin_id
            ).first()

            if not orm_checkin:
                raise ValueError(f"Check-in not found: {checkin_id}")

            checkin = MoodCheckIn(
                id=orm_checkin.id,
                team_member_id=orm_checkin.team_member_id,
                emoji=new_emoji,
                timestamp=orm_checkin.timestamp,
                created_at=orm_checkin.created_at,
                updated_at=datetime.utcnow(),
            )

            orm_checkin.emoji = new_emoji
            orm_checkin.numeric_value = checkin.numeric_value
            orm_checkin.updated_at = datetime.utcnow()
            session.commit()
            return checkin

        finally:
            session.close()

    def get_today_checkin(
        self, team_member_id: str, check_date: date
    ) -> Optional[MoodCheckIn]:
        """Get today's check-in for a team member.

        Args:
            team_member_id: Team member identifier
            check_date: Date to check

        Returns:
            MoodCheckIn if exists, None otherwise
        """
        session = self.db_connection.get_session()
        try:
            orm_checkin = session.query(MoodCheckInORM).filter(
                MoodCheckInORM.team_member_id == team_member_id,
                MoodCheckInORM.timestamp >= datetime.combine(check_date, datetime.min.time()),
                MoodCheckInORM.timestamp < datetime.combine(check_date, datetime.max.time()),
            ).first()

            if not orm_checkin:
                return None

            return MoodCheckIn(
                id=orm_checkin.id,
                team_member_id=orm_checkin.team_member_id,
                emoji=orm_checkin.emoji,
                timestamp=orm_checkin.timestamp,
                created_at=orm_checkin.created_at,
                updated_at=orm_checkin.updated_at,
            )

        finally:
            session.close()

    def get_checkins_by_date(self, team_id: str, check_date: date) -> list[MoodCheckIn]:
        """Get all check-ins for a team on a specific date.

        Args:
            team_id: Team identifier
            check_date: Date to query

        Returns:
            List of MoodCheckIn objects
        """
        session = self.db_connection.get_session()
        try:
            orm_checkins = session.query(MoodCheckInORM).filter(
                MoodCheckInORM.team_id == team_id,
                MoodCheckInORM.timestamp >= datetime.combine(check_date, datetime.min.time()),
                MoodCheckInORM.timestamp < datetime.combine(check_date, datetime.max.time()),
            ).all()

            return [
                MoodCheckIn(
                    id=orm.id,
                    team_member_id=orm.team_member_id,
                    emoji=orm.emoji,
                    timestamp=orm.timestamp,
                    created_at=orm.created_at,
                    updated_at=orm.updated_at,
                )
                for orm in orm_checkins
            ]

        finally:
            session.close()

    def get_checkin_by_id(self, checkin_id: str) -> Optional[MoodCheckIn]:
        """Get a check-in by id.

        Args:
            checkin_id: Check-in identifier

        Returns:
            MoodCheckIn if exists, None otherwise
        """
        session = self.db_connection.get_session()
        try:
            orm_checkin = session.query(MoodCheckInORM).filter(
                MoodCheckInORM.id == checkin_id
            ).first()

            if not orm_checkin:
                return None

            return MoodCheckIn(
                id=orm_checkin.id,
                team_member_id=orm_checkin.team_member_id,
                emoji=orm_checkin.emoji,
                timestamp=orm_checkin.timestamp,
                created_at=orm_checkin.created_at,
                updated_at=orm_checkin.updated_at,
            )

        finally:
            session.close()

    def get_member_checkins_by_date_range(
        self, team_member_id: str, start_date: date, end_date: date
    ) -> list[MoodCheckIn]:
        """Get all check-ins for a team member within a date range.

        Args:
            team_member_id: Team member identifier
            start_date: Start date (inclusive)
            end_date: End date (inclusive)

        Returns:
            List of MoodCheckIn objects sorted by timestamp
        """
        session = self.db_connection.get_session()
        try:
            orm_checkins = session.query(MoodCheckInORM).filter(
                MoodCheckInORM.team_member_id == team_member_id,
                MoodCheckInORM.timestamp >= datetime.combine(start_date, datetime.min.time()),
                MoodCheckInORM.timestamp <= datetime.combine(end_date, datetime.max.time()),
            ).order_by(MoodCheckInORM.timestamp).all()

            return [
                MoodCheckIn(
                    id=orm.id,
                    team_member_id=orm.team_member_id,
                    emoji=orm.emoji,
                    timestamp=orm.timestamp,
                    created_at=orm.created_at,
                    updated_at=orm.updated_at,
                )
                for orm in orm_checkins
            ]

        finally:
            session.close()

    def clear(self) -> None:
        """Clear all stored check-ins (for testing)."""
        session = self.db_connection.get_session()
        try:
            session.query(MoodCheckInORM).delete()
            session.commit()
        finally:
            session.close()
