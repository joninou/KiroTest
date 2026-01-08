"""TeamMember data model."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from uuid import uuid4


@dataclass
class TeamMember:
    """Represents a team member who can submit mood check-ins."""

    team_id: str
    user_id: str
    name: str
    email: str
    id: str = field(default_factory=lambda: str(uuid4()))
    joined_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    is_active: bool = True
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def __post_init__(self):
        """Validate required fields."""
        if not self.team_id or not isinstance(self.team_id, str):
            raise ValueError("team_id is required and must be a string")
        if not self.user_id or not isinstance(self.user_id, str):
            raise ValueError("user_id is required and must be a string")
        if not self.name or not isinstance(self.name, str):
            raise ValueError("name is required and must be a string")
        if not self.email or not isinstance(self.email, str):
            raise ValueError("email is required and must be a string")
        if "@" not in self.email:
            raise ValueError("email must be a valid email address")

    def deactivate(self) -> None:
        """Deactivate the team member.

        This marks the member as inactive without deleting their data.
        """
        self.is_active = False
        self.updated_at = datetime.now(timezone.utc)

    def activate(self) -> None:
        """Activate the team member."""
        self.is_active = True
        self.updated_at = datetime.now(timezone.utc)

    def to_dict(self) -> dict:
        """Convert to dictionary representation.

        Returns:
            Dictionary with all fields
        """
        return {
            "id": self.id,
            "team_id": self.team_id,
            "user_id": self.user_id,
            "name": self.name,
            "email": self.email,
            "joined_at": self.joined_at.isoformat(),
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }

    @classmethod
    def from_dict(cls, data: dict) -> "TeamMember":
        """Create from dictionary representation.

        Args:
            data: Dictionary with team member data

        Returns:
            TeamMember instance
        """
        return cls(
            id=data.get("id", str(uuid4())),
            team_id=data["team_id"],
            user_id=data["user_id"],
            name=data["name"],
            email=data["email"],
            joined_at=datetime.fromisoformat(data.get("joined_at", datetime.now(timezone.utc).isoformat())),
            is_active=data.get("is_active", True),
            created_at=datetime.fromisoformat(data.get("created_at", datetime.now(timezone.utc).isoformat())),
            updated_at=datetime.fromisoformat(data.get("updated_at", datetime.now(timezone.utc).isoformat())),
        )
