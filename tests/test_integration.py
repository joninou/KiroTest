"""Integration tests for end-to-end flows and component interactions.

These tests verify that all components work together correctly through
complete workflows: submitting moods, calculating averages, triggering alerts,
and retrieving dashboard data.

**Validates: Requirements 1.1, 3.1, 4.1, 5.1, 6.1**
"""

import pytest
from datetime import date, datetime, timezone, timedelta

from src.app import Application, reset_app
from src.handlers.request_response_models import (
    SubmitMoodRequest,
    DashboardRequest,
    HistoricalDataRequest,
    AlertsRequest,
)


class TestIntegrationMoodSubmissionToAlert:
    """Integration tests for mood submission → average calculation → alert triggering."""

    def setup_method(self):
        """Set up test fixtures."""
        reset_app()
        self.app = Application()

    def test_submit_mood_and_calculate_average(self):
        """Test submitting moods and calculating team average.

        Flow:
        1. Add team members to a team
        2. Submit moods for each member
        3. Calculate team average
        4. Verify average is correct

        **Validates: Requirements 1.1, 3.1**
        """
        team_id = "team-1"
        today = date.today()

        # Add team members
        member1 = self.app.get_team_member_store().add_team_member(
            team_id=team_id,
            user_id="user-1",
            name="Alice",
            email="alice@example.com",
        )
        member2 = self.app.get_team_member_store().add_team_member(
            team_id=team_id,
            user_id="user-2",
            name="Bob",
            email="bob@example.com",
        )

        # Submit moods
        timestamp1 = datetime.combine(today, datetime.min.time(), tzinfo=timezone.utc)
        request1 = SubmitMoodRequest(
            team_member_id=member1.id,
            emoji="😄",  # 5
            timestamp=timestamp1.isoformat(),
        )
        response1 = self.app.get_mood_checkin_handler().submit_mood_checkin(request1)
        assert response1.numeric_value == 5

        timestamp2 = datetime.combine(today, datetime.min.time(), tzinfo=timezone.utc)
        request2 = SubmitMoodRequest(
            team_member_id=member2.id,
            emoji="😐",  # 3
            timestamp=timestamp2.isoformat(),
        )
        response2 = self.app.get_mood_checkin_handler().submit_mood_checkin(request2)
        assert response2.numeric_value == 3

        # Calculate average
        stats = self.app.get_team_mood_calculator().calculate_daily_average(
            team_id, today
        )

        # Verify average (5 + 3) / 2 = 4
        assert stats.average_numeric == 4.0
        assert stats.total_submissions == 2
        assert stats.total_team_members == 2
        assert stats.missing_submissions == 0

    def test_submit_mood_trigger_alert_on_low_average(self):
        """Test that alert is triggered when team mood drops below threshold.

        Flow:
        1. Add team members
        2. Submit low moods (average < 3.0)
        3. Calculate average
        4. Trigger alert
        5. Verify alert is created

        **Validates: Requirements 1.1, 3.1, 4.1**
        """
        team_id = "team-1"
        today = date.today()

        # Add team members
        member1 = self.app.get_team_member_store().add_team_member(
            team_id=team_id,
            user_id="user-1",
            name="Alice",
            email="alice@example.com",
        )
        member2 = self.app.get_team_member_store().add_team_member(
            team_id=team_id,
            user_id="user-2",
            name="Bob",
            email="bob@example.com",
        )

        # Submit low moods
        timestamp1 = datetime.combine(today, datetime.min.time(), tzinfo=timezone.utc)
        request1 = SubmitMoodRequest(
            team_member_id=member1.id,
            emoji="😢",  # 1
            timestamp=timestamp1.isoformat(),
        )
        self.app.get_mood_checkin_handler().submit_mood_checkin(request1)

        timestamp2 = datetime.combine(today, datetime.min.time(), tzinfo=timezone.utc)
        request2 = SubmitMoodRequest(
            team_member_id=member2.id,
            emoji="😕",  # 2
            timestamp=timestamp2.isoformat(),
        )
        self.app.get_mood_checkin_handler().submit_mood_checkin(request2)

        # Calculate average
        stats = self.app.get_team_mood_calculator().calculate_daily_average(
            team_id, today
        )

        # Average should be (1 + 2) / 2 = 1.5
        assert stats.average_numeric == 1.5

        # Trigger alert
        alert = self.app.get_alert_manager().check_and_trigger_alert(
            team_id, stats.average_numeric
        )

        # Verify alert was created
        assert alert is not None
        assert alert.team_id == team_id
        assert alert.current_average == 1.5
        assert alert.status == "active"

    def test_submit_mood_no_alert_on_high_average(self):
        """Test that alert is not triggered when team mood is above threshold.

        Flow:
        1. Add team members
        2. Submit high moods (average >= 3.0)
        3. Calculate average
        4. Try to trigger alert
        5. Verify no alert is created

        **Validates: Requirements 1.1, 3.1, 4.1**
        """
        team_id = "team-1"
        today = date.today()

        # Add team members
        member1 = self.app.get_team_member_store().add_team_member(
            team_id=team_id,
            user_id="user-1",
            name="Alice",
            email="alice@example.com",
        )
        member2 = self.app.get_team_member_store().add_team_member(
            team_id=team_id,
            user_id="user-2",
            name="Bob",
            email="bob@example.com",
        )

        # Submit high moods
        timestamp1 = datetime.combine(today, datetime.min.time(), tzinfo=timezone.utc)
        request1 = SubmitMoodRequest(
            team_member_id=member1.id,
            emoji="😄",  # 5
            timestamp=timestamp1.isoformat(),
        )
        self.app.get_mood_checkin_handler().submit_mood_checkin(request1)

        timestamp2 = datetime.combine(today, datetime.min.time(), tzinfo=timezone.utc)
        request2 = SubmitMoodRequest(
            team_member_id=member2.id,
            emoji="🙂",  # 4
            timestamp=timestamp2.isoformat(),
        )
        self.app.get_mood_checkin_handler().submit_mood_checkin(request2)

        # Calculate average
        stats = self.app.get_team_mood_calculator().calculate_daily_average(
            team_id, today
        )

        # Average should be (5 + 4) / 2 = 4.5
        assert stats.average_numeric == 4.5

        # Try to trigger alert
        alert = self.app.get_alert_manager().check_and_trigger_alert(
            team_id, stats.average_numeric
        )

        # Verify no alert was created
        assert alert is None


