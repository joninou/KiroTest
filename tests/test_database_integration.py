"""Tests for database integration and store factory."""

import os
import tempfile
from datetime import datetime, date

import pytest

from src.storage.database import DatabaseConnection, DatabaseConfig
from src.storage.migrations import DatabaseMigrations
from src.storage.store_factory import StoreFactory
from src.storage.postgres_mood_checkin_store import PostgresMoodCheckInStore
from src.storage.postgres_team_member_store import PostgresTeamMemberStore
from src.storage.postgres_alert_store import PostgresAlertStore
from src.storage.mood_checkin_store import MoodCheckInStore
from src.storage.team_member_store import TeamMemberStore
from src.storage.alert_store import AlertStore


class TestDatabaseConfig:
    """Tests for DatabaseConfig."""

    def test_sqlite_connection_string(self):
        """Test SQLite connection string generation."""
        os.environ["DB_TYPE"] = "sqlite"
        os.environ["DB_PATH"] = "test.db"

        config = DatabaseConfig()
        assert config.get_connection_string() == "sqlite:///test.db"

    def test_postgresql_connection_string(self):
        """Test PostgreSQL connection string generation."""
        os.environ["DB_TYPE"] = "postgresql"
        os.environ["DB_HOST"] = "localhost"
        os.environ["DB_PORT"] = "5432"
        os.environ["DB_NAME"] = "test_db"
        os.environ["DB_USER"] = "user"
        os.environ["DB_PASSWORD"] = "pass"

        config = DatabaseConfig()
        assert config.get_connection_string() == "postgresql://user:pass@localhost:5432/test_db"

    def test_unsupported_database_type(self):
        """Test error handling for unsupported database types."""
        os.environ["DB_TYPE"] = "unsupported"

        config = DatabaseConfig()
        with pytest.raises(ValueError, match="Unsupported database type"):
            config.get_connection_string()


class TestDatabaseConnection:
    """Tests for DatabaseConnection."""

    def test_sqlite_connection(self):
        """Test SQLite database connection."""
        with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
            db_path = f.name

        try:
            os.environ["DB_TYPE"] = "sqlite"
            os.environ["DB_PATH"] = db_path

            config = DatabaseConfig()
            db_connection = DatabaseConnection(config)

            # Verify engine is created
            assert db_connection.get_engine() is not None

            # Verify session can be created
            session = db_connection.get_session()
            assert session is not None
            session.close()

        finally:
            if os.path.exists(db_path):
                os.remove(db_path)

    def test_singleton_pattern(self):
        """Test DatabaseConnection singleton pattern."""
        DatabaseConnection.reset_instance()

        os.environ["DB_TYPE"] = "sqlite"
        os.environ["DB_PATH"] = ":memory:"

        config = DatabaseConfig()
        instance1 = DatabaseConnection.get_instance(config)
        instance2 = DatabaseConnection.get_instance()

        assert instance1 is instance2


class TestDatabaseMigrations:
    """Tests for DatabaseMigrations."""

    def test_create_tables(self):
        """Test table creation."""
        with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
            db_path = f.name

        try:
            os.environ["DB_TYPE"] = "sqlite"
            os.environ["DB_PATH"] = db_path

            config = DatabaseConfig()
            db_connection = DatabaseConnection(config)

            # Create tables
            DatabaseMigrations.create_all_tables(db_connection)

            # Verify tables exist
            assert DatabaseMigrations.table_exists(db_connection, "mood_checkins")
            assert DatabaseMigrations.table_exists(db_connection, "team_members")
            assert DatabaseMigrations.table_exists(db_connection, "alerts")

            # Close connection before cleanup
            db_connection.close()

        finally:
            if os.path.exists(db_path):
                try:
                    os.remove(db_path)
                except PermissionError:
                    pass  # File may still be locked on Windows

    def test_get_table_columns(self):
        """Test getting table columns."""
        with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
            db_path = f.name

        try:
            os.environ["DB_TYPE"] = "sqlite"
            os.environ["DB_PATH"] = db_path

            config = DatabaseConfig()
            db_connection = DatabaseConnection(config)

            DatabaseMigrations.create_all_tables(db_connection)

            columns = DatabaseMigrations.get_table_columns(db_connection, "mood_checkins")
            assert "id" in columns
            assert "team_id" in columns
            assert "emoji" in columns
            assert "numeric_value" in columns

            # Close connection before cleanup
            db_connection.close()

        finally:
            if os.path.exists(db_path):
                try:
                    os.remove(db_path)
                except PermissionError:
                    pass  # File may still be locked on Windows


