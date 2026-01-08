"""Dashboard service for aggregating team mood data."""

from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone
from typing import Optional

from src.models.alert import Alert
from src.models.mood_checkin import MoodCheckIn
from src.models.team_member import TeamMember
from src.services.mood_converter import MoodConverter
from src.services.team_mood_calculator import TeamMoodCalculator, TeamMoodStats
from src.storage.alert_store import AlertStore
from src.storage.mood_checkin_store import MoodCheckInStore
from src.storage.team_member_store import TeamMemberStore


@dataclass
class TeamMemberMood:
    """Individual team member mood for a specific day."""

    team_member_id: str
    name: str
    today_mood: str  # emoji
    numeric_value: int
    submitted_at: datetime
    consecutive_low_days: int


@dataclass
class TrendData:
    """Daily trend data for team mood."""

    date: date
    average_numeric: float
    average_emoji: str
    submission_count: int


@dataclass
class MemberTrendData:
    """Trend data for a specific team member."""

    team_member_id: str
    name: str
    mood_history: list[MoodCheckIn]
    average_for_period: float
    trend: str  # "improving", "declining", "stable"


@dataclass
class DashboardData:
    """Complete dashboard data for a team."""

    today_stats: TeamMoodStats
    team_members: list[TeamMemberMood]
    active_alerts: list[Alert]
    seven_day_trend: list[TrendData]


@dataclass
class HistoricalData:
    """Historical mood data for a team."""

    date_range: dict = field(default_factory=dict)
    daily_averages: list[TrendData] = field(default_factory=list)
    member_trends: list[MemberTrendData] = field(default_factory=list)


