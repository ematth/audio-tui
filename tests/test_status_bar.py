"""Tests for status bar UI component."""

import pytest

from ui.status_bar import StatusBar
from ui.theme import Theme


@pytest.fixture
def status_bar():
    """Create a status bar for testing."""
    theme = Theme(100, 200, 100)
    return StatusBar(width=80, theme=theme)


class TestStatusBar:
    """Tests for StatusBar class."""

    def test_init(self, status_bar):
        """Test status bar initialization."""
        assert status_bar.width == 80
        assert status_bar.message == ""
        assert status_bar.message_timeout == 0

    def test_set_width(self, status_bar):
        """Test set_width updates width."""
        status_bar.set_width(100)
        assert status_bar.width == 100

    def test_set_message(self, status_bar):
        """Test set_message sets message and timeout."""
        status_bar.set_message("Test message", timeout=10)
        assert status_bar.message == "Test message"
        assert status_bar.message_timeout == 10

    def test_tick_decrements_timeout(self, status_bar):
        """Test tick decrements message timeout."""
        status_bar.set_message("Test", timeout=5)
        status_bar.tick()
        assert status_bar.message_timeout == 4

    def test_tick_clears_message_at_zero(self, status_bar):
        """Test tick clears message when timeout reaches zero."""
        status_bar.set_message("Test", timeout=1)
        status_bar.tick()
        assert status_bar.message_timeout == 0
        assert status_bar.message == ""

    def test_tick_does_nothing_when_no_message(self, status_bar):
        """Test tick does nothing when no message."""
        status_bar.tick()
        assert status_bar.message_timeout == 0

    def test_render_returns_string(self, status_bar):
        """Test render returns a string."""
        result = status_bar.render(
            zoom_level=1.0,
            selection_start=0,
            selection_end=44100,
            total_samples=88200,
            sample_rate=44100,
            filename="test.wav",
        )
        assert isinstance(result, str)

    def test_render_respects_width(self, status_bar):
        """Test render respects width limit."""
        result = status_bar.render(
            zoom_level=1.0,
            selection_start=0,
            selection_end=44100,
            total_samples=88200,
            sample_rate=44100,
            filename="test.wav",
        )
        assert len(result) <= status_bar.width

    def test_render_shows_filename(self, status_bar):
        """Test render includes filename."""
        result = status_bar.render(
            zoom_level=1.0,
            selection_start=0,
            selection_end=44100,
            total_samples=88200,
            sample_rate=44100,
            filename="myfile.wav",
        )
        assert "myfile.wav" in result

    def test_render_shows_zoom(self, status_bar):
        """Test render includes zoom level."""
        result = status_bar.render(
            zoom_level=2.5,
            selection_start=0,
            selection_end=44100,
            total_samples=88200,
            sample_rate=44100,
        )
        assert "2.5x" in result

    def test_render_shows_message_when_set(self, status_bar):
        """Test render shows message when set."""
        status_bar.set_message("Custom message")
        result = status_bar.render(
            zoom_level=1.0,
            selection_start=0,
            selection_end=44100,
            total_samples=88200,
            sample_rate=44100,
        )
        assert "Custom message" in result

    def test_render_help_returns_string(self, status_bar):
        """Test render_help returns a string."""
        result = status_bar.render_help()
        assert isinstance(result, str)

    def test_render_help_contains_key_bindings(self, status_bar):
        """Test render_help contains key binding info."""
        result = status_bar.render_help()
        assert "scroll" in result.lower() or "zoom" in result.lower()

    def test_render_formats_time_correctly(self, status_bar):
        """Test time formatting in render."""
        result = status_bar.render(
            zoom_level=1.0,
            selection_start=0,
            selection_end=44100,  # 1 second
            total_samples=132300,  # 3 seconds
            sample_rate=44100,
        )
        # Should show times in M:SS.ss format
        assert ":" in result