class TestStoreFactory:
    """Tests for StoreFactory."""

    def test_memory_store_creation(self):
        """Test creating in-memory stores."""
        StoreFactory.set_storage_type("memory")

        checkin_store = StoreFactory.create_mood_checkin_store()
        member_store = StoreFactory.create_team_member_store()
        alert_store = StoreFactory.create_alert_store()

        assert isinstance(checkin_store, MoodCheckInStore)
        assert isinstance(member_store, TeamMemberStore)
        assert isinstance(alert_store, AlertStore)

    def test_postgres_store_creation_without_connection(self):
        """Test error when creating PostgreSQL stores without connection."""
        StoreFactory.set_storage_type("postgres")
        StoreFactory._db_connection = None

        with pytest.raises(RuntimeError, match="Database connection not configured"):
            StoreFactory.create_mood_checkin_store()

    def test_postgres_store_creation_with_connection(self):
        """Test creating PostgreSQL stores with connection."""
        with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
            db_path = f.name

        try:
            os.environ["DB_TYPE"] = "sqlite"
            os.environ["DB_PATH"] = db_path

            config = DatabaseConfig()
            db_connection = DatabaseConnection(config)
            DatabaseMigrations.create_all_tables(db_connection)

            StoreFactory.set_storage_type("postgres")
            StoreFactory.set_database_connection(db_connection)

            checkin_store = StoreFactory.create_mood_checkin_store()
            member_store = StoreFactory.create_team_member_store()
            alert_store = StoreFactory.create_alert_store()

            assert isinstance(checkin_store, PostgresMoodCheckInStore)
            assert isinstance(member_store, PostgresTeamMemberStore)
            assert isinstance(alert_store, PostgresAlertStore)

            # Close connection before cleanup
            db_connection.close()

        finally:
            if os.path.exists(db_path):
                try:
                    os.remove(db_path)
                except PermissionError:
                    pass  # File may still be locked on Windows

    def test_unsupported_storage_type(self):
        """Test error handling for unsupported storage types."""
        StoreFactory.set_storage_type("unsupported")

        with pytest.raises(ValueError, match="Unsupported storage type"):
            StoreFactory.create_mood_checkin_store()


class TestPostgresMoodCheckInStore:
    """Tests for PostgresMoodCheckInStore."""

    @pytest.fixture
    def db_connection(self):
        """Create a test database connection."""
        with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
            db_path = f.name

        os.environ["DB_TYPE"] = "sqlite"
        os.environ["DB_PATH"] = db_path

        config = DatabaseConfig()
        db_connection = DatabaseConnection(config)
        DatabaseMigrations.create_all_tables(db_connection)

        yield db_connection

        # Close connection before cleanup
        db_connection.close()
        if os.path.exists(db_path):
            try:
                os.remove(db_path)
            except PermissionError:
                pass  # File may still be locked on Windows

    def test_submit_mood_checkin(self, db_connection):
        """Test submitting a mood check-in."""
        store = PostgresMoodCheckInStore(db_connection)

        checkin = store.submit_mood_checkin(
            team_id="team-1",
            team_member_id="member-1",
            emoji="😄",
            timestamp=datetime.now(),
        )

        assert checkin.id is not None
        assert checkin.team_member_id == "member-1"
        assert checkin.emoji == "😄"

    def test_get_today_checkin(self, db_connection):
        """Test retrieving today's check-in."""
        store = PostgresMoodCheckInStore(db_connection)

        now = datetime.now()
        store.submit_mood_checkin(
            team_id="team-1",
            team_member_id="member-1",
            emoji="😄",
            timestamp=now,
        )

        checkin = store.get_today_checkin("member-1", now.date())
        assert checkin is not None
        assert checkin.emoji == "😄"

    def test_update_mood_checkin(self, db_connection):
        """Test updating a mood check-in."""
        store = PostgresMoodCheckInStore(db_connection)

        checkin = store.submit_mood_checkin(
            team_id="team-1",
            team_member_id="member-1",
            emoji="😄",
            timestamp=datetime.now(),
        )

        updated = store.update_mood_checkin(checkin.id, "😢")
        assert updated.emoji == "😢"


