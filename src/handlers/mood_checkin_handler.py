"""Handler for mood check-in API endpoints."""

from datetime import date, datetime, timezone

from src.handlers.request_response_models import (
    MoodCheckInResponse,
    SubmitMoodRequest,
)
from src.models.mood_checkin import MoodCheckIn
from src.storage.mood_checkin_store import MoodCheckInStore
from src.storage.team_member_store import TeamMemberStore


class MoodCheckInHandler:
    """Handler for mood check-in operations."""

    def __init__(
        self,
        checkin_store: MoodCheckInStore,
        member_store: TeamMemberStore,
    ):
        """Initialize the mood check-in handler.

        Args:
            checkin_store: Store for mood check-ins
            member_store: Store for team members
        """
        self.checkin_store = checkin_store
        self.member_store = member_store

    def submit_mood_checkin(self, request: SubmitMoodRequest) -> MoodCheckInResponse:
        """Submit or update a mood check-in.

        Handles POST /api/mood/checkin requests. If a check-in already exists
        for the team member on the given date, it updates the existing one.
        Otherwise, creates a new check-in.

        Args:
            request: SubmitMoodRequest with mood data

        Returns:
            MoodCheckInResponse with the created/updated check-in

        Raises:
            ValueError: If validation fails or team member not found

        **Validates: Requirements 1.1, 1.2, 1.3, 1.4**
        """
        # Validate request
        request.validate()

        # Verify team member exists
        team_member = self.member_store.get_team_member_by_id(request.team_member_id)
        if team_member is None:
            raise ValueError(f"Team member not found: {request.team_member_id}")

        # Parse timestamp
        timestamp = datetime.fromisoformat(request.timestamp)

        # Get the date from the timestamp
        checkin_date = timestamp.date()

        # Check if check-in already exists for this team member on this date
        existing_checkin = self.checkin_store.get_today_checkin(
            request.team_member_id, checkin_date
        )

        if existing_checkin:
            # Update existing check-in
            existing_checkin.update_emoji(request.emoji)
            existing_checkin.timestamp = timestamp
            updated_checkin = self.checkin_store.update_mood_checkin(
                existing_checkin.id, request.emoji
            )
            return MoodCheckInResponse.from_model(updated_checkin)
        else:
            # Create new check-in
            new_checkin = MoodCheckIn(
                team_member_id=request.team_member_id,
                emoji=request.emoji,
                timestamp=timestamp,
            )
            created_checkin = self.checkin_store.submit_mood_checkin(
                team_member.team_id, request.team_member_id, request.emoji, timestamp
            )
            return MoodCheckInResponse.from_model(created_checkin)

    def get_today_checkin(
        self, team_member_id: str, target_date: date = None
    ) -> MoodCheckInResponse:
        """Get today's check-in for a team member.

        Handles GET /api/mood/today requests.

        Args:
            team_member_id: ID of the team member
            target_date: Date to get check-in for (defaults to today)

        Returns:
            MoodCheckInResponse with the check-in data

        Raises:
            ValueError: If team member not found or no check-in exists

        **Validates: Requirements 1.1, 1.3**
        """
        # Verify team member exists
        team_member = self.member_store.get_team_member_by_id(team_member_id)
        if team_member is None:
            raise ValueError(f"Team member not found: {team_member_id}")

        # Use today's date if not specified
        if target_date is None:
            target_date = date.today()

        # Get check-in
        checkin = self.checkin_store.get_today_checkin(team_member_id, target_date)

        if checkin is None:
            raise ValueError(
                f"No mood check-in found for team member {team_member_id} on {target_date}"
            )

        return MoodCheckInResponse.from_model(checkin)