class TestIntegrationDashboardDataAggregation:
    """Integration tests for dashboard data aggregation."""

    def setup_method(self):
        """Set up test fixtures."""
        reset_app()
        self.app = Application()

    def test_get_dashboard_data_with_moods_and_alerts(self):
        """Test retrieving complete dashboard data.

        Flow:
        1. Add team members
        2. Submit moods
        3. Trigger alert if needed
        4. Get dashboard data
        5. Verify all components are present

        **Validates: Requirements 5.1, 5.2, 5.3, 5.4, 5.5**
        """
        team_id = "team-1"
        today = date.today()

        # Add team members
        member1 = self.app.get_team_member_store().add_team_member(
            team_id=team_id,
            user_id="user-1",
            name="Alice",
            email="alice@example.com",
        )
        member2 = self.app.get_team_member_store().add_team_member(
            team_id=team_id,
            user_id="user-2",
            name="Bob",
            email="bob@example.com",
        )

        # Submit moods
        timestamp1 = datetime.combine(today, datetime.min.time(), tzinfo=timezone.utc)
        request1 = SubmitMoodRequest(
            team_member_id=member1.id,
            emoji="😢",  # 1
            timestamp=timestamp1.isoformat(),
        )
        self.app.get_mood_checkin_handler().submit_mood_checkin(request1)

        timestamp2 = datetime.combine(today, datetime.min.time(), tzinfo=timezone.utc)
        request2 = SubmitMoodRequest(
            team_member_id=member2.id,
            emoji="😕",  # 2
            timestamp=timestamp2.isoformat(),
        )
        self.app.get_mood_checkin_handler().submit_mood_checkin(request2)

        # Trigger alert
        stats = self.app.get_team_mood_calculator().calculate_daily_average(
            team_id, today
        )
        self.app.get_alert_manager().check_and_trigger_alert(
            team_id, stats.average_numeric
        )

        # Get dashboard data
        dashboard_request = DashboardRequest(team_id=team_id)
        dashboard_response = self.app.get_dashboard_handler().get_dashboard_data(
            dashboard_request
        )

        # Verify today's stats
        assert dashboard_response.today_stats.team_id == team_id
        assert dashboard_response.today_stats.average_numeric == 1.5
        assert dashboard_response.today_stats.total_submissions == 2
        assert dashboard_response.today_stats.total_team_members == 2

        # Verify team member moods
        assert len(dashboard_response.team_members) == 2
        member_moods = {tm.team_member_id: tm for tm in dashboard_response.team_members}
        assert member_moods[member1.id].today_mood == "😢"
        assert member_moods[member2.id].today_mood == "😕"

        # Verify active alerts
        assert len(dashboard_response.active_alerts) == 1
        assert dashboard_response.active_alerts[0].current_average == 1.5

        # Verify 7-day trend
        assert len(dashboard_response.seven_day_trend) > 0

    def test_get_dashboard_data_with_missing_submissions(self):
        """Test dashboard data when some team members haven't submitted moods.

        Flow:
        1. Add multiple team members
        2. Submit moods from only some members
        3. Get dashboard data
        4. Verify missing submissions are counted

        **Validates: Requirements 5.1, 5.2, 5.3**
        """
        team_id = "team-1"
        today = date.today()

        # Add three team members
        member1 = self.app.get_team_member_store().add_team_member(
            team_id=team_id,
            user_id="user-1",
            name="Alice",
            email="alice@example.com",
        )
        member2 = self.app.get_team_member_store().add_team_member(
            team_id=team_id,
            user_id="user-2",
            name="Bob",
            email="bob@example.com",
        )
        member3 = self.app.get_team_member_store().add_team_member(
            team_id=team_id,
            user_id="user-3",
            name="Charlie",
            email="charlie@example.com",
        )

        # Submit moods from only two members
        timestamp1 = datetime.combine(today, datetime.min.time(), tzinfo=timezone.utc)
        request1 = SubmitMoodRequest(
            team_member_id=member1.id,
            emoji="😄",  # 5
            timestamp=timestamp1.isoformat(),
        )
        self.app.get_mood_checkin_handler().submit_mood_checkin(request1)

        timestamp2 = datetime.combine(today, datetime.min.time(), tzinfo=timezone.utc)
        request2 = SubmitMoodRequest(
            team_member_id=member2.id,
            emoji="🙂",  # 4
            timestamp=timestamp2.isoformat(),
        )
        self.app.get_mood_checkin_handler().submit_mood_checkin(request2)

        # Get dashboard data
        dashboard_request = DashboardRequest(team_id=team_id)
        dashboard_response = self.app.get_dashboard_handler().get_dashboard_data(
            dashboard_request
        )

        # Verify stats
        assert dashboard_response.today_stats.total_submissions == 2
        assert dashboard_response.today_stats.total_team_members == 3
        assert dashboard_response.today_stats.missing_submissions == 1

        # Verify only two members in response
        assert len(dashboard_response.team_members) == 2


