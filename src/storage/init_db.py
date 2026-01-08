"""Database initialization script."""

import os
from src.storage.database import DatabaseConnection, DatabaseConfig
from src.storage.migrations import DatabaseMigrations


def initialize_database() -> DatabaseConnection:
    """Initialize the database with all required tables.

    This function:
    1. Creates a database connection based on environment variables
    2. Creates all required tables if they don't exist
    3. Returns the connection for use in the application

    Returns:
        DatabaseConnection instance

    Example:
        ```python
        db_connection = initialize_database()
        app.set_database_connection(db_connection)
        ```
    """
    # Create database configuration from environment variables
    config = DatabaseConfig()

    # Create database connection
    db_connection = DatabaseConnection(config)

    # Initialize database schema
    DatabaseMigrations.initialize_database(db_connection)

    print(f"Database initialized successfully")
    print(f"  Database Type: {config.db_type}")
    if config.db_type != "sqlite":
        print(f"  Host: {config.db_host}:{config.db_port}")
        print(f"  Database: {config.db_name}")

    return db_connection


if __name__ == "__main__":
    # This script can be run directly to initialize the database
    db_connection = initialize_database()
    print("\nDatabase is ready for use!")
