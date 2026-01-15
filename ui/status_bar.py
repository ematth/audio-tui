"""
Status bar UI component.

Displays zoom level, selection info, and status messages.
"""

from ui.theme import Theme


class StatusBar:
    """
    Status bar showing current state and controls.
    """

    def __init__(self, width: int, theme: Theme):
        """
        Initialize status bar.

        Args:
            width: Bar width in characters
            theme: Color theme
        """
        self.width = width
        self.theme = theme
        self.message = ""
        self.message_timeout = 0

    def set_width(self, width: int) -> None:
        """
        Update bar width.

        Args:
            width: New width
        """
        self.width = width

    def set_message(self, message: str, timeout: int = 50) -> None:
        """
        Set a temporary status message.

        Args:
            message: Message to display
            timeout: Number of render cycles to show message
        """
        self.message = message
        self.message_timeout = timeout

    def tick(self) -> None:
        """Decrement message timeout."""
        if self.message_timeout > 0:
            self.message_timeout -= 1
            if self.message_timeout == 0:
                self.message = ""

    def render(
        self,
        zoom_level: float,
        selection_start: int,
        selection_end: int,
        total_samples: int,
        sample_rate: int,
        filename: str = "",
    ) -> str:
        """
        Render the status bar.

        Args:
            zoom_level: Current zoom level
            selection_start: Selection start sample
            selection_end: Selection end sample
            total_samples: Total samples in audio
            sample_rate: Sample rate in Hz
            filename: Current filename

        Returns:
            Rendered status bar string
        """
        # Format times
        def format_time(samples: int) -> str:
            seconds = samples / sample_rate if sample_rate > 0 else 0
            mins = int(seconds // 60)
            secs = seconds % 60
            return f"{mins}:{secs:05.2f}"

        sel_start_time = format_time(selection_start)
        sel_end_time = format_time(selection_end)
        total_time = format_time(total_samples)

        # Build status parts
        left = f" {filename}" if filename else ""

        if self.message:
            center = f" {self.message} "
        else:
            center = f" [{sel_start_time} - {sel_end_time}] / {total_time} "

        right = f" Zoom: {zoom_level:.1f}x (-/+) "

        # Calculate padding
        left_width = len(left)
        right_width = len(right)
        center_width = len(center)

        available = self.width - left_width - right_width
        if available < center_width:
            center = center[: max(0, available)]

        padding_left = (available - len(center)) // 2
        padding_right = available - len(center) - padding_left

        line = left + " " * padding_left + center + " " * padding_right + right

        return line[: self.width]

    def render_help(self) -> str:
        """
        Render help line with key bindings.

        Returns:
            Help string
        """
        help_text = (
            "V/N:scroll  +/-:zoom  Arrows:effects  "
            "Enter:apply  [:start ]:end Esc:clear  "
            "p:play  u:undo  s:save  c:color  q:quit"
        )
        return help_text.center(self.width)[: self.width]