class TestIntegrationHistoricalDataRetrieval:
    """Integration tests for historical data retrieval."""

    def setup_method(self):
        """Set up test fixtures."""
        reset_app()
        self.app = Application()

    def test_get_historical_data_for_date_range(self):
        """Test retrieving historical mood data for a date range.

        Flow:
        1. Add team members
        2. Submit moods for multiple days
        3. Query historical data for date range
        4. Verify daily averages are correct

        **Validates: Requirements 6.1, 6.2, 6.3, 6.4, 6.5**
        """
        team_id = "team-1"
        today = date.today()
        start_date = today - timedelta(days=2)
        end_date = today

        # Add team members
        member1 = self.app.get_team_member_store().add_team_member(
            team_id=team_id,
            user_id="user-1",
            name="Alice",
            email="alice@example.com",
        )
        member2 = self.app.get_team_member_store().add_team_member(
            team_id=team_id,
            user_id="user-2",
            name="Bob",
            email="bob@example.com",
        )

        # Submit moods for 3 days
        for day_offset in range(3):
            current_date = today - timedelta(days=2 - day_offset)
            timestamp = datetime.combine(
                current_date, datetime.min.time(), tzinfo=timezone.utc
            )

            # Member 1 mood
            emoji1 = ["😢", "😕", "😐"][day_offset]  # 1, 2, 3
            request1 = SubmitMoodRequest(
                team_member_id=member1.id,
                emoji=emoji1,
                timestamp=timestamp.isoformat(),
            )
            self.app.get_mood_checkin_handler().submit_mood_checkin(request1)

            # Member 2 mood
            emoji2 = ["😕", "😐", "🙂"][day_offset]  # 2, 3, 4
            request2 = SubmitMoodRequest(
                team_member_id=member2.id,
                emoji=emoji2,
                timestamp=timestamp.isoformat(),
            )
            self.app.get_mood_checkin_handler().submit_mood_checkin(request2)

        # Get historical data
        historical_request = HistoricalDataRequest(
            team_id=team_id,
            start_date=start_date.isoformat(),
            end_date=end_date.isoformat(),
        )
        historical_response = self.app.get_dashboard_handler().get_historical_data(
            historical_request
        )

        # Verify date range
        assert historical_response.date_range["start"] == start_date.isoformat()
        assert historical_response.date_range["end"] == end_date.isoformat()

        # Verify daily averages
        assert len(historical_response.daily_averages) == 3

        # Day 1: (1 + 2) / 2 = 1.5
        assert historical_response.daily_averages[0].average_numeric == 1.5

        # Day 2: (2 + 3) / 2 = 2.5
        assert historical_response.daily_averages[1].average_numeric == 2.5

        # Day 3: (3 + 4) / 2 = 3.5
        assert historical_response.daily_averages[2].average_numeric == 3.5

        # Verify member trends
        assert len(historical_response.member_trends) == 2

    def test_get_historical_data_calculates_trend_direction(self):
        """Test that historical data calculates trend direction correctly.

        Flow:
        1. Add team member
        2. Submit moods showing improvement trend
        3. Query historical data
        4. Verify trend is marked as "improving"

        **Validates: Requirements 6.4**
        """
        team_id = "team-1"
        today = date.today()
        start_date = today - timedelta(days=4)
        end_date = today

        # Add team member
        member = self.app.get_team_member_store().add_team_member(
            team_id=team_id,
            user_id="user-1",
            name="Alice",
            email="alice@example.com",
        )

        # Submit moods showing improvement (1, 1, 2, 4, 5)
        moods = ["😢", "😢", "😕", "🙂", "😄"]
        for day_offset in range(5):
            current_date = today - timedelta(days=4 - day_offset)
            timestamp = datetime.combine(
                current_date, datetime.min.time(), tzinfo=timezone.utc
            )

            request = SubmitMoodRequest(
                team_member_id=member.id,
                emoji=moods[day_offset],
                timestamp=timestamp.isoformat(),
            )
            self.app.get_mood_checkin_handler().submit_mood_checkin(request)

        # Get historical data
        historical_request = HistoricalDataRequest(
            team_id=team_id,
            start_date=start_date.isoformat(),
            end_date=end_date.isoformat(),
        )
        historical_response = self.app.get_dashboard_handler().get_historical_data(
            historical_request
        )

        # Verify member trend
        assert len(historical_response.member_trends) == 1
        member_trend = historical_response.member_trends[0]
        assert member_trend.team_member_id == member.id
        assert member_trend.trend == "improving"


