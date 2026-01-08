"""Team mood calculation service."""

from dataclasses import dataclass
from datetime import date

from src.models.team_member import TeamMember
from src.services.mood_converter import MoodConverter
from src.storage.mood_checkin_store import MoodCheckInStore
from src.storage.team_member_store import TeamMemberStore


@dataclass
class TeamMoodStats:
    """Statistics for team mood on a given day."""

    team_id: str
    date: date
    average_numeric: float
    average_emoji: str
    total_submissions: int
    total_team_members: int
    missing_submissions: int
    below_threshold_count: int


class TeamMoodCalculator:
    """Service for calculating team mood statistics."""

    def __init__(
        self,
        checkin_store: MoodCheckInStore,
        member_store: TeamMemberStore,
    ):
        """Initialize the calculator with required stores.

        Args:
            checkin_store: Store for mood check-ins
            member_store: Store for team members
        """
        self.checkin_store = checkin_store
        self.member_store = member_store

    def calculate_daily_average(self, team_id: str, target_date: date) -> TeamMoodStats:
        """Calculate the average mood for a team on a given day.

        Args:
            team_id: Team identifier
            target_date: Date to calculate average for

        Returns:
            TeamMoodStats with calculated statistics

        **Validates: Requirements 3.1, 3.2, 3.3, 3.4**
        """
        # Get all active team members
        active_members = self.member_store.get_active_team_members(team_id)
        total_members = len(active_members)

        # Get all check-ins for the team on this date
        checkins = self.checkin_store.get_checkins_by_date(team_id, target_date)

        # Calculate statistics
        total_submissions = len(checkins)
        missing_submissions = total_members - total_submissions

        # Calculate average numeric value
        if total_submissions > 0:
            numeric_values = [c.numeric_value for c in checkins]
            average_numeric = sum(numeric_values) / len(numeric_values)
            # Count members below threshold (< 3.0)
            below_threshold_count = sum(1 for v in numeric_values if v < 3.0)
        else:
            average_numeric = 0.0
            below_threshold_count = 0

        # Convert average to emoji
        if average_numeric > 0:
            # Round to nearest integer for emoji conversion
            rounded_average = round(average_numeric)
            # Clamp to valid range
            rounded_average = max(1, min(5, rounded_average))
            average_emoji = MoodConverter.numeric_to_emoji(rounded_average)
        else:
            average_emoji = ""

        return TeamMoodStats(
            team_id=team_id,
            date=target_date,
            average_numeric=average_numeric,
            average_emoji=average_emoji,
            total_submissions=total_submissions,
            total_team_members=total_members,
            missing_submissions=missing_submissions,
            below_threshold_count=below_threshold_count,
        )

    def identify_low_mood_members(
        self, team_id: str, target_date: date, threshold: float = 3.0
    ) -> list[TeamMember]:
        """Identify team members with mood below threshold for a given day.

        Args:
            team_id: Team identifier
            target_date: Date to check
            threshold: Mood threshold (default 3.0)

        Returns:
            List of TeamMember objects with mood below threshold

        **Validates: Requirements 5.4**
        """
        # Get all check-ins for the team on this date
        checkins = self.checkin_store.get_checkins_by_date(team_id, target_date)

        # Filter check-ins below threshold
        low_mood_member_ids = {
            c.team_member_id for c in checkins if c.numeric_value < threshold
        }

        # Get team member objects
        low_mood_members = []
        for member_id in low_mood_member_ids:
            member = self.member_store.get_team_member_by_id(member_id)
            if member is not None:
                low_mood_members.append(member)

        return low_mood_members
