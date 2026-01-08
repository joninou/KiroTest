"""Storage layer for TeamMember data."""

from typing import Optional

from src.models.team_member import TeamMember


class TeamMemberStore:
    """In-memory store for team member data."""

    def __init__(self):
        """Initialize the store."""
        # Store members by id for quick lookup
        self._members_by_id: dict[str, TeamMember] = {}
        # Store members by team_id for team queries
        self._members_by_team: dict[str, list[TeamMember]] = {}

    def add_team_member(
        self, team_id: str, user_id: str, name: str, email: str
    ) -> TeamMember:
        """Add a new team member.

        Args:
            team_id: Team identifier
            user_id: User identifier
            name: Team member name
            email: Team member email

        Returns:
            Created TeamMember

        Raises:
            ValueError: If required fields are invalid
        """
        member = TeamMember(
            team_id=team_id,
            user_id=user_id,
            name=name,
            email=email,
        )

        # Store by id
        self._members_by_id[member.id] = member

        # Store by team
        if team_id not in self._members_by_team:
            self._members_by_team[team_id] = []
        self._members_by_team[team_id].append(member)

        return member

    def remove_team_member(self, team_member_id: str) -> None:
        """Remove a team member by deactivating them.

        Args:
            team_member_id: Team member identifier

        Raises:
            ValueError: If team member not found
        """
        if team_member_id not in self._members_by_id:
            raise ValueError(f"Team member not found: {team_member_id}")

        member = self._members_by_id[team_member_id]
        member.deactivate()

    def get_team_members(self, team_id: str) -> list[TeamMember]:
        """Get all team members (active and inactive) for a team.

        Args:
            team_id: Team identifier

        Returns:
            List of TeamMember objects
        """
        return self._members_by_team.get(team_id, [])

    def get_active_team_members(self, team_id: str) -> list[TeamMember]:
        """Get all active team members for a team.

        Args:
            team_id: Team identifier

        Returns:
            List of active TeamMember objects
        """
        members = self._members_by_team.get(team_id, [])
        return [m for m in members if m.is_active]

    def get_team_member_by_id(self, team_member_id: str) -> Optional[TeamMember]:
        """Get a team member by id.

        Args:
            team_member_id: Team member identifier

        Returns:
            TeamMember if exists, None otherwise
        """
        return self._members_by_id.get(team_member_id)

    def get_team_member_by_user_id(
        self, team_id: str, user_id: str
    ) -> Optional[TeamMember]:
        """Get a team member by user_id within a team.

        Args:
            team_id: Team identifier
            user_id: User identifier

        Returns:
            TeamMember if exists, None otherwise
        """
        members = self._members_by_team.get(team_id, [])
        for member in members:
            if member.user_id == user_id:
                return member
        return None

    def clear(self) -> None:
        """Clear all stored team members (for testing)."""
        self._members_by_id.clear()
        self._members_by_team.clear()
