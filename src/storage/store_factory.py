"""Factory for creating store instances based on configuration."""

import os
from typing import Union

from src.storage.mood_checkin_store import MoodCheckInStore
from src.storage.team_member_store import TeamMemberStore
from src.storage.alert_store import AlertStore
from src.storage.postgres_mood_checkin_store import PostgresMoodCheckInStore
from src.storage.postgres_team_member_store import PostgresTeamMemberStore
from src.storage.postgres_alert_store import PostgresAlertStore
from src.storage.database import DatabaseConnection, DatabaseConfig


class StoreFactory:
    """Factory for creating store instances."""

    _storage_type: str = os.getenv("STORAGE_TYPE", "memory")
    _db_connection: Union[DatabaseConnection, None] = None

    @classmethod
    def set_storage_type(cls, storage_type: str) -> None:
        """Set the storage type for all stores.

        Args:
            storage_type: "memory" for in-memory stores, "postgres" for PostgreSQL
        """
        cls._storage_type = storage_type

    @classmethod
    def set_database_connection(cls, db_connection: DatabaseConnection) -> None:
        """Set the database connection for database-backed stores.

        Args:
            db_connection: DatabaseConnection instance
        """
        cls._db_connection = db_connection

    @classmethod
    def create_mood_checkin_store(
        cls,
    ) -> Union[MoodCheckInStore, PostgresMoodCheckInStore]:
        """Create a mood check-in store.

        Returns:
            MoodCheckInStore for in-memory storage or PostgresMoodCheckInStore for database

        Raises:
            RuntimeError: If database storage is requested but no connection is configured
        """
        if cls._storage_type == "memory":
            return MoodCheckInStore()

        elif cls._storage_type == "postgres":
            if cls._db_connection is None:
                raise RuntimeError(
                    "Database connection not configured. "
                    "Call set_database_connection() first."
                )
            return PostgresMoodCheckInStore(cls._db_connection)

        else:
            raise ValueError(f"Unsupported storage type: {cls._storage_type}")

    @classmethod
    def create_team_member_store(
        cls,
    ) -> Union[TeamMemberStore, PostgresTeamMemberStore]:
        """Create a team member store.

        Returns:
            TeamMemberStore for in-memory storage or PostgresTeamMemberStore for database

        Raises:
            RuntimeError: If database storage is requested but no connection is configured
        """
        if cls._storage_type == "memory":
            return TeamMemberStore()

        elif cls._storage_type == "postgres":
            if cls._db_connection is None:
                raise RuntimeError(
                    "Database connection not configured. "
                    "Call set_database_connection() first."
                )
            return PostgresTeamMemberStore(cls._db_connection)

        else:
            raise ValueError(f"Unsupported storage type: {cls._storage_type}")

    @classmethod
    def create_alert_store(cls) -> Union[AlertStore, PostgresAlertStore]:
        """Create an alert store.

        Returns:
            AlertStore for in-memory storage or PostgresAlertStore for database

        Raises:
            RuntimeError: If database storage is requested but no connection is configured
        """
        if cls._storage_type == "memory":
            return AlertStore()

        elif cls._storage_type == "postgres":
            if cls._db_connection is None:
                raise RuntimeError(
                    "Database connection not configured. "
                    "Call set_database_connection() first."
                )
            return PostgresAlertStore(cls._db_connection)

        else:
            raise ValueError(f"Unsupported storage type: {cls._storage_type}")

    @classmethod
    def get_storage_type(cls) -> str:
        """Get the current storage type.

        Returns:
            Current storage type ("memory" or "postgres")
        """
        return cls._storage_type

    @classmethod
    def reset(cls) -> None:
        """Reset the factory to default state (useful for testing)."""
        cls._storage_type = "memory"
        cls._db_connection = None
