"""Database migration utilities."""

from sqlalchemy import inspect
from src.storage.database import DatabaseConnection
from src.storage.orm_models import Base


class DatabaseMigrations:
    """Handles database schema creation and migrations."""

    @staticmethod
    def create_all_tables(db_connection: DatabaseConnection) -> None:
        """Create all tables in the database.

        This creates the schema based on the ORM models defined in orm_models.py.
        Safe to call multiple times - only creates tables that don't exist.

        Args:
            db_connection: DatabaseConnection instance
        """
        engine = db_connection.get_engine()
        Base.metadata.create_all(engine)

    @staticmethod
    def drop_all_tables(db_connection: DatabaseConnection) -> None:
        """Drop all tables from the database.

        WARNING: This will delete all data. Use only for testing or cleanup.

        Args:
            db_connection: DatabaseConnection instance
        """
        engine = db_connection.get_engine()
        Base.metadata.drop_all(engine)

    @staticmethod
    def table_exists(db_connection: DatabaseConnection, table_name: str) -> bool:
        """Check if a table exists in the database.

        Args:
            db_connection: DatabaseConnection instance
            table_name: Name of the table to check

        Returns:
            True if table exists, False otherwise
        """
        engine = db_connection.get_engine()
        inspector = inspect(engine)
        return table_name in inspector.get_table_names()

    @staticmethod
    def get_table_columns(db_connection: DatabaseConnection, table_name: str) -> list[str]:
        """Get column names for a table.

        Args:
            db_connection: DatabaseConnection instance
            table_name: Name of the table

        Returns:
            List of column names
        """
        engine = db_connection.get_engine()
        inspector = inspect(engine)
        columns = inspector.get_columns(table_name)
        return [col["name"] for col in columns]

    @staticmethod
    def initialize_database(db_connection: DatabaseConnection) -> None:
        """Initialize the database with all required tables.

        This is the main entry point for database setup. It creates all tables
        if they don't already exist.

        Args:
            db_connection: DatabaseConnection instance
        """
        DatabaseMigrations.create_all_tables(db_connection)
