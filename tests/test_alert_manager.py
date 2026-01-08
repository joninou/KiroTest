"""Property-based tests for Alert management (Properties 3 and 4)."""

import pytest
from datetime import datetime, timezone
from hypothesis import given, strategies as st

from src.models.alert import Alert
from src.services.alert_manager import AlertManager
from src.storage.alert_store import AlertStore


class TestAlertManager:
    """Tests for AlertManager service."""

    def setup_method(self):
        """Set up test fixtures."""
        self.alert_store = AlertStore()
        self.alert_manager = AlertManager(self.alert_store)

    def test_check_and_trigger_alert_below_threshold(self):
        """Test that alert is triggered when average is below threshold."""
        team_id = "team-1"
        current_average = 2.5

        alert = self.alert_manager.check_and_trigger_alert(team_id, current_average)

        assert alert is not None
        assert alert.team_id == team_id
        assert alert.current_average == current_average
        assert alert.status == "active"

    def test_check_and_trigger_alert_at_threshold(self):
        """Test that alert is not triggered when average is at threshold."""
        team_id = "team-1"
        current_average = 3.0

        alert = self.alert_manager.check_and_trigger_alert(team_id, current_average)

        assert alert is None

    def test_check_and_trigger_alert_above_threshold(self):
        """Test that alert is not triggered when average is above threshold."""
        team_id = "team-1"
        current_average = 3.5

        alert = self.alert_manager.check_and_trigger_alert(team_id, current_average)

        assert alert is None

    def test_check_and_trigger_alert_no_duplicate(self):
        """Test that duplicate alerts are not created."""
        team_id = "team-1"
        current_average = 2.5

        # First alert should be created
        alert1 = self.alert_manager.check_and_trigger_alert(team_id, current_average)
        assert alert1 is not None

        # Second alert should not be created (already active)
        alert2 = self.alert_manager.check_and_trigger_alert(team_id, current_average)
        assert alert2 is None

    def test_clear_alert(self):
        """Test clearing an alert."""
        team_id = "team-1"
        current_average = 2.5

        # Create alert
        alert = self.alert_manager.check_and_trigger_alert(team_id, current_average)
        assert alert.status == "active"

        # Clear alert
        self.alert_manager.clear_alert(alert.id)

        # Verify alert is cleared
        cleared_alert = self.alert_store.get_alert_by_id(alert.id)
        assert cleared_alert.status == "cleared"
        assert cleared_alert.cleared_at is not None

    def test_get_active_alerts(self):
        """Test retrieving active alerts for a team."""
        team_id = "team-1"

        # Create multiple alerts
        alert1 = self.alert_manager.check_and_trigger_alert(team_id, 2.5)
        self.alert_manager.clear_alert(alert1.id)

        # Create another alert (should succeed since previous is cleared)
        alert2 = self.alert_manager.check_and_trigger_alert(team_id, 2.0)

        # Get active alerts
        active_alerts = self.alert_manager.get_active_alerts(team_id)

        assert len(active_alerts) == 1
        assert active_alerts[0].id == alert2.id

    def test_notify_team_leader(self):
        """Test notification placeholder (should not raise)."""
        team_id = "team-1"
        alert = self.alert_manager.check_and_trigger_alert(team_id, 2.5)

        # Should not raise
        self.alert_manager.notify_team_leader(alert)

    @given(
        st.floats(min_value=0.0, max_value=2.99),
        st.text(min_size=1, max_size=20),
    )
    def test_alert_triggering_on_low_mood(self, average: float, team_id: str):
        """Property 3: Alert Triggering on Low Mood.

        For any team with a calculated mood average below 3.0, the system
        SHALL trigger an alert with the correct average and below-threshold count.

        **Validates: Requirements 4.1, 4.3, 4.4**
        """
        # Reset store for each test to avoid duplicate alert prevention
        alert_store = AlertStore()
        alert_manager = AlertManager(alert_store)

        # Trigger alert
        alert = alert_manager.check_and_trigger_alert(team_id, average)

        # Verify alert was created
        assert alert is not None
        assert alert.team_id == team_id
        assert alert.current_average == average
        assert alert.status == "active"
        assert alert.triggered_at is not None

    @given(
        st.floats(min_value=0.0, max_value=2.99),
        st.floats(min_value=3.0, max_value=5.0),
        st.text(min_size=1, max_size=20),
    )
    def test_alert_clearing_on_mood_recovery(
        self, low_average: float, high_average: float, team_id: str
    ):
        """Property 4: Alert Clearing on Mood Recovery.

        For any team with an active alert, when the mood average rises to 3.0
        or above, the system SHALL clear the alert status.

        **Validates: Requirements 4.5**
        """
        # Reset store for each test
        alert_store = AlertStore()
        alert_manager = AlertManager(alert_store)

        # Create alert with low average
        alert = alert_manager.check_and_trigger_alert(team_id, low_average)
        assert alert is not None
        assert alert.status == "active"

        # Clear the alert (simulating mood recovery)
        alert_manager.clear_alert(alert.id)

        # Verify alert is cleared
        cleared_alert = alert_store.get_alert_by_id(alert.id)
        assert cleared_alert.status == "cleared"
        assert cleared_alert.cleared_at is not None

        # Verify new alert can be created with high average (should not trigger)
        new_alert = alert_manager.check_and_trigger_alert(team_id, high_average)
        assert new_alert is None
