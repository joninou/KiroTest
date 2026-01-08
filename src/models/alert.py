"""Alert data model."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Literal, Optional
from uuid import uuid4


@dataclass
class Alert:
    """Represents an alert triggered when team mood falls below threshold."""

    team_id: str
    triggered_at: datetime
    current_average: float
    below_threshold_count: int
    id: str = field(default_factory=lambda: str(uuid4()))
    status: Literal["active", "cleared"] = "active"
    cleared_at: Optional[datetime] = None
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def __post_init__(self):
        """Validate required fields."""
        if not self.team_id or not isinstance(self.team_id, str):
            raise ValueError("team_id is required and must be a string")
        if not isinstance(self.triggered_at, datetime):
            raise ValueError("triggered_at must be a datetime object")
        if not isinstance(self.current_average, (int, float)):
            raise ValueError("current_average must be a number")
        if self.current_average < 0 or self.current_average > 5:
            raise ValueError("current_average must be between 0 and 5")
        if not isinstance(self.below_threshold_count, int):
            raise ValueError("below_threshold_count must be an integer")
        if self.below_threshold_count < 0:
            raise ValueError("below_threshold_count must be non-negative")
        if self.status not in ("active", "cleared"):
            raise ValueError("status must be 'active' or 'cleared'")
        if self.status == "cleared" and self.cleared_at is None:
            raise ValueError("cleared_at must be set when status is 'cleared'")

    def clear(self) -> None:
        """Clear the alert by setting status to cleared and recording the time.

        Raises:
            ValueError: If alert is already cleared
        """
        if self.status == "cleared":
            raise ValueError("Alert is already cleared")
        self.status = "cleared"
        self.cleared_at = datetime.now(timezone.utc)
        self.updated_at = datetime.now(timezone.utc)

    def to_dict(self) -> dict:
        """Convert to dictionary representation.

        Returns:
            Dictionary with all fields
        """
        return {
            "id": self.id,
            "team_id": self.team_id,
            "triggered_at": self.triggered_at.isoformat(),
            "current_average": self.current_average,
            "below_threshold_count": self.below_threshold_count,
            "status": self.status,
            "cleared_at": self.cleared_at.isoformat() if self.cleared_at else None,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Alert":
        """Create from dictionary representation.

        Args:
            data: Dictionary with alert data

        Returns:
            Alert instance
        """
        return cls(
            id=data.get("id", str(uuid4())),
            team_id=data["team_id"],
            triggered_at=datetime.fromisoformat(data["triggered_at"]),
            current_average=data["current_average"],
            below_threshold_count=data["below_threshold_count"],
            status=data.get("status", "active"),
            cleared_at=datetime.fromisoformat(data["cleared_at"]) if data.get("cleared_at") else None,
            created_at=datetime.fromisoformat(data.get("created_at", datetime.now(timezone.utc).isoformat())),
            updated_at=datetime.fromisoformat(data.get("updated_at", datetime.now(timezone.utc).isoformat())),
        )
