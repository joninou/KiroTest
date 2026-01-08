"""Request and response models for API handlers."""

from dataclasses import dataclass, field
from datetime import date, datetime
from typing import Optional

from src.models.alert import Alert
from src.models.mood_checkin import MoodCheckIn
from src.models.team_member import TeamMember
from src.services.dashboard_service import (
    DashboardData,
    HistoricalData,
    TeamMemberMood,
    TrendData,
)
from src.services.team_mood_calculator import TeamMoodStats


# ============================================================================
# Mood Check-In Request/Response Models
# ============================================================================


@dataclass
class SubmitMoodRequest:
    """Request model for submitting a mood check-in.

    Attributes:
        team_member_id: ID of the team member submitting the mood
        emoji: Emoji representing the mood (😢, 😕, 😐, 🙂, 😄)
        timestamp: When the mood was recorded (ISO format string or datetime)
    """

    team_member_id: str
    emoji: str
    timestamp: str  # ISO format datetime string

    def validate(self) -> None:
        """Validate request fields.

        Raises:
            ValueError: If any field is invalid
        """
        if not self.team_member_id or not isinstance(self.team_member_id, str):
            raise ValueError("team_member_id is required and must be a string")
        if not self.emoji or not isinstance(self.emoji, str):
            raise ValueError("emoji is required and must be a string")
        if not self.timestamp or not isinstance(self.timestamp, str):
            raise ValueError("timestamp is required and must be a string")

        # Validate timestamp format
        try:
            datetime.fromisoformat(self.timestamp)
        except ValueError:
            raise ValueError("timestamp must be in ISO format (e.g., 2024-01-15T10:30:00)")


@dataclass
class MoodCheckInResponse:
    """Response model for mood check-in operations.

    Attributes:
        id: Unique identifier for the check-in
        team_member_id: ID of the team member
        emoji: Emoji representing the mood
        numeric_value: Numeric value (1-5)
        timestamp: When the mood was recorded
        created_at: When the check-in was created
        updated_at: When the check-in was last updated
    """

    id: str
    team_member_id: str
    emoji: str
    numeric_value: int
    timestamp: str
    created_at: str
    updated_at: str

    @classmethod
    def from_model(cls, checkin: MoodCheckIn) -> "MoodCheckInResponse":
        """Create response from MoodCheckIn model.

        Args:
            checkin: MoodCheckIn model instance

        Returns:
            MoodCheckInResponse instance
        """
        return cls(
            id=checkin.id,
            team_member_id=checkin.team_member_id,
            emoji=checkin.emoji,
            numeric_value=checkin.numeric_value,
            timestamp=checkin.timestamp.isoformat(),
            created_at=checkin.created_at.isoformat(),
            updated_at=checkin.updated_at.isoformat(),
        )


# ============================================================================
# Dashboard Request/Response Models
# ============================================================================


@dataclass
class DashboardRequest:
    """Request model for getting dashboard data.

    Attributes:
        team_id: ID of the team
        date: Date to get dashboard for (ISO format string, optional - defaults to today)
    """

    team_id: str
    date: Optional[str] = None

    def validate(self) -> None:
        """Validate request fields.

        Raises:
            ValueError: If any field is invalid
        """
        if not self.team_id or not isinstance(self.team_id, str):
            raise ValueError("team_id is required and must be a string")

        if self.date is not None:
            try:
                date.fromisoformat(self.date)
            except ValueError:
                raise ValueError("date must be in ISO format (e.g., 2024-01-15)")


