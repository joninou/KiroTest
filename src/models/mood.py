"""Mood data model and related types."""

from enum import Enum
from typing import Dict


class Mood(Enum):
    """Mood enum with emoji and numeric value mappings."""

    VERY_SAD = ("😢", 1)
    SAD = ("😕", 2)
    NEUTRAL = ("😐", 3)
    HAPPY = ("🙂", 4)
    VERY_HAPPY = ("😄", 5)

    def __init__(self, emoji: str, numeric_value: int):
        self.emoji = emoji
        self.numeric_value = numeric_value

    @classmethod
    def from_emoji(cls, emoji: str) -> "Mood":
        """Get Mood enum from emoji string.

        Args:
            emoji: The emoji character

        Returns:
            Mood enum value

        Raises:
            ValueError: If emoji is not a valid mood emoji
        """
        for mood in cls:
            if mood.emoji == emoji:
                return mood
        raise ValueError(f"Invalid mood emoji: {emoji}")

    @classmethod
    def from_numeric(cls, value: int) -> "Mood":
        """Get Mood enum from numeric value.

        Args:
            value: Numeric value (1-5)

        Returns:
            Mood enum value

        Raises:
            ValueError: If value is not in range 1-5
        """
        for mood in cls:
            if mood.numeric_value == value:
                return mood
        raise ValueError(f"Invalid mood numeric value: {value}")

    @classmethod
    def get_all_emojis(cls) -> list[str]:
        """Get all valid mood emojis.

        Returns:
            List of emoji strings
        """
        return [mood.emoji for mood in cls]

    @classmethod
    def get_all_numeric_values(cls) -> list[int]:
        """Get all valid numeric values.

        Returns:
            List of numeric values (1-5)
        """
        return [mood.numeric_value for mood in cls]
