"""MoodCheckIn data model."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from uuid import uuid4

from src.services.mood_converter import MoodConverter


@dataclass
class MoodCheckIn:
    """Represents a mood check-in submission by a team member."""

    team_member_id: str
    emoji: str
    timestamp: datetime
    id: str = field(default_factory=lambda: str(uuid4()))
    numeric_value: int = field(init=False)
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def __post_init__(self):
        """Validate and convert emoji to numeric value."""
        if not MoodConverter.is_valid_emoji(self.emoji):
            raise ValueError(f"Invalid mood emoji: {self.emoji}")
        self.numeric_value = MoodConverter.emoji_to_numeric(self.emoji)

    def update_emoji(self, new_emoji: str) -> None:
        """Update the mood emoji and numeric value.

        Args:
            new_emoji: New emoji value

        Raises:
            ValueError: If emoji is not valid
        """
        if not MoodConverter.is_valid_emoji(new_emoji):
            raise ValueError(f"Invalid mood emoji: {new_emoji}")
        self.emoji = new_emoji
        self.numeric_value = MoodConverter.emoji_to_numeric(new_emoji)
        self.updated_at = datetime.now(timezone.utc)

    def to_dict(self) -> dict:
        """Convert to dictionary representation.

        Returns:
            Dictionary with all fields
        """
        return {
            "id": self.id,
            "team_member_id": self.team_member_id,
            "emoji": self.emoji,
            "numeric_value": self.numeric_value,
            "timestamp": self.timestamp.isoformat(),
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }

    @classmethod
    def from_dict(cls, data: dict) -> "MoodCheckIn":
        """Create from dictionary representation.

        Args:
            data: Dictionary with check-in data

        Returns:
            MoodCheckIn instance
        """
        return cls(
            id=data.get("id", str(uuid4())),
            team_member_id=data["team_member_id"],
            emoji=data["emoji"],
            timestamp=datetime.fromisoformat(data["timestamp"]),
            created_at=datetime.fromisoformat(data.get("created_at", datetime.now(timezone.utc).isoformat())),
            updated_at=datetime.fromisoformat(data.get("updated_at", datetime.now(timezone.utc).isoformat())),
        )