@dataclass
class TeamMoodStatsResponse:
    """Response model for team mood statistics.

    Attributes:
        team_id: Team identifier
        date: Date of the statistics
        average_numeric: Average mood as numeric value (1-5)
        average_emoji: Average mood as emoji
        total_submissions: Number of mood submissions
        total_team_members: Total active team members
        missing_submissions: Number of missing submissions
        below_threshold_count: Number of members below threshold
    """

    team_id: str
    date: str
    average_numeric: float
    average_emoji: str
    total_submissions: int
    total_team_members: int
    missing_submissions: int
    below_threshold_count: int

    @classmethod
    def from_model(cls, stats: TeamMoodStats) -> "TeamMoodStatsResponse":
        """Create response from TeamMoodStats model.

        Args:
            stats: TeamMoodStats model instance

        Returns:
            TeamMoodStatsResponse instance
        """
        return cls(
            team_id=stats.team_id,
            date=stats.date.isoformat(),
            average_numeric=stats.average_numeric,
            average_emoji=stats.average_emoji,
            total_submissions=stats.total_submissions,
            total_team_members=stats.total_team_members,
            missing_submissions=stats.missing_submissions,
            below_threshold_count=stats.below_threshold_count,
        )


@dataclass
class TeamMemberMoodResponse:
    """Response model for individual team member mood.

    Attributes:
        team_member_id: Team member identifier
        name: Team member name
        today_mood: Emoji representing today's mood
        numeric_value: Numeric mood value (1-5)
        submitted_at: When the mood was submitted
        consecutive_low_days: Number of consecutive days with low mood
    """

    team_member_id: str
    name: str
    today_mood: str
    numeric_value: int
    submitted_at: str
    consecutive_low_days: int

    @classmethod
    def from_model(cls, member_mood: TeamMemberMood) -> "TeamMemberMoodResponse":
        """Create response from TeamMemberMood model.

        Args:
            member_mood: TeamMemberMood model instance

        Returns:
            TeamMemberMoodResponse instance
        """
        return cls(
            team_member_id=member_mood.team_member_id,
            name=member_mood.name,
            today_mood=member_mood.today_mood,
            numeric_value=member_mood.numeric_value,
            submitted_at=member_mood.submitted_at.isoformat(),
            consecutive_low_days=member_mood.consecutive_low_days,
        )


@dataclass
class AlertResponse:
    """Response model for alert information.

    Attributes:
        id: Alert identifier
        team_id: Team identifier
        triggered_at: When the alert was triggered
        current_average: Current team mood average
        below_threshold_count: Number of members below threshold
        status: Alert status ("active" or "cleared")
        cleared_at: When the alert was cleared (if applicable)
    """

    id: str
    team_id: str
    triggered_at: str
    current_average: float
    below_threshold_count: int
    status: str
    cleared_at: Optional[str]

    @classmethod
    def from_model(cls, alert: Alert) -> "AlertResponse":
        """Create response from Alert model.

        Args:
            alert: Alert model instance

        Returns:
            AlertResponse instance
        """
        return cls(
            id=alert.id,
            team_id=alert.team_id,
            triggered_at=alert.triggered_at.isoformat(),
            current_average=alert.current_average,
            below_threshold_count=alert.below_threshold_count,
            status=alert.status,
            cleared_at=alert.cleared_at.isoformat() if alert.cleared_at else None,
        )


@dataclass
class DashboardResponse:
    """Response model for complete dashboard data.

    Attributes:
        today_stats: Today's team mood statistics
        team_members: Individual team member moods
        active_alerts: Active alerts for the team
        seven_day_trend: 7-day trend data
    """

    today_stats: TeamMoodStatsResponse
    team_members: list[TeamMemberMoodResponse]
    active_alerts: list[AlertResponse]
    seven_day_trend: list["TrendDataResponse"]

    @classmethod
    def from_model(cls, dashboard_data: DashboardData) -> "DashboardResponse":
        """Create response from DashboardData model.

        Args:
            dashboard_data: DashboardData model instance

        Returns:
            DashboardResponse instance
        """
        return cls(
            today_stats=TeamMoodStatsResponse.from_model(dashboard_data.today_stats),
            team_members=[
                TeamMemberMoodResponse.from_model(tm) for tm in dashboard_data.team_members
            ],
            active_alerts=[AlertResponse.from_model(a) for a in dashboard_data.active_alerts],
            seven_day_trend=[
                TrendDataResponse.from_model(t) for t in dashboard_data.seven_day_trend
            ],
        )


# ============================================================================
# Historical Data Request/Response Models
# ============================================================================


