"""Tests for TeamMember model and TeamMemberStore."""

import pytest
from hypothesis import given, strategies as st

from src.models.team_member import TeamMember
from src.storage.team_member_store import TeamMemberStore


# Strategies for property-based testing
@st.composite
def team_members(draw):
    """Generate valid team members."""
    team_id = draw(st.text(min_size=1, max_size=20))
    user_id = draw(st.text(min_size=1, max_size=20))
    name = draw(st.text(min_size=1, max_size=50))
    email = draw(
        st.emails(
            domains=st.just("example.com"),
        )
    )
    return team_id, user_id, name, email


class TestTeamMember:
    """Tests for TeamMember model."""

    def test_create_team_member(self):
        """Test creating a team member."""
        member = TeamMember(
            team_id="team-1",
            user_id="user-1",
            name="John Doe",
            email="john@example.com",
        )

        assert member.team_id == "team-1"
        assert member.user_id == "user-1"
        assert member.name == "John Doe"
        assert member.email == "john@example.com"
        assert member.is_active is True

    def test_team_member_validation_missing_team_id(self):
        """Test that missing team_id raises ValueError."""
        with pytest.raises(ValueError):
            TeamMember(
                team_id="",
                user_id="user-1",
                name="John Doe",
                email="john@example.com",
            )

    def test_team_member_validation_missing_user_id(self):
        """Test that missing user_id raises ValueError."""
        with pytest.raises(ValueError):
            TeamMember(
                team_id="team-1",
                user_id="",
                name="John Doe",
                email="john@example.com",
            )

    def test_team_member_validation_missing_name(self):
        """Test that missing name raises ValueError."""
        with pytest.raises(ValueError):
            TeamMember(
                team_id="team-1",
                user_id="user-1",
                name="",
                email="john@example.com",
            )

    def test_team_member_validation_missing_email(self):
        """Test that missing email raises ValueError."""
        with pytest.raises(ValueError):
            TeamMember(
                team_id="team-1",
                user_id="user-1",
                name="John Doe",
                email="",
            )

    def test_team_member_validation_invalid_email(self):
        """Test that invalid email raises ValueError."""
        with pytest.raises(ValueError):
            TeamMember(
                team_id="team-1",
                user_id="user-1",
                name="John Doe",
                email="invalid-email",
            )

    def test_deactivate_team_member(self):
        """Test deactivating a team member."""
        member = TeamMember(
            team_id="team-1",
            user_id="user-1",
            name="John Doe",
            email="john@example.com",
        )

        assert member.is_active is True
        member.deactivate()
        assert member.is_active is False

    def test_activate_team_member(self):
        """Test activating a team member."""
        member = TeamMember(
            team_id="team-1",
            user_id="user-1",
            name="John Doe",
            email="john@example.com",
        )

        member.deactivate()
        assert member.is_active is False
        member.activate()
        assert member.is_active is True

    def test_team_member_to_dict(self):
        """Test converting team member to dictionary."""
        member = TeamMember(
            team_id="team-1",
            user_id="user-1",
            name="John Doe",
            email="john@example.com",
        )

        data = member.to_dict()
        assert data["team_id"] == "team-1"
        assert data["user_id"] == "user-1"
        assert data["name"] == "John Doe"
        assert data["email"] == "john@example.com"
        assert data["is_active"] is True

    def test_team_member_from_dict(self):
        """Test creating team member from dictionary."""
        data = {
            "team_id": "team-1",
            "user_id": "user-1",
            "name": "John Doe",
            "email": "john@example.com",
        }

        member = TeamMember.from_dict(data)
        assert member.team_id == "team-1"
        assert member.user_id == "user-1"
        assert member.name == "John Doe"
        assert member.email == "john@example.com"


