"""PostgreSQL-backed storage for TeamMember data."""

from datetime import datetime
from typing import Optional

from src.models.team_member import TeamMember
from src.storage.database import DatabaseConnection
from src.storage.orm_models import TeamMemberORM


class PostgresTeamMemberStore:
    """PostgreSQL-backed store for team member data."""

    def __init__(self, db_connection: DatabaseConnection):
        """Initialize the store with a database connection.

        Args:
            db_connection: DatabaseConnection instance
        """
        self.db_connection = db_connection

    def add_team_member(
        self, team_id: str, user_id: str, name: str, email: str
    ) -> TeamMember:
        """Add a new team member.

        Args:
            team_id: Team identifier
            user_id: User identifier
            name: Team member name
            email: Team member email

        Returns:
            Created TeamMember

        Raises:
            ValueError: If required fields are invalid
        """
        session = self.db_connection.get_session()
        try:
            member = TeamMember(
                team_id=team_id,
                user_id=user_id,
                name=name,
                email=email,
            )

            orm_member = TeamMemberORM(
                id=member.id,
                team_id=team_id,
                user_id=user_id,
                name=name,
                email=email,
                is_active=member.is_active,
                joined_at=member.joined_at,
                created_at=member.created_at,
                updated_at=member.updated_at,
            )

            session.add(orm_member)
            session.commit()
            return member

        finally:
            session.close()

    def remove_team_member(self, team_member_id: str) -> None:
        """Remove a team member by deactivating them.

        Args:
            team_member_id: Team member identifier

        Raises:
            ValueError: If team member not found
        """
        session = self.db_connection.get_session()
        try:
            orm_member = session.query(TeamMemberORM).filter(
                TeamMemberORM.id == team_member_id
            ).first()

            if not orm_member:
                raise ValueError(f"Team member not found: {team_member_id}")

            orm_member.is_active = False
            orm_member.updated_at = datetime.utcnow()
            session.commit()

        finally:
            session.close()

    def get_team_members(self, team_id: str) -> list[TeamMember]:
        """Get all team members (active and inactive) for a team.

        Args:
            team_id: Team identifier

        Returns:
            List of TeamMember objects
        """
        session = self.db_connection.get_session()
        try:
            orm_members = session.query(TeamMemberORM).filter(
                TeamMemberORM.team_id == team_id
            ).all()

            return [
                TeamMember(
                    id=orm.id,
                    team_id=orm.team_id,
                    user_id=orm.user_id,
                    name=orm.name,
                    email=orm.email,
                    is_active=orm.is_active,
                    joined_at=orm.joined_at,
                    created_at=orm.created_at,
                    updated_at=orm.updated_at,
                )
                for orm in orm_members
            ]

        finally:
            session.close()

    def get_active_team_members(self, team_id: str) -> list[TeamMember]:
        """Get all active team members for a team.

        Args:
            team_id: Team identifier

        Returns:
            List of active TeamMember objects
        """
        session = self.db_connection.get_session()
        try:
            orm_members = session.query(TeamMemberORM).filter(
                TeamMemberORM.team_id == team_id,
                TeamMemberORM.is_active == True,
            ).all()

            return [
                TeamMember(
                    id=orm.id,
                    team_id=orm.team_id,
                    user_id=orm.user_id,
                    name=orm.name,
                    email=orm.email,
                    is_active=orm.is_active,
                    joined_at=orm.joined_at,
                    created_at=orm.created_at,
                    updated_at=orm.updated_at,
                )
                for orm in orm_members
            ]

        finally:
            session.close()

    def get_team_member_by_id(self, team_member_id: str) -> Optional[TeamMember]:
        """Get a team member by id.

        Args:
            team_member_id: Team member identifier

        Returns:
            TeamMember if exists, None otherwise
        """
        session = self.db_connection.get_session()
        try:
            orm_member = session.query(TeamMemberORM).filter(
                TeamMemberORM.id == team_member_id
            ).first()

            if not orm_member:
                return None

            return TeamMember(
                id=orm_member.id,
                team_id=orm_member.team_id,
                user_id=orm_member.user_id,
                name=orm_member.name,
                email=orm_member.email,
                is_active=orm_member.is_active,
                joined_at=orm_member.joined_at,
                created_at=orm_member.created_at,
                updated_at=orm_member.updated_at,
            )

        finally:
            session.close()

    def get_team_member_by_user_id(
        self, team_id: str, user_id: str
    ) -> Optional[TeamMember]:
        """Get a team member by user_id within a team.

        Args:
            team_id: Team identifier
            user_id: User identifier

        Returns:
            TeamMember if exists, None otherwise
        """
        session = self.db_connection.get_session()
        try:
            orm_member = session.query(TeamMemberORM).filter(
                TeamMemberORM.team_id == team_id,
                TeamMemberORM.user_id == user_id,
            ).first()

            if not orm_member:
                return None

            return TeamMember(
                id=orm_member.id,
                team_id=orm_member.team_id,
                user_id=orm_member.user_id,
                name=orm_member.name,
                email=orm_member.email,
                is_active=orm_member.is_active,
                joined_at=orm_member.joined_at,
                created_at=orm_member.created_at,
                updated_at=orm_member.updated_at,
            )

        finally:
            session.close()

    def clear(self) -> None:
        """Clear all stored team members (for testing)."""
        session = self.db_connection.get_session()
        try:
            session.query(TeamMemberORM).delete()
            session.commit()
        finally:
            session.close()
