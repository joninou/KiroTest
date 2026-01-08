"""Property-based tests for Mood conversion round-trip (Property 1)."""

import pytest
from hypothesis import given, strategies as st

from src.models.mood import Mood
from src.services.mood_converter import MoodConverter


class TestMoodConverter:
    """Tests for MoodConverter service."""

    def test_emoji_to_numeric_valid_emojis(self):
        """Test conversion of all valid emojis to numeric values."""
        assert MoodConverter.emoji_to_numeric("😢") == 1
        assert MoodConverter.emoji_to_numeric("😕") == 2
        assert MoodConverter.emoji_to_numeric("😐") == 3
        assert MoodConverter.emoji_to_numeric("🙂") == 4
        assert MoodConverter.emoji_to_numeric("😄") == 5

    def test_numeric_to_emoji_valid_values(self):
        """Test conversion of all valid numeric values to emojis."""
        assert MoodConverter.numeric_to_emoji(1) == "😢"
        assert MoodConverter.numeric_to_emoji(2) == "😕"
        assert MoodConverter.numeric_to_emoji(3) == "😐"
        assert MoodConverter.numeric_to_emoji(4) == "🙂"
        assert MoodConverter.numeric_to_emoji(5) == "😄"

    def test_emoji_to_numeric_invalid_emoji(self):
        """Test that invalid emoji raises ValueError."""
        with pytest.raises(ValueError):
            MoodConverter.emoji_to_numeric("🎉")

    def test_numeric_to_emoji_invalid_value(self):
        """Test that invalid numeric value raises ValueError."""
        with pytest.raises(ValueError):
            MoodConverter.numeric_to_emoji(6)
        with pytest.raises(ValueError):
            MoodConverter.numeric_to_emoji(0)

    def test_is_valid_emoji(self):
        """Test emoji validation."""
        assert MoodConverter.is_valid_emoji("😢") is True
        assert MoodConverter.is_valid_emoji("😄") is True
        assert MoodConverter.is_valid_emoji("🎉") is False

    def test_is_valid_numeric(self):
        """Test numeric value validation."""
        assert MoodConverter.is_valid_numeric(1) is True
        assert MoodConverter.is_valid_numeric(5) is True
        assert MoodConverter.is_valid_numeric(0) is False
        assert MoodConverter.is_valid_numeric(6) is False

    @given(st.sampled_from(Mood.get_all_emojis()))
    def test_emoji_to_numeric_round_trip(self, emoji: str):
        """Property 1: Emoji to Numeric Conversion Consistency.

        For any emoji mood value, converting it to numeric and back to emoji
        SHALL produce the original emoji value.

        **Validates: Requirements 2.4**
        """
        numeric = MoodConverter.emoji_to_numeric(emoji)
        result_emoji = MoodConverter.numeric_to_emoji(numeric)
        assert result_emoji == emoji

    @given(st.sampled_from(Mood.get_all_numeric_values()))
    def test_numeric_to_emoji_round_trip(self, numeric: int):
        """Property 1 (reverse): Numeric to Emoji Conversion Consistency.

        For any numeric mood value, converting it to emoji and back to numeric
        SHALL produce the original numeric value.

        **Validates: Requirements 2.4**
        """
        emoji = MoodConverter.numeric_to_emoji(numeric)
        result_numeric = MoodConverter.emoji_to_numeric(emoji)
        assert result_numeric == numeric
