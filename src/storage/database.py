"""Database configuration and connection management."""

import os
from typing import Optional
from sqlalchemy import create_engine, Engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import QueuePool


class DatabaseConfig:
    """Database configuration management."""

    def __init__(self):
        """Initialize database configuration from environment variables."""
        self.db_type = os.getenv("DB_TYPE", "sqlite")  # sqlite, postgresql, mongodb
        self.db_host = os.getenv("DB_HOST", "localhost")
        self.db_port = os.getenv("DB_PORT", "5432")
        self.db_name = os.getenv("DB_NAME", "team_mood_management")
        self.db_user = os.getenv("DB_USER", "postgres")
        self.db_password = os.getenv("DB_PASSWORD", "")
        self.db_pool_size = int(os.getenv("DB_POOL_SIZE", "10"))
        self.db_max_overflow = int(os.getenv("DB_MAX_OVERFLOW", "20"))
        self.db_echo = os.getenv("DB_ECHO", "false").lower() == "true"

    def get_connection_string(self) -> str:
        """Get the database connection string.

        Returns:
            Connection string for SQLAlchemy

        Raises:
            ValueError: If database type is not supported
        """
        if self.db_type == "sqlite":
            db_path = os.getenv("DB_PATH", "team_mood_management.db")
            return f"sqlite:///{db_path}"

        elif self.db_type == "postgresql":
            return (
                f"postgresql://{self.db_user}:{self.db_password}@"
                f"{self.db_host}:{self.db_port}/{self.db_name}"
            )

        elif self.db_type == "mysql":
            return (
                f"mysql+pymysql://{self.db_user}:{self.db_password}@"
                f"{self.db_host}:{self.db_port}/{self.db_name}"
            )

        else:
            raise ValueError(f"Unsupported database type: {self.db_type}")


class DatabaseConnection:
    """Manages database connections and sessions."""

    _instance: Optional["DatabaseConnection"] = None
    _engine: Optional[Engine] = None
    _session_factory: Optional[sessionmaker] = None

    def __init__(self, config: Optional[DatabaseConfig] = None):
        """Initialize database connection.

        Args:
            config: DatabaseConfig instance. If None, creates new config from env vars.
        """
        if config is None:
            config = DatabaseConfig()

        self.config = config
        self._initialize_engine()

    def _initialize_engine(self) -> None:
        """Initialize SQLAlchemy engine with connection pooling."""
        connection_string = self.config.get_connection_string()

        if self.config.db_type == "sqlite":
            # SQLite doesn't support connection pooling
            self._engine = create_engine(
                connection_string,
                echo=self.config.db_echo,
                connect_args={"check_same_thread": False},
            )
        else:
            # PostgreSQL and MySQL support connection pooling
            self._engine = create_engine(
                connection_string,
                echo=self.config.db_echo,
                poolclass=QueuePool,
                pool_size=self.config.db_pool_size,
                max_overflow=self.config.db_max_overflow,
                pool_pre_ping=True,  # Verify connections before using
            )

        self._session_factory = sessionmaker(bind=self._engine)

    def get_session(self) -> Session:
        """Get a new database session.

        Returns:
            SQLAlchemy Session instance
        """
        if self._session_factory is None:
            raise RuntimeError("Database not initialized")
        return self._session_factory()

    def get_engine(self) -> Engine:
        """Get the SQLAlchemy engine.

        Returns:
            SQLAlchemy Engine instance
        """
        if self._engine is None:
            raise RuntimeError("Database not initialized")
        return self._engine

    def close(self) -> None:
        """Close all database connections."""
        if self._engine is not None:
            self._engine.dispose()

    @classmethod
    def get_instance(cls, config: Optional[DatabaseConfig] = None) -> "DatabaseConnection":
        """Get or create the singleton database connection instance.

        Args:
            config: DatabaseConfig instance. Only used on first call.

        Returns:
            DatabaseConnection instance
        """
        if cls._instance is None:
            cls._instance = DatabaseConnection(config)
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        """Reset the singleton instance (useful for testing)."""
        if cls._instance is not None:
            cls._instance.close()
        cls._instance = None
        cls._engine = None
        cls._session_factory = None