class DashboardService:
    """Service for aggregating and presenting team mood data."""

    def __init__(
        self,
        calculator: TeamMoodCalculator,
        checkin_store: MoodCheckInStore,
        member_store: TeamMemberStore,
        alert_store: AlertStore,
    ):
        """Initialize the dashboard service.

        Args:
            calculator: TeamMoodCalculator for computing statistics
            checkin_store: Store for mood check-ins
            member_store: Store for team members
            alert_store: Store for alerts
        """
        self.calculator = calculator
        self.checkin_store = checkin_store
        self.member_store = member_store
        self.alert_store = alert_store

    def get_dashboard_data(self, team_id: str, target_date: date) -> DashboardData:
        """Get complete dashboard data for a team.

        Aggregates today's team mood stats, individual team member moods,
        active alerts, and 7-day trend data.

        Args:
            team_id: Team identifier
            target_date: Date to get dashboard for (typically today)

        Returns:
            DashboardData with all aggregated information

        **Validates: Requirements 5.1, 5.2, 5.3, 5.4, 5.5**
        """
        # Get today's team mood stats
        today_stats = self.calculator.calculate_daily_average(team_id, target_date)

        # Get individual team member moods for today
        team_members = self._get_team_member_moods(team_id, target_date)

        # Get active alerts
        active_alerts = self.alert_store.get_active_alerts(team_id)

        # Get 7-day trend data
        seven_day_trend = self._get_trend_data(team_id, target_date, days=7)

        return DashboardData(
            today_stats=today_stats,
            team_members=team_members,
            active_alerts=active_alerts,
            seven_day_trend=seven_day_trend,
        )

    def get_historical_data(
        self, team_id: str, start_date: date, end_date: date
    ) -> HistoricalData:
        """Get historical mood data and trends for a team.

        Retrieves daily averages for the date range, member-specific trend data,
        and calculates trend direction (improving, declining, stable).

        Args:
            team_id: Team identifier
            start_date: Start date (inclusive)
            end_date: End date (inclusive)

        Returns:
            HistoricalData with aggregated historical information

        **Validates: Requirements 6.1, 6.2, 6.3, 6.4, 6.5**
        """
        # Validate date range
        if start_date > end_date:
            raise ValueError("start_date must be before or equal to end_date")

        # Get daily averages for the date range
        daily_averages = self._get_trend_data(
            team_id, end_date, days=(end_date - start_date).days + 1
        )
        # Reverse to get chronological order (oldest first)
        daily_averages = list(reversed(daily_averages))

        # Get member-specific trend data
        member_trends = self._get_member_trends(team_id, start_date, end_date)

        return HistoricalData(
            date_range={"start": start_date, "end": end_date},
            daily_averages=daily_averages,
            member_trends=member_trends,
        )

    def _get_team_member_moods(
        self, team_id: str, target_date: date
    ) -> list[TeamMemberMood]:
        """Get individual team member moods for a specific day.

        Args:
            team_id: Team identifier
            target_date: Date to get moods for

        Returns:
            List of TeamMemberMood objects
        """
        team_members = self.member_store.get_active_team_members(team_id)
        member_moods = []

        for member in team_members:
            checkin = self.checkin_store.get_today_checkin(member.id, target_date)

            if checkin:
                member_moods.append(
                    TeamMemberMood(
                        team_member_id=member.id,
                        name=member.name,
                        today_mood=checkin.emoji,
                        numeric_value=checkin.numeric_value,
                        submitted_at=checkin.timestamp,
                        consecutive_low_days=self._calculate_consecutive_low_days(
                            member.id, target_date
                        ),
                    )
                )

        return member_moods

    def _get_trend_data(
        self, team_id: str, end_date: date, days: int = 7
    ) -> list[TrendData]:
        """Get trend data for a team over a number of days.

        Args:
            team_id: Team identifier
            end_date: End date (most recent)
            days: Number of days to include (default 7)

        Returns:
            List of TrendData objects, most recent first
        """
        trend_data = []

        for i in range(days):
            current_date = end_date - timedelta(days=i)
            stats = self.calculator.calculate_daily_average(team_id, current_date)

            trend_data.append(
                TrendData(
                    date=current_date,
                    average_numeric=stats.average_numeric,
                    average_emoji=stats.average_emoji,
                    submission_count=stats.total_submissions,
                )
            )

        return trend_data

    def _calculate_consecutive_low_days(
        self, team_member_id: str, end_date: date, threshold: float = 3.0
    ) -> int:
        """Calculate consecutive days with low mood for a team member.

        Args:
            team_member_id: Team member identifier
            end_date: End date to check from (typically today)
            threshold: Mood threshold (default 3.0)

        Returns:
            Number of consecutive low mood days ending on end_date
        """
        consecutive_days = 0
        current_date = end_date

        # Look back up to 30 days
        for _ in range(30):
            checkin = self.checkin_store.get_today_checkin(team_member_id, current_date)

            if checkin and checkin.numeric_value < threshold:
                consecutive_days += 1
                current_date -= timedelta(days=1)
            else:
                break

        return consecutive_days

    def _get_member_trends(
        self, team_id: str, start_date: date, end_date: date
    ) -> list[MemberTrendData]:
        """Get trend data for each team member over a date range.

        Args:
            team_id: Team identifier
            start_date: Start date (inclusive)
            end_date: End date (inclusive)

        Returns:
            List of MemberTrendData objects
        """
        team_members = self.member_store.get_active_team_members(team_id)
        member_trends = []

        for member in team_members:
            # Get all check-ins for this member in the date range
            checkins = self.checkin_store.get_member_checkins_by_date_range(
                member.id, start_date, end_date
            )

            if checkins:
                # Calculate average for period
                numeric_values = [c.numeric_value for c in checkins]
                average_for_period = sum(numeric_values) / len(numeric_values)

                # Calculate trend direction
                trend = self._calculate_trend_direction(numeric_values)

                member_trends.append(
                    MemberTrendData(
                        team_member_id=member.id,
                        name=member.name,
                        mood_history=checkins,
                        average_for_period=average_for_period,
                        trend=trend,
                    )
                )

        return member_trends

    def _calculate_trend_direction(self, numeric_values: list[int]) -> str:
        """Calculate trend direction based on mood values.

        Args:
            numeric_values: List of numeric mood values in chronological order

        Returns:
            "improving", "declining", or "stable"
        """
        if len(numeric_values) < 2:
            return "stable"

        # Split into first half and second half
        mid = len(numeric_values) // 2
        first_half_avg = sum(numeric_values[:mid]) / len(numeric_values[:mid])
        second_half_avg = sum(numeric_values[mid:]) / len(numeric_values[mid:])

        # Calculate difference
        difference = second_half_avg - first_half_avg

        # Determine trend (threshold of 0.5 for stability)
        if difference > 0.5:
            return "improving"
        elif difference < -0.5:
            return "declining"
        else:
            return "stable"
