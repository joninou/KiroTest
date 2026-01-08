"""Mood conversion service for emoji to numeric and vice versa."""

from src.models.mood import Mood


class MoodConverter:
    """Service for converting between emoji and numeric mood representations."""

    @staticmethod
    def emoji_to_numeric(emoji: str) -> int:
        """Convert emoji to numeric value (1-5).

        Args:
            emoji: The emoji character

        Returns:
            Numeric value (1-5)

        Raises:
            ValueError: If emoji is not a valid mood emoji
        """
        mood = Mood.from_emoji(emoji)
        return mood.numeric_value

    @staticmethod
    def numeric_to_emoji(value: int) -> str:
        """Convert numeric value (1-5) to emoji.

        Args:
            value: Numeric value (1-5)

        Returns:
            Emoji character

        Raises:
            ValueError: If value is not in range 1-5
        """
        mood = Mood.from_numeric(value)
        return mood.emoji

    @staticmethod
    def is_valid_emoji(emoji: str) -> bool:
        """Check if emoji is a valid mood emoji.

        Args:
            emoji: The emoji character

        Returns:
            True if valid, False otherwise
        """
        try:
            Mood.from_emoji(emoji)
            return True
        except ValueError:
            return False

    @staticmethod
    def is_valid_numeric(value: int) -> bool:
        """Check if numeric value is valid (1-5).

        Args:
            value: Numeric value

        Returns:
            True if valid, False otherwise
        """
        try:
            Mood.from_numeric(value)
            return True
        except ValueError:
            return False