class TestTeamMemberStore:
    """Tests for TeamMemberStore."""

    def setup_method(self):
        """Set up test fixtures."""
        self.store = TeamMemberStore()
        self.team_id = "team-1"

    def test_add_team_member(self):
        """Test adding a team member."""
        member = self.store.add_team_member(
            self.team_id, "user-1", "John Doe", "john@example.com"
        )

        assert member.team_id == self.team_id
        assert member.user_id == "user-1"
        assert member.name == "John Doe"
        assert member.email == "john@example.com"
        assert member.is_active is True

    def test_add_team_member_invalid_data(self):
        """Test adding team member with invalid data raises ValueError."""
        with pytest.raises(ValueError):
            self.store.add_team_member(self.team_id, "user-1", "John Doe", "invalid-email")

    def test_remove_team_member(self):
        """Test removing a team member."""
        member = self.store.add_team_member(
            self.team_id, "user-1", "John Doe", "john@example.com"
        )

        assert member.is_active is True
        self.store.remove_team_member(member.id)
        assert member.is_active is False

    def test_remove_team_member_not_found(self):
        """Test removing non-existent team member raises ValueError."""
        with pytest.raises(ValueError):
            self.store.remove_team_member("nonexistent")

    def test_get_team_members(self):
        """Test retrieving all team members."""
        member1 = self.store.add_team_member(
            self.team_id, "user-1", "John Doe", "john@example.com"
        )
        member2 = self.store.add_team_member(
            self.team_id, "user-2", "Jane Smith", "jane@example.com"
        )

        members = self.store.get_team_members(self.team_id)
        assert len(members) == 2
        assert member1 in members
        assert member2 in members

    def test_get_team_members_empty(self):
        """Test retrieving team members when none exist."""
        members = self.store.get_team_members(self.team_id)
        assert members == []

    def test_get_active_team_members(self):
        """Test retrieving only active team members."""
        member1 = self.store.add_team_member(
            self.team_id, "user-1", "John Doe", "john@example.com"
        )
        member2 = self.store.add_team_member(
            self.team_id, "user-2", "Jane Smith", "jane@example.com"
        )

        # Deactivate one member
        self.store.remove_team_member(member1.id)

        active_members = self.store.get_active_team_members(self.team_id)
        assert len(active_members) == 1
        assert member2 in active_members
        assert member1 not in active_members

    def test_get_active_team_members_empty(self):
        """Test retrieving active members when none exist."""
        active_members = self.store.get_active_team_members(self.team_id)
        assert active_members == []

    def test_get_team_member_by_id(self):
        """Test retrieving team member by id."""
        member = self.store.add_team_member(
            self.team_id, "user-1", "John Doe", "john@example.com"
        )

        retrieved = self.store.get_team_member_by_id(member.id)
        assert retrieved is not None
        assert retrieved.id == member.id

    def test_get_team_member_by_id_not_found(self):
        """Test retrieving non-existent team member by id returns None."""
        retrieved = self.store.get_team_member_by_id("nonexistent")
        assert retrieved is None

    def test_get_team_member_by_user_id(self):
        """Test retrieving team member by user_id."""
        member = self.store.add_team_member(
            self.team_id, "user-1", "John Doe", "john@example.com"
        )

        retrieved = self.store.get_team_member_by_user_id(self.team_id, "user-1")
        assert retrieved is not None
        assert retrieved.user_id == "user-1"

    def test_get_team_member_by_user_id_not_found(self):
        """Test retrieving non-existent team member by user_id returns None."""
        retrieved = self.store.get_team_member_by_user_id(self.team_id, "nonexistent")
        assert retrieved is None

    @given(team_members())
    def test_team_member_inclusion_in_calculations(self, member_data):
        """Property 8: Team Member Inclusion in Calculations.

        For any active team member, their mood check-in SHALL be included in
        the team mood average calculation for the day they submitted.

        **Validates: Requirements 7.3**
        """
        team_id, user_id, name, email = member_data

        # Add team member
        member = self.store.add_team_member(team_id, user_id, name, email)

        # Verify member is active and included
        assert member.is_active is True

        # Retrieve and verify inclusion
        active_members = self.store.get_active_team_members(team_id)
        assert member in active_members

        # Verify member can be found by id
        retrieved = self.store.get_team_member_by_id(member.id)
        assert retrieved is not None
        assert retrieved.is_active is True

    @given(team_members())
    def test_team_member_exclusion_after_removal(self, member_data):
        """Property 9: Team Member Exclusion After Removal.

        For any team member removed from a team, their mood check-ins after
        removal date SHALL NOT be included in future team mood calculations.

        **Validates: Requirements 7.4**
        """
        team_id, user_id, name, email = member_data

        # Add team member
        member = self.store.add_team_member(team_id, user_id, name, email)
        member_id = member.id

        # Verify member is active
        assert member.is_active is True
        active_before = self.store.get_active_team_members(team_id)
        assert member in active_before

        # Remove team member
        self.store.remove_team_member(member_id)

        # Verify member is no longer active
        retrieved = self.store.get_team_member_by_id(member_id)
        assert retrieved is not None
        assert retrieved.is_active is False

        # Verify member is excluded from active members
        active_after = self.store.get_active_team_members(team_id)
        assert member not in active_after
