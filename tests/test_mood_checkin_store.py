"""Tests for MoodCheckInStore."""

from datetime import date, datetime, timedelta

import pytest
from hypothesis import given, strategies as st

from src.models.mood_checkin import MoodCheckIn
from src.models.mood import Mood
from src.storage.mood_checkin_store import MoodCheckInStore


# Strategies for property-based testing
@st.composite
def mood_checkins(draw):
    """Generate valid mood check-ins."""
    team_member_id = draw(st.text(min_size=1, max_size=20))
    emoji = draw(st.sampled_from(Mood.get_all_emojis()))
    timestamp = draw(
        st.datetimes(
            min_value=datetime(2024, 1, 1),
            max_value=datetime(2024, 12, 31),
        )
    )
    return team_member_id, emoji, timestamp


class TestMoodCheckInStore:
    """Tests for MoodCheckInStore."""

    def setup_method(self):
        """Set up test fixtures."""
        self.store = MoodCheckInStore()
        self.team_id = "team-1"
        self.member_id = "member-1"
        self.today = date.today()

    def test_submit_mood_checkin_creates_new(self):
        """Test submitting a new mood check-in."""
        timestamp = datetime.combine(self.today, datetime.min.time())
        checkin = self.store.submit_mood_checkin(
            self.team_id, self.member_id, "😄", timestamp
        )

        assert checkin.team_member_id == self.member_id
        assert checkin.emoji == "😄"
        assert checkin.numeric_value == 5
        assert checkin.timestamp == timestamp

    def test_submit_mood_checkin_updates_existing(self):
        """Test that submitting twice on same day updates instead of creating new."""
        timestamp = datetime.combine(self.today, datetime.min.time())

        # First submission
        checkin1 = self.store.submit_mood_checkin(
            self.team_id, self.member_id, "😢", timestamp
        )
        checkin1_id = checkin1.id

        # Second submission same day
        checkin2 = self.store.submit_mood_checkin(
            self.team_id, self.member_id, "😄", timestamp
        )

        # Should be same check-in, updated
        assert checkin2.id == checkin1_id
        assert checkin2.emoji == "😄"
        assert checkin2.numeric_value == 5

    def test_submit_mood_checkin_invalid_emoji(self):
        """Test that invalid emoji raises ValueError."""
        timestamp = datetime.combine(self.today, datetime.min.time())
        with pytest.raises(ValueError):
            self.store.submit_mood_checkin(self.team_id, self.member_id, "🎉", timestamp)

    def test_update_mood_checkin(self):
        """Test updating a check-in by id."""
        timestamp = datetime.combine(self.today, datetime.min.time())
        checkin = self.store.submit_mood_checkin(
            self.team_id, self.member_id, "😢", timestamp
        )

        updated = self.store.update_mood_checkin(checkin.id, "😄")
        assert updated.id == checkin.id
        assert updated.emoji == "😄"
        assert updated.numeric_value == 5

    def test_update_mood_checkin_not_found(self):
        """Test updating non-existent check-in raises ValueError."""
        with pytest.raises(ValueError):
            self.store.update_mood_checkin("nonexistent", "😄")

    def test_get_today_checkin(self):
        """Test retrieving today's check-in."""
        timestamp = datetime.combine(self.today, datetime.min.time())
        checkin = self.store.submit_mood_checkin(
            self.team_id, self.member_id, "😄", timestamp
        )

        retrieved = self.store.get_today_checkin(self.member_id, self.today)
        assert retrieved is not None
        assert retrieved.id == checkin.id

    def test_get_today_checkin_not_found(self):
        """Test retrieving non-existent check-in returns None."""
        retrieved = self.store.get_today_checkin(self.member_id, self.today)
        assert retrieved is None

    def test_get_checkins_by_date(self):
        """Test retrieving all check-ins for a team on a date."""
        timestamp = datetime.combine(self.today, datetime.min.time())

        # Submit check-ins from multiple members
        checkin1 = self.store.submit_mood_checkin(
            self.team_id, "member-1", "😄", timestamp
        )
        checkin2 = self.store.submit_mood_checkin(
            self.team_id, "member-2", "😢", timestamp
        )

        checkins = self.store.get_checkins_by_date(self.team_id, self.today)
        assert len(checkins) == 2
        assert checkin1 in checkins
        assert checkin2 in checkins

    def test_get_checkins_by_date_empty(self):
        """Test retrieving check-ins for date with no submissions."""
        checkins = self.store.get_checkins_by_date(self.team_id, self.today)
        assert checkins == []

    def test_get_member_checkins_by_date_range(self):
        """Test retrieving check-ins for a member within date range."""
        base_date = datetime(2024, 1, 1)

        # Submit check-ins on different dates
        for i in range(5):
            timestamp = base_date + timedelta(days=i)
            self.store.submit_mood_checkin(
                self.team_id, self.member_id, "😄", timestamp
            )

        # Query range
        start = date(2024, 1, 2)
        end = date(2024, 1, 4)
        checkins = self.store.get_member_checkins_by_date_range(
            self.member_id, start, end
        )

        assert len(checkins) == 3
        assert all(start <= c.timestamp.date() <= end for c in checkins)

    def test_get_checkin_by_id(self):
        """Test retrieving check-in by id."""
        timestamp = datetime.combine(self.today, datetime.min.time())
        checkin = self.store.submit_mood_checkin(
            self.team_id, self.member_id, "😄", timestamp
        )

        retrieved = self.store.get_checkin_by_id(checkin.id)
        assert retrieved is not None
        assert retrieved.id == checkin.id

    def test_get_checkin_by_id_not_found(self):
        """Test retrieving non-existent check-in by id returns None."""
        retrieved = self.store.get_checkin_by_id("nonexistent")
        assert retrieved is None

    @given(mood_checkins())
    def test_submit_and_retrieve_round_trip(self, checkin_data):
        """Property 7: Mood Data Persistence.

        For any submitted mood check-in, querying the system after submission
        SHALL return the same mood data.

        **Validates: Requirements 1.3**
        """
        team_member_id, emoji, timestamp = checkin_data
        checkin_date = timestamp.date()

        # Submit check-in
        submitted = self.store.submit_mood_checkin(
            self.team_id, team_member_id, emoji, timestamp
        )

        # Retrieve by id
        retrieved_by_id = self.store.get_checkin_by_id(submitted.id)
        assert retrieved_by_id is not None
        assert retrieved_by_id.emoji == emoji
        assert retrieved_by_id.numeric_value == submitted.numeric_value

        # Retrieve by member and date
        retrieved_by_date = self.store.get_today_checkin(team_member_id, checkin_date)
        assert retrieved_by_date is not None
        assert retrieved_by_date.id == submitted.id

    @given(mood_checkins())
    def test_daily_uniqueness(self, checkin_data):
        """Property 5: Daily Check-In Uniqueness.

        For any team member on a given day, there SHALL be at most one mood
        check-in record (updates replace previous submissions, not create duplicates).

        **Validates: Requirements 1.4**
        """
        team_member_id, emoji1, timestamp = checkin_data
        checkin_date = timestamp.date()

        # Submit first check-in
        checkin1 = self.store.submit_mood_checkin(
            self.team_id, team_member_id, emoji1, timestamp
        )

        # Submit second check-in same day (different emoji)
        emoji2 = "😄" if emoji1 != "😄" else "😢"
        checkin2 = self.store.submit_mood_checkin(
            self.team_id, team_member_id, emoji2, timestamp
        )

        # Should be same check-in (updated)
        assert checkin1.id == checkin2.id

        # Verify only one check-in exists for this member on this date
        checkins = self.store.get_checkins_by_date(self.team_id, checkin_date)
        member_checkins = [c for c in checkins if c.team_member_id == team_member_id]
        assert len(member_checkins) == 1

    @given(mood_checkins())
    def test_checkin_association(self, checkin_data):
        """Property 6: Check-In Association.

        For any submitted mood check-in, the system SHALL correctly associate
        it with the submitting team member's identity.

        **Validates: Requirements 1.5**
        """
        team_member_id, emoji, timestamp = checkin_data

        # Submit check-in
        checkin = self.store.submit_mood_checkin(
            self.team_id, team_member_id, emoji, timestamp
        )

        # Verify association
        assert checkin.team_member_id == team_member_id

        # Retrieve and verify association is preserved
        retrieved = self.store.get_checkin_by_id(checkin.id)
        assert retrieved.team_member_id == team_member_id
