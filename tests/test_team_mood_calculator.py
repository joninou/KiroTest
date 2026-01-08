"""Tests for TeamMoodCalculator service."""

from datetime import date, datetime, timedelta

import pytest
from hypothesis import given, strategies as st

from src.models.mood import Mood
from src.services.team_mood_calculator import TeamMoodCalculator
from src.storage.mood_checkin_store import MoodCheckInStore
from src.storage.team_member_store import TeamMemberStore


# Strategies for property-based testing
@st.composite
def mood_values_for_team(draw):
    """Generate valid mood values for team members."""
    # Generate 1-5 mood values for team members
    num_members = draw(st.integers(min_value=1, max_value=10))
    moods = draw(
        st.lists(
            st.sampled_from(Mood.get_all_numeric_values()),
            min_size=num_members,
            max_size=num_members,
        )
    )
    return moods


class TestTeamMoodCalculator:
    """Tests for TeamMoodCalculator service."""

    def setup_method(self):
        """Set up test fixtures."""
        self.checkin_store = MoodCheckInStore()
        self.member_store = TeamMemberStore()
        self.calculator = TeamMoodCalculator(self.checkin_store, self.member_store)
        self.team_id = "team-1"
        self.today = date.today()

    def test_calculate_daily_average_no_submissions(self):
        """Test calculating average with no submissions."""
        # Add team members but no check-ins
        self.member_store.add_team_member(self.team_id, "user-1", "John", "john@example.com")
        self.member_store.add_team_member(self.team_id, "user-2", "Jane", "jane@example.com")

        stats = self.calculator.calculate_daily_average(self.team_id, self.today)

        assert stats.team_id == self.team_id
        assert stats.date == self.today
        assert stats.average_numeric == 0.0
        assert stats.average_emoji == ""
        assert stats.total_submissions == 0
        assert stats.total_team_members == 2
        assert stats.missing_submissions == 2
        assert stats.below_threshold_count == 0

    def test_calculate_daily_average_all_submissions(self):
        """Test calculating average with all members submitting."""
        # Add team members
        member1 = self.member_store.add_team_member(
            self.team_id, "user-1", "John", "john@example.com"
        )
        member2 = self.member_store.add_team_member(
            self.team_id, "user-2", "Jane", "jane@example.com"
        )

        # Submit check-ins
        timestamp = datetime.combine(self.today, datetime.min.time())
        self.checkin_store.submit_mood_checkin(
            self.team_id, member1.id, "😄", timestamp  # 5
        )
        self.checkin_store.submit_mood_checkin(
            self.team_id, member2.id, "😢", timestamp  # 1
        )

        stats = self.calculator.calculate_daily_average(self.team_id, self.today)

        assert stats.total_submissions == 2
        assert stats.total_team_members == 2
        assert stats.missing_submissions == 0
        assert stats.average_numeric == 3.0  # (5 + 1) / 2
        assert stats.average_emoji == "😐"  # 3 maps to neutral
        assert stats.below_threshold_count == 1  # Only member with 1 is below 3.0

    def test_calculate_daily_average_partial_submissions(self):
        """Test calculating average with partial submissions."""
        # Add team members
        member1 = self.member_store.add_team_member(
            self.team_id, "user-1", "John", "john@example.com"
        )
        member2 = self.member_store.add_team_member(
            self.team_id, "user-2", "Jane", "jane@example.com"
        )
        member3 = self.member_store.add_team_member(
            self.team_id, "user-3", "Bob", "bob@example.com"
        )

        # Only 2 members submit
        timestamp = datetime.combine(self.today, datetime.min.time())
        self.checkin_store.submit_mood_checkin(
            self.team_id, member1.id, "😄", timestamp  # 5
        )
        self.checkin_store.submit_mood_checkin(
            self.team_id, member2.id, "😄", timestamp  # 5
        )

        stats = self.calculator.calculate_daily_average(self.team_id, self.today)

        assert stats.total_submissions == 2
        assert stats.total_team_members == 3
        assert stats.missing_submissions == 1
        assert stats.average_numeric == 5.0
        assert stats.average_emoji == "😄"
        assert stats.below_threshold_count == 0

    def test_calculate_daily_average_below_threshold_count(self):
        """Test counting members below threshold."""
        # Add team members
        member1 = self.member_store.add_team_member(
            self.team_id, "user-1", "John", "john@example.com"
        )
        member2 = self.member_store.add_team_member(
            self.team_id, "user-2", "Jane", "jane@example.com"
        )
        member3 = self.member_store.add_team_member(
            self.team_id, "user-3", "Bob", "bob@example.com"
        )

        # Submit check-ins with various moods
        timestamp = datetime.combine(self.today, datetime.min.time())
        self.checkin_store.submit_mood_checkin(
            self.team_id, member1.id, "😢", timestamp  # 1 (below 3.0)
        )
        self.checkin_store.submit_mood_checkin(
            self.team_id, member2.id, "😕", timestamp  # 2 (below 3.0)
        )
        self.checkin_store.submit_mood_checkin(
            self.team_id, member3.id, "😐", timestamp  # 3 (not below 3.0)
        )

        stats = self.calculator.calculate_daily_average(self.team_id, self.today)

        assert stats.below_threshold_count == 2

    def test_identify_low_mood_members_empty(self):
        """Test identifying low mood members with no submissions."""
        # Add team members but no check-ins
        self.member_store.add_team_member(self.team_id, "user-1", "John", "john@example.com")

        low_mood_members = self.calculator.identify_low_mood_members(
            self.team_id, self.today
        )

        assert low_mood_members == []

    def test_identify_low_mood_members_none_below_threshold(self):
        """Test identifying low mood members when none are below threshold."""
        # Add team members
        member1 = self.member_store.add_team_member(
            self.team_id, "user-1", "John", "john@example.com"
        )
        member2 = self.member_store.add_team_member(
            self.team_id, "user-2", "Jane", "jane@example.com"
        )

        # Submit check-ins above threshold
        timestamp = datetime.combine(self.today, datetime.min.time())
        self.checkin_store.submit_mood_checkin(
            self.team_id, member1.id, "😄", timestamp  # 5
        )
        self.checkin_store.submit_mood_checkin(
            self.team_id, member2.id, "🙂", timestamp  # 4
        )

        low_mood_members = self.calculator.identify_low_mood_members(
            self.team_id, self.today
        )

        assert low_mood_members == []

    def test_identify_low_mood_members_some_below_threshold(self):
        """Test identifying low mood members when some are below threshold."""
        # Add team members
        member1 = self.member_store.add_team_member(
            self.team_id, "user-1", "John", "john@example.com"
        )
        member2 = self.member_store.add_team_member(
            self.team_id, "user-2", "Jane", "jane@example.com"
        )
        member3 = self.member_store.add_team_member(
            self.team_id, "user-3", "Bob", "bob@example.com"
        )

        # Submit check-ins
        timestamp = datetime.combine(self.today, datetime.min.time())
        self.checkin_store.submit_mood_checkin(
            self.team_id, member1.id, "😢", timestamp  # 1 (below 3.0)
        )
        self.checkin_store.submit_mood_checkin(
            self.team_id, member2.id, "😕", timestamp  # 2 (below 3.0)
        )
        self.checkin_store.submit_mood_checkin(
            self.team_id, member3.id, "😄", timestamp  # 5 (above 3.0)
        )

        low_mood_members = self.calculator.identify_low_mood_members(
            self.team_id, self.today
        )

        assert len(low_mood_members) == 2
        assert member1 in low_mood_members
        assert member2 in low_mood_members
        assert member3 not in low_mood_members

    def test_identify_low_mood_members_custom_threshold(self):
        """Test identifying low mood members with custom threshold."""
        # Add team members
        member1 = self.member_store.add_team_member(
            self.team_id, "user-1", "John", "john@example.com"
        )
        member2 = self.member_store.add_team_member(
            self.team_id, "user-2", "Jane", "jane@example.com"
        )

        # Submit check-ins
        timestamp = datetime.combine(self.today, datetime.min.time())
        self.checkin_store.submit_mood_checkin(
            self.team_id, member1.id, "😐", timestamp  # 3
        )
        self.checkin_store.submit_mood_checkin(
            self.team_id, member2.id, "🙂", timestamp  # 4
        )

        # With threshold 4.0, member1 should be below
        low_mood_members = self.calculator.identify_low_mood_members(
            self.team_id, self.today, threshold=4.0
        )

        assert len(low_mood_members) == 1
        assert member1 in low_mood_members

    @given(mood_values_for_team())
    def test_team_mood_average_calculation(self, mood_values: list[int]):
        """Property 2: Team Mood Average Calculation.

        For any set of team member mood check-ins for a given day, the
        calculated team mood average SHALL be the arithmetic mean of all
        numeric mood values.

        **Validates: Requirements 3.2, 3.3**
        """
        # Clear stores for fresh test
        self.checkin_store.clear()
        self.member_store.clear()

        # Add team members
        member_ids = []
        for i, mood_value in enumerate(mood_values):
            member = self.member_store.add_team_member(
                self.team_id, f"user-{i}", f"Member {i}", f"member{i}@example.com"
            )
            member_ids.append(member.id)

        # Submit check-ins
        timestamp = datetime.combine(self.today, datetime.min.time())
        for member_id, mood_value in zip(member_ids, mood_values):
            emoji = MoodConverter.numeric_to_emoji(mood_value)
            self.checkin_store.submit_mood_checkin(
                self.team_id, member_id, emoji, timestamp
            )

        # Calculate average
        stats = self.calculator.calculate_daily_average(self.team_id, self.today)

        # Verify arithmetic mean
        expected_average = sum(mood_values) / len(mood_values)
        assert stats.average_numeric == expected_average
        assert stats.total_submissions == len(mood_values)
        assert stats.missing_submissions == 0


# Import MoodConverter for the property test
from src.services.mood_converter import MoodConverter
