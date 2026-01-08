"""Main application module with dependency injection and service wiring."""

from typing import Union, Optional

from src.handlers.alert_handler import AlertHandler
from src.handlers.dashboard_handler import DashboardHandler
from src.handlers.mood_checkin_handler import MoodCheckInHandler
from src.services.alert_manager import AlertManager
from src.services.dashboard_service import DashboardService
from src.services.mood_converter import MoodConverter
from src.services.team_mood_calculator import TeamMoodCalculator
from src.storage.alert_store import AlertStore
from src.storage.mood_checkin_store import MoodCheckInStore
from src.storage.team_member_store import TeamMemberStore
from src.storage.postgres_alert_store import PostgresAlertStore
from src.storage.postgres_mood_checkin_store import PostgresMoodCheckInStore
from src.storage.postgres_team_member_store import PostgresTeamMemberStore
from src.storage.store_factory import StoreFactory
from src.storage.database import DatabaseConnection


class Application:
    """Main application class that wires all services and handlers together.

    This class manages the dependency injection and initialization of all
    services, stores, and handlers. It provides a single entry point for
    accessing the application's functionality.

    Supports both in-memory and database-backed storage through the StoreFactory.

    **Validates: Requirements 1.1, 3.1, 5.1, 6.1**
    """

    def __init__(self, db_connection: Optional[DatabaseConnection] = None):
        """Initialize the application with all services and handlers.

        Args:
            db_connection: Optional DatabaseConnection for database-backed storage.
                          If None, uses in-memory storage.
        """
        # Configure storage backend
        if db_connection is not None:
            StoreFactory.set_storage_type("postgres")
            StoreFactory.set_database_connection(db_connection)
        else:
            StoreFactory.set_storage_type("memory")

        # Initialize storage layer
        self._initialize_stores()

        # Initialize services
        self._initialize_services()

        # Initialize handlers
        self._initialize_handlers()

    def _initialize_stores(self) -> None:
        """Initialize all data stores.

        Creates instances of all storage classes that manage data persistence.
        These are shared across all services. Uses StoreFactory to create
        either in-memory or database-backed stores based on configuration.
        """
        self.mood_checkin_store = StoreFactory.create_mood_checkin_store()
        self.team_member_store = StoreFactory.create_team_member_store()
        self.alert_store = StoreFactory.create_alert_store()

    def _initialize_services(self) -> None:
        """Initialize all business logic services.

        Creates instances of all service classes with proper dependency injection.
        Services depend on stores and other services as needed.
        """
        # Mood converter is stateless, can be used directly
        self.mood_converter = MoodConverter()

        # Team mood calculator depends on stores
        self.team_mood_calculator = TeamMoodCalculator(
            checkin_store=self.mood_checkin_store,
            member_store=self.team_member_store,
        )

        # Alert manager depends on alert store
        self.alert_manager = AlertManager(alert_store=self.alert_store)

        # Dashboard service depends on calculator and stores
        self.dashboard_service = DashboardService(
            calculator=self.team_mood_calculator,
            checkin_store=self.mood_checkin_store,
            member_store=self.team_member_store,
            alert_store=self.alert_store,
        )

    def _initialize_handlers(self) -> None:
        """Initialize all API request handlers.

        Creates instances of all handler classes with proper dependency injection.
        Handlers depend on services and stores as needed.
        """
        # Mood check-in handler depends on stores
        self.mood_checkin_handler = MoodCheckInHandler(
            checkin_store=self.mood_checkin_store,
            member_store=self.team_member_store,
        )

        # Dashboard handler depends on dashboard service
        self.dashboard_handler = DashboardHandler(
            dashboard_service=self.dashboard_service,
        )

        # Alert handler depends on alert store
        self.alert_handler = AlertHandler(alert_store=self.alert_store)

    # ========================================================================
    # Public API for accessing handlers
    # ========================================================================

    def get_mood_checkin_handler(self) -> MoodCheckInHandler:
        """Get the mood check-in handler.

        Returns:
            MoodCheckInHandler instance
        """
        return self.mood_checkin_handler

    def get_dashboard_handler(self) -> DashboardHandler:
        """Get the dashboard handler.

        Returns:
            DashboardHandler instance
        """
        return self.dashboard_handler

    def get_alert_handler(self) -> AlertHandler:
        """Get the alert handler.

        Returns:
            AlertHandler instance
        """
        return self.alert_handler

    # ========================================================================
    # Public API for accessing services (for testing and direct use)
    # ========================================================================

    def get_mood_converter(self) -> MoodConverter:
        """Get the mood converter service.

        Returns:
            MoodConverter instance
        """
        return self.mood_converter

    def get_team_mood_calculator(self) -> TeamMoodCalculator:
        """Get the team mood calculator service.

        Returns:
            TeamMoodCalculator instance
        """
        return self.team_mood_calculator

    def get_alert_manager(self) -> AlertManager:
        """Get the alert manager service.

        Returns:
            AlertManager instance
        """
        return self.alert_manager

    def get_dashboard_service(self) -> DashboardService:
        """Get the dashboard service.

        Returns:
            DashboardService instance
        """
        return self.dashboard_service

    # ========================================================================
    # Public API for accessing stores (for testing and direct use)
    # ========================================================================

    def get_mood_checkin_store(self) -> MoodCheckInStore:
        """Get the mood check-in store.

        Returns:
            MoodCheckInStore instance
        """
        return self.mood_checkin_store

    def get_team_member_store(self) -> TeamMemberStore:
        """Get the team member store.

        Returns:
            TeamMemberStore instance
        """
        return self.team_member_store

    def get_alert_store(self) -> AlertStore:
        """Get the alert store.

        Returns:
            AlertStore instance
        """
        return self.alert_store

    # ========================================================================
    # Utility methods
    # ========================================================================

    def reset_all_stores(self) -> None:
        """Reset all stores to empty state (useful for testing).

        Clears all data from all stores. This is primarily useful for
        integration tests that need a clean state between test runs.
        """
        self.mood_checkin_store.clear()
        self.team_member_store.clear()
        self.alert_store.clear()


# Global application instance
_app_instance: Optional[Application] = None
_db_connection: Optional[DatabaseConnection] = None


def get_app(db_connection: Optional[DatabaseConnection] = None) -> Application:
    """Get or create the global application instance.

    This function provides a singleton pattern for accessing the application.
    The first call creates the instance, subsequent calls return the same instance.

    Args:
        db_connection: Optional DatabaseConnection for database-backed storage.
                      Only used on first call. Subsequent calls ignore this parameter.

    Returns:
        Application instance

    Example:
        ```python
        # Using in-memory storage (default)
        app = get_app()

        # Using database storage
        from src.storage.database import DatabaseConnection
        db = DatabaseConnection()
        app = get_app(db_connection=db)
        ```
    """
    global _app_instance, _db_connection
    if _app_instance is None:
        _db_connection = db_connection
        _app_instance = Application(db_connection=db_connection)
    return _app_instance


def reset_app() -> None:
    """Reset the global application instance (useful for testing).

    This function clears the global application instance and all its data.
    Useful for integration tests that need a fresh application state.
    """
    global _app_instance, _db_connection
    if _app_instance is not None:
        _app_instance.reset_all_stores()
    _app_instance = None
    _db_connection = None
    StoreFactory.reset()
