"""Storage layer for MoodCheckIn data."""

from datetime import date, datetime
from typing import Optional

from src.models.mood_checkin import MoodCheckIn


class MoodCheckInStore:
    """In-memory store for mood check-in data."""

    def __init__(self):
        """Initialize the store."""
        # Store check-ins by id for quick lookup
        self._checkins_by_id: dict[str, MoodCheckIn] = {}
        # Store check-ins by (team_member_id, date) for daily uniqueness
        self._checkins_by_member_date: dict[tuple[str, date], MoodCheckIn] = {}
        # Store check-ins by (team_id, date) for team queries
        self._checkins_by_team_date: dict[tuple[str, date], list[MoodCheckIn]] = {}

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
        checkin_date = timestamp.date()
        key = (team_member_id, checkin_date)

        # Check if check-in already exists for this member on this date
        if key in self._checkins_by_member_date:
            existing = self._checkins_by_member_date[key]
            existing.update_emoji(emoji)
            return existing

        # Create new check-in
        checkin = MoodCheckIn(
            team_member_id=team_member_id,
            emoji=emoji,
            timestamp=timestamp,
        )

        # Store by id
        self._checkins_by_id[checkin.id] = checkin

        # Store by member and date
        self._checkins_by_member_date[key] = checkin

        # Store by team and date
        team_date_key = (team_id, checkin_date)
        if team_date_key not in self._checkins_by_team_date:
            self._checkins_by_team_date[team_date_key] = []
        self._checkins_by_team_date[team_date_key].append(checkin)

        return checkin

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
        if checkin_id not in self._checkins_by_id:
            raise ValueError(f"Check-in not found: {checkin_id}")

        checkin = self._checkins_by_id[checkin_id]
        checkin.update_emoji(new_emoji)
        return checkin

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
        key = (team_member_id, check_date)
        return self._checkins_by_member_date.get(key)

    def get_checkins_by_date(self, team_id: str, check_date: date) -> list[MoodCheckIn]:
        """Get all check-ins for a team on a specific date.

        Args:
            team_id: Team identifier
            check_date: Date to query

        Returns:
            List of MoodCheckIn objects
        """
        key = (team_id, check_date)
        return self._checkins_by_team_date.get(key, [])

    def get_checkin_by_id(self, checkin_id: str) -> Optional[MoodCheckIn]:
        """Get a check-in by id.

        Args:
            checkin_id: Check-in identifier

        Returns:
            MoodCheckIn if exists, None otherwise
        """
        return self._checkins_by_id.get(checkin_id)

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
        checkins = []
        for (member_id, check_date), checkin in self._checkins_by_member_date.items():
            if member_id == team_member_id and start_date <= check_date <= end_date:
                checkins.append(checkin)
        return sorted(checkins, key=lambda c: c.timestamp)

    def clear(self) -> None:
        """Clear all stored check-ins (for testing)."""
        self._checkins_by_id.clear()
        self._checkins_by_member_date.clear()
        self._checkins_by_team_date.clear()
