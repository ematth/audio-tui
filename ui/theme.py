"""
Monochromatic color palette system for the Audio TUI.

Generates shades from a single base RGB color.
"""

from dataclasses import dataclass


@dataclass
class Theme:
    """
    Monochromatic theme with shades derived from a base color.

    Args:
        base_r: Red component (0-255)
        base_g: Green component (0-255)
        base_b: Blue component (0-255)
    """

    base_r: int
    base_g: int
    base_b: int

    def _clamp(self, value: int) -> int:
        """Clamp value to 0-255 range."""
        return max(0, min(255, value))

    def _shade(self, factor: float) -> tuple[int, int, int]:
        """
        Generate a shade by multiplying base color by factor.

        Args:
            factor: Brightness multiplier (0.0 = black, 1.0 = base, >1.0 = lighter)

        Returns:
            RGB tuple
        """
        return (
            self._clamp(int(self.base_r * factor)),
            self._clamp(int(self.base_g * factor)),
            self._clamp(int(self.base_b * factor)),
        )

    @property
    def darkest(self) -> tuple[int, int, int]:
        """Darkest shade (10% brightness)."""
        return self._shade(0.1)

    @property
    def darker(self) -> tuple[int, int, int]:
        """Darker shade (30% brightness)."""
        return self._shade(0.3)

    @property
    def dark(self) -> tuple[int, int, int]:
        """Dark shade (50% brightness)."""
        return self._shade(0.5)

    @property
    def base(self) -> tuple[int, int, int]:
        """Base color (100% brightness)."""
        return (self.base_r, self.base_g, self.base_b)

    @property
    def light(self) -> tuple[int, int, int]:
        """Light shade (blend toward white)."""
        return (
            self._clamp(self.base_r + (255 - self.base_r) // 3),
            self._clamp(self.base_g + (255 - self.base_g) // 3),
            self._clamp(self.base_b + (255 - self.base_b) // 3),
        )

    @property
    def lighter(self) -> tuple[int, int, int]:
        """Lighter shade (more blend toward white)."""
        return (
            self._clamp(self.base_r + 2 * (255 - self.base_r) // 3),
            self._clamp(self.base_g + 2 * (255 - self.base_g) // 3),
            self._clamp(self.base_b + 2 * (255 - self.base_b) // 3),
        )

    @property
    def bg(self) -> tuple[int, int, int]:
        """Background color (very dark)."""
        return self._shade(0.05)

    @property
    def fg(self) -> tuple[int, int, int]:
        """Foreground/text color (light)."""
        return self.light

    @property
    def highlight(self) -> tuple[int, int, int]:
        """Highlight color for selections."""
        return self.base

    @property
    def muted(self) -> tuple[int, int, int]:
        """Muted color for inactive elements."""
        return self.darker


# Default green theme (matches mockup)
DEFAULT_THEME = Theme(34, 197, 94)  # A nice green


def rgb_to_ansi(r: int, g: int, b: int) -> str:
    """
    Convert RGB to ANSI 24-bit color escape sequence.

    Args:
        r: Red (0-255)
        g: Green (0-255)
        b: Blue (0-255)

    Returns:
        ANSI escape sequence string
    """
    return f"\033[38;2;{r};{g};{b}m"


def rgb_to_ansi_bg(r: int, g: int, b: int) -> str:
    """
    Convert RGB to ANSI 24-bit background color escape sequence.

    Args:
        r: Red (0-255)
        g: Green (0-255)
        b: Blue (0-255)

    Returns:
        ANSI escape sequence string
    """
    return f"\033[48;2;{r};{g};{b}m"
