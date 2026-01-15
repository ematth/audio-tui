"""Tests for the theme module."""

from ui.theme import DEFAULT_THEME, Theme, rgb_to_ansi, rgb_to_ansi_bg


class TestTheme:
    """Tests for Theme class."""

    def test_base_color(self):
        """Test base color returns correct RGB."""
        theme = Theme(100, 150, 200)
        assert theme.base == (100, 150, 200)

    def test_darkest_shade(self):
        """Test darkest shade is 10% brightness."""
        theme = Theme(100, 100, 100)
        assert theme.darkest == (10, 10, 10)

    def test_darker_shade(self):
        """Test darker shade is 30% brightness."""
        theme = Theme(100, 100, 100)
        assert theme.darker == (30, 30, 30)

    def test_dark_shade(self):
        """Test dark shade is 50% brightness."""
        theme = Theme(100, 100, 100)
        assert theme.dark == (50, 50, 50)

    def test_light_shade(self):
        """Test light shade blends toward white."""
        theme = Theme(100, 100, 100)
        r, g, b = theme.light
        assert r > 100
        assert g > 100
        assert b > 100

    def test_lighter_shade(self):
        """Test lighter shade blends more toward white."""
        theme = Theme(100, 100, 100)
        light = theme.light
        lighter = theme.lighter
        assert lighter[0] > light[0]
        assert lighter[1] > light[1]
        assert lighter[2] > light[2]

    def test_bg_color(self):
        """Test background is very dark."""
        theme = Theme(100, 100, 100)
        assert theme.bg == (5, 5, 5)

    def test_clamp_prevents_overflow(self):
        """Test _clamp keeps values in 0-255 range."""
        theme = Theme(255, 255, 255)
        # Light shade should not exceed 255
        r, g, b = theme.light
        assert 0 <= r <= 255
        assert 0 <= g <= 255
        assert 0 <= b <= 255

    def test_clamp_prevents_underflow(self):
        """Test _clamp keeps values >= 0."""
        theme = Theme(0, 0, 0)
        r, g, b = theme.darkest
        assert r >= 0
        assert g >= 0
        assert b >= 0

    def test_default_theme_is_green(self):
        """Test default theme is green."""
        r, g, b = DEFAULT_THEME.base
        assert g > r
        assert g > b


class TestAnsiConversion:
    """Tests for ANSI color conversion functions."""

    def test_rgb_to_ansi_format(self):
        """Test RGB to ANSI foreground format."""
        result = rgb_to_ansi(100, 150, 200)
        assert result == "\033[38;2;100;150;200m"

    def test_rgb_to_ansi_bg_format(self):
        """Test RGB to ANSI background format."""
        result = rgb_to_ansi_bg(100, 150, 200)
        assert result == "\033[48;2;100;150;200m"

    def test_rgb_to_ansi_black(self):
        """Test black color conversion."""
        result = rgb_to_ansi(0, 0, 0)
        assert result == "\033[38;2;0;0;0m"

    def test_rgb_to_ansi_white(self):
        """Test white color conversion."""
        result = rgb_to_ansi(255, 255, 255)
        assert result == "\033[38;2;255;255;255m"
