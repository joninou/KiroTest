"""Tests for DashboardService."""

from datetime import date, datetime, timedelta

import pytest
from hypothesis import given, strategies as st

from src.models.mood import Mood
from src.services.dashboard_service import DashboardService
from src.services.team_mood_calculator import TeamMoodCalculator
from src.storage.alert_store import AlertStore
from src.storage.mood_checkin_store import MoodCheckInStore
from src.storage.team_member_store import TeamMemberStore


# Strategies for property-based testing
@st.composite
def date_range_with_checkins(draw):
    """Generate a date range and corresponding check-in data."""
    # Generate a date range (1-30 days)
    num_days = draw(st.integers(min_value=1, max_value=30))
    end_date = date.today()
    start_date = end_date - timedelta(days=num_days - 1)

    # Generate check-in data for each day
    daily_data = {}
    for i in range(num_days):
        current_date = start_date + timedelta(days=i)
        # Generate 1-5 mood values for this day
        num_moods = draw(st.integers(min_value=1, max_value=5))
        moods = draw(
            st.lists(
                st.sampled_from(Mood.get_all_numeric_values()),
                min_size=num_moods,
                max_size=num_moods,
            )
        )
        daily_data[current_date] = moods

    return start_date, end_date, daily_data


class TestDashboardService:
    """Tests for DashboardService."""

    def setup_method(self):
        """Set up test fixtures."""
        self.checkin_store = MoodCheckInStore()
        self.member_store = TeamMemberStore()
        self.alert_store = AlertStore()
        self.calculator = TeamMoodCalculator(self.checkin_store, self.member_store)
        self.dashboard = DashboardService(
            self.calculator, self.checkin_store, self.member_store, self.alert_store
        )
        self.team_id = "team-1"
        self.today = date.today()

    def test_get_dashboard_data_no_data(self):
        """Test dashboard with no team members or check-ins."""
        dashboard_data = self.dashboard.get_dashboard_data(self.team_id, self.today)

        assert dashboard_data.today_stats.team_id == self.team_id
        assert dashboard_data.today_stats.average_numeric == 0.0
        assert dashboard_data.team_members == []
        assert dashboard_data.active_alerts == []
        assert len(dashboard_data.seven_day_trend) == 7

    def test_get_dashboard_data_with_members_and_checkins(self):
        """Test dashboard with team members and check-ins."""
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

        dashboard_data = self.dashboard.get_dashboard_data(self.team_id, self.today)

        assert dashboard_data.today_stats.average_numeric == 3.0
        assert len(dashboard_data.team_members) == 2
        assert dashboard_data.team_members[0].name in ["John", "Jane"]
        assert dashboard_data.team_members[1].name in ["John", "Jane"]

    def test_get_dashboard_data_includes_active_alerts(self):
        """Test that dashboard includes active alerts."""
        # Add team member
        member = self.member_store.add_team_member(
            self.team_id, "user-1", "John", "john@example.com"
        )

        # Create an active alert
        alert = self.alert_store.create_alert(
            self.team_id,
            datetime.now(),
            current_average=2.5,
            below_threshold_count=1,
        )

        dashboard_data = self.dashboard.get_dashboard_data(self.team_id, self.today)

        assert len(dashboard_data.active_alerts) == 1
        assert dashboard_data.active_alerts[0].id == alert.id

    def test_get_dashboard_data_seven_day_trend(self):
        """Test that dashboard includes 7-day trend."""
        dashboard_data = self.dashboard.get_dashboard_data(self.team_id, self.today)

        assert len(dashboard_data.seven_day_trend) == 7
        # Verify dates are in descending order (most recent first)
        for i in range(len(dashboard_data.seven_day_trend) - 1):
            assert (
                dashboard_data.seven_day_trend[i].date
                > dashboard_data.seven_day_trend[i + 1].date
            )

    def test_get_historical_data_single_day(self):
        """Test historical data for a single day."""
        # Add team member
        member = self.member_store.add_team_member(
            self.team_id, "user-1", "John", "john@example.com"
        )

        # Submit check-in
        timestamp = datetime.combine(self.today, datetime.min.time())
        self.checkin_store.submit_mood_checkin(
            self.team_id, member.id, "😄", timestamp  # 5
        )

        historical_data = self.dashboard.get_historical_data(
            self.team_id, self.today, self.today
        )

        assert historical_data.date_range["start"] == self.today
        assert historical_data.date_range["end"] == self.today
        assert len(historical_data.daily_averages) == 1
        assert historical_data.daily_averages[0].average_numeric == 5.0

    def test_get_historical_data_date_range(self):
        """Test historical data for a date range."""
        # Add team member
        member = self.member_store.add_team_member(
            self.team_id, "user-1", "John", "john@example.com"
        )

        # Submit check-ins for 3 days
        for i in range(3):
            current_date = self.today - timedelta(days=i)
            timestamp = datetime.combine(current_date, datetime.min.time())
            emoji = "😄" if i == 0 else "😐" if i == 1 else "😢"
            self.checkin_store.submit_mood_checkin(
                self.team_id, member.id, emoji, timestamp
            )

        start_date = self.today - timedelta(days=2)
        historical_data = self.dashboard.get_historical_data(
            self.team_id, start_date, self.today
        )

        assert len(historical_data.daily_averages) == 3
        # Verify chronological order (oldest first)
        assert historical_data.daily_averages[0].date == start_date
        assert historical_data.daily_averages[-1].date == self.today

    def test_get_historical_data_member_trends(self):
        """Test that historical data includes member trends."""
        # Add team member
        member = self.member_store.add_team_member(
            self.team_id, "user-1", "John", "john@example.com"
        )

        # Submit check-ins for 5 days with improving trend
        for i in range(5):
            current_date = self.today - timedelta(days=4 - i)
            timestamp = datetime.combine(current_date, datetime.min.time())
            # Improving trend: 1, 2, 3, 4, 5
            emoji = MoodConverter.numeric_to_emoji(i + 1)
            self.checkin_store.submit_mood_checkin(
                self.team_id, member.id, emoji, timestamp
            )

        start_date = self.today - timedelta(days=4)
        historical_data = self.dashboard.get_historical_data(
            self.team_id, start_date, self.today
        )

        assert len(historical_data.member_trends) == 1
        member_trend = historical_data.member_trends[0]
        assert member_trend.team_member_id == member.id
        assert member_trend.name == "John"
        assert member_trend.trend == "improving"

    def test_get_historical_data_invalid_date_range(self):
        """Test historical data with invalid date range."""
        start_date = self.today
        end_date = self.today - timedelta(days=1)

        with pytest.raises(ValueError, match="start_date must be before or equal to end_date"):
            self.dashboard.get_historical_data(self.team_id, start_date, end_date)

    def test_consecutive_low_days_calculation(self):
        """Test calculation of consecutive low mood days."""
        # Add team member
        member = self.member_store.add_team_member(
            self.team_id, "user-1", "John", "john@example.com"
        )

        # Submit low moods for 3 consecutive days
        for i in range(3):
            current_date = self.today - timedelta(days=2 - i)
            timestamp = datetime.combine(current_date, datetime.min.time())
            self.checkin_store.submit_mood_checkin(
                self.team_id, member.id, "😢", timestamp  # 1 (below 3.0)
            )

        dashboard_data = self.dashboard.get_dashboard_data(self.team_id, self.today)

        # Should have one team member with 3 consecutive low days
        assert len(dashboard_data.team_members) == 1
        assert dashboard_data.team_members[0].consecutive_low_days == 3

    @given(date_range_with_checkins())
    def test_historical_data_consistency(self, data):
        """Property 10: Historical Data Consistency.

        For any date range query, the returned historical mood data SHALL
        match the aggregated daily averages calculated from individual
        check-ins for that period.

        **Validates: Requirements 6.1, 6.2**
        """
        # Clear stores for fresh test
        self.checkin_store.clear()
        self.member_store.clear()

        start_date, end_date, daily_data = data

        # Add team members (one per day's worth of data)
        member_ids = []
        for i in range(max(len(moods) for moods in daily_data.values())):
            member = self.member_store.add_team_member(
                self.team_id, f"user-{i}", f"Member {i}", f"member{i}@example.com"
            )
            member_ids.append(member.id)

        # Submit check-ins according to generated data
        for current_date, moods in daily_data.items():
            timestamp = datetime.combine(current_date, datetime.min.time())
            for member_id, mood_value in zip(member_ids, moods):
                emoji = MoodConverter.numeric_to_emoji(mood_value)
                self.checkin_store.submit_mood_checkin(
                    self.team_id, member_id, emoji, timestamp
                )

        # Get historical data
        historical_data = self.dashboard.get_historical_data(
            self.team_id, start_date, end_date
        )

        # Verify consistency: each daily average should match calculated average
        for daily_average in historical_data.daily_averages:
            # Recalculate average for this date
            expected_stats = self.calculator.calculate_daily_average(
                self.team_id, daily_average.date
            )

            # Verify the returned data matches
            assert daily_average.average_numeric == expected_stats.average_numeric
            assert daily_average.average_emoji == expected_stats.average_emoji
            assert daily_average.submission_count == expected_stats.total_submissions


# Import MoodConverter for the property test
from src.services.mood_converter import MoodConverter