class TestIntegrationAlertHandling:
    """Integration tests for alert handling through the API."""

    def setup_method(self):
        """Set up test fixtures."""
        reset_app()
        self.app = Application()

    def test_get_active_alerts_through_handler(self):
        """Test retrieving active alerts through the alert handler.

        Flow:
        1. Add team members
        2. Submit low moods
        3. Trigger alert
        4. Get alerts through handler
        5. Verify alert is returned

        **Validates: Requirements 4.2, 5.5**
        """
        team_id = "team-1"
        today = date.today()

        # Add team members
        member1 = self.app.get_team_member_store().add_team_member(
            team_id=team_id,
            user_id="user-1",
            name="Alice",
            email="alice@example.com",
        )
        member2 = self.app.get_team_member_store().add_team_member(
            team_id=team_id,
            user_id="user-2",
            name="Bob",
            email="bob@example.com",
        )

        # Submit low moods
        timestamp1 = datetime.combine(today, datetime.min.time(), tzinfo=timezone.utc)
        request1 = SubmitMoodRequest(
            team_member_id=member1.id,
            emoji="😢",  # 1
            timestamp=timestamp1.isoformat(),
        )
        self.app.get_mood_checkin_handler().submit_mood_checkin(request1)

        timestamp2 = datetime.combine(today, datetime.min.time(), tzinfo=timezone.utc)
        request2 = SubmitMoodRequest(
            team_member_id=member2.id,
            emoji="😢",  # 1
            timestamp=timestamp2.isoformat(),
        )
        self.app.get_mood_checkin_handler().submit_mood_checkin(request2)

        # Trigger alert
        stats = self.app.get_team_mood_calculator().calculate_daily_average(
            team_id, today
        )
        self.app.get_alert_manager().check_and_trigger_alert(
            team_id, stats.average_numeric
        )

        # Get alerts through handler
        alerts_request = AlertsRequest(team_id=team_id)
        alerts_response = self.app.get_alert_handler().get_active_alerts(alerts_request)

        # Verify alert is returned
        assert alerts_response.team_id == team_id
        assert len(alerts_response.alerts) == 1
        assert alerts_response.alerts[0].status == "active"

    def test_no_alerts_when_mood_is_good(self):
        """Test that no alerts are returned when team mood is good.

        Flow:
        1. Add team members
        2. Submit high moods
        3. Get alerts through handler
        4. Verify no alerts are returned

        **Validates: Requirements 4.2**
        """
        team_id = "team-1"
        today = date.today()

        # Add team members
        member1 = self.app.get_team_member_store().add_team_member(
            team_id=team_id,
            user_id="user-1",
            name="Alice",
            email="alice@example.com",
        )
        member2 = self.app.get_team_member_store().add_team_member(
            team_id=team_id,
            user_id="user-2",
            name="Bob",
            email="bob@example.com",
        )

        # Submit high moods
        timestamp1 = datetime.combine(today, datetime.min.time(), tzinfo=timezone.utc)
        request1 = SubmitMoodRequest(
            team_member_id=member1.id,
            emoji="😄",  # 5
            timestamp=timestamp1.isoformat(),
        )
        self.app.get_mood_checkin_handler().submit_mood_checkin(request1)

        timestamp2 = datetime.combine(today, datetime.min.time(), tzinfo=timezone.utc)
        request2 = SubmitMoodRequest(
            team_member_id=member2.id,
            emoji="😄",  # 5
            timestamp=timestamp2.isoformat(),
        )
        self.app.get_mood_checkin_handler().submit_mood_checkin(request2)

        # Get alerts through handler
        alerts_request = AlertsRequest(team_id=team_id)
        alerts_response = self.app.get_alert_handler().get_active_alerts(alerts_request)

        # Verify no alerts
        assert alerts_response.team_id == team_id
        assert len(alerts_response.alerts) == 0