class TestPostgresTeamMemberStore:
    """Tests for PostgresTeamMemberStore."""

    @pytest.fixture
    def db_connection(self):
        """Create a test database connection."""
        with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
            db_path = f.name

        os.environ["DB_TYPE"] = "sqlite"
        os.environ["DB_PATH"] = db_path

        config = DatabaseConfig()
        db_connection = DatabaseConnection(config)
        DatabaseMigrations.create_all_tables(db_connection)

        yield db_connection

        # Close connection before cleanup
        db_connection.close()
        if os.path.exists(db_path):
            try:
                os.remove(db_path)
            except PermissionError:
                pass  # File may still be locked on Windows

    def test_add_team_member(self, db_connection):
        """Test adding a team member."""
        store = PostgresTeamMemberStore(db_connection)

        member = store.add_team_member(
            team_id="team-1",
            user_id="user-1",
            name="Alice",
            email="alice@example.com",
        )

        assert member.id is not None
        assert member.name == "Alice"
        assert member.is_active is True

    def test_get_active_team_members(self, db_connection):
        """Test retrieving active team members."""
        store = PostgresTeamMemberStore(db_connection)

        store.add_team_member("team-1", "user-1", "Alice", "alice@example.com")
        store.add_team_member("team-1", "user-2", "Bob", "bob@example.com")

        members = store.get_active_team_members("team-1")
        assert len(members) == 2

    def test_remove_team_member(self, db_connection):
        """Test removing a team member."""
        store = PostgresTeamMemberStore(db_connection)

        member = store.add_team_member("team-1", "user-1", "Alice", "alice@example.com")
        store.remove_team_member(member.id)

        active_members = store.get_active_team_members("team-1")
        assert len(active_members) == 0


class TestPostgresAlertStore:
    """Tests for PostgresAlertStore."""

    @pytest.fixture
    def db_connection(self):
        """Create a test database connection."""
        with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
            db_path = f.name

        os.environ["DB_TYPE"] = "sqlite"
        os.environ["DB_PATH"] = db_path

        config = DatabaseConfig()
        db_connection = DatabaseConnection(config)
        DatabaseMigrations.create_all_tables(db_connection)

        yield db_connection

        # Close connection before cleanup
        db_connection.close()
        if os.path.exists(db_path):
            try:
                os.remove(db_path)
            except PermissionError:
                pass  # File may still be locked on Windows

    def test_create_alert(self, db_connection):
        """Test creating an alert."""
        store = PostgresAlertStore(db_connection)

        alert = store.create_alert(
            team_id="team-1",
            triggered_at=datetime.now(),
            current_average=2.5,
            below_threshold_count=3,
        )

        assert alert.id is not None
        assert alert.status == "active"
        assert alert.current_average == 2.5

    def test_get_active_alerts(self, db_connection):
        """Test retrieving active alerts."""
        store = PostgresAlertStore(db_connection)

        store.create_alert("team-1", datetime.now(), 2.5, 3)
        store.create_alert("team-1", datetime.now(), 2.0, 5)

        alerts = store.get_active_alerts("team-1")
        assert len(alerts) == 2

    def test_clear_alert(self, db_connection):
        """Test clearing an alert."""
        store = PostgresAlertStore(db_connection)

        alert = store.create_alert("team-1", datetime.now(), 2.5, 3)
        cleared = store.clear_alert(alert.id)

        assert cleared.status == "cleared"
        assert cleared.cleared_at is not None

        active_alerts = store.get_active_alerts("team-1")
        assert len(active_alerts) == 0