@dataclass
class HistoricalDataRequest:
    """Request model for getting historical mood data.

    Attributes:
        team_id: ID of the team
        start_date: Start date (ISO format string)
        end_date: End date (ISO format string)
    """

    team_id: str
    start_date: str
    end_date: str

    def validate(self) -> None:
        """Validate request fields.

        Raises:
            ValueError: If any field is invalid
        """
        if not self.team_id or not isinstance(self.team_id, str):
            raise ValueError("team_id is required and must be a string")

        try:
            start = date.fromisoformat(self.start_date)
        except ValueError:
            raise ValueError("start_date must be in ISO format (e.g., 2024-01-15)")

        try:
            end = date.fromisoformat(self.end_date)
        except ValueError:
            raise ValueError("end_date must be in ISO format (e.g., 2024-01-15)")

        if start > end:
            raise ValueError("start_date must be before or equal to end_date")


@dataclass
class TrendDataResponse:
    """Response model for trend data.

    Attributes:
        date: Date of the trend data
        average_numeric: Average mood as numeric value
        average_emoji: Average mood as emoji
        submission_count: Number of submissions
    """

    date: str
    average_numeric: float
    average_emoji: str
    submission_count: int

    @classmethod
    def from_model(cls, trend: TrendData) -> "TrendDataResponse":
        """Create response from TrendData model.

        Args:
            trend: TrendData model instance

        Returns:
            TrendDataResponse instance
        """
        return cls(
            date=trend.date.isoformat(),
            average_numeric=trend.average_numeric,
            average_emoji=trend.average_emoji,
            submission_count=trend.submission_count,
        )


@dataclass
class MemberTrendDataResponse:
    """Response model for member trend data.

    Attributes:
        team_member_id: Team member identifier
        name: Team member name
        average_for_period: Average mood for the period
        trend: Trend direction ("improving", "declining", "stable")
        mood_history: List of mood check-ins
    """

    team_member_id: str
    name: str
    average_for_period: float
    trend: str
    mood_history: list[MoodCheckInResponse]

    @classmethod
    def from_model(cls, member_trend) -> "MemberTrendDataResponse":
        """Create response from MemberTrendData model.

        Args:
            member_trend: MemberTrendData model instance

        Returns:
            MemberTrendDataResponse instance
        """
        return cls(
            team_member_id=member_trend.team_member_id,
            name=member_trend.name,
            average_for_period=member_trend.average_for_period,
            trend=member_trend.trend,
            mood_history=[
                MoodCheckInResponse.from_model(m) for m in member_trend.mood_history
            ],
        )


@dataclass
class HistoricalDataResponse:
    """Response model for historical mood data.

    Attributes:
        date_range: Date range of the data
        daily_averages: Daily average mood data
        member_trends: Member-specific trend data
    """

    date_range: dict
    daily_averages: list[TrendDataResponse]
    member_trends: list[MemberTrendDataResponse]

    @classmethod
    def from_model(cls, historical_data: HistoricalData) -> "HistoricalDataResponse":
        """Create response from HistoricalData model.

        Args:
            historical_data: HistoricalData model instance

        Returns:
            HistoricalDataResponse instance
        """
        return cls(
            date_range={
                "start": historical_data.date_range["start"].isoformat(),
                "end": historical_data.date_range["end"].isoformat(),
            },
            daily_averages=[
                TrendDataResponse.from_model(d) for d in historical_data.daily_averages
            ],
            member_trends=[
                MemberTrendDataResponse.from_model(m) for m in historical_data.member_trends
            ],
        )


# ============================================================================
# Alert Request/Response Models
# ============================================================================


@dataclass
class AlertsRequest:
    """Request model for getting alerts.

    Attributes:
        team_id: ID of the team
    """

    team_id: str

    def validate(self) -> None:
        """Validate request fields.

        Raises:
            ValueError: If any field is invalid
        """
        if not self.team_id or not isinstance(self.team_id, str):
            raise ValueError("team_id is required and must be a string")


@dataclass
class AlertsResponse:
    """Response model for alerts list.

    Attributes:
        team_id: Team identifier
        alerts: List of active alerts
    """

    team_id: str
    alerts: list[AlertResponse]
