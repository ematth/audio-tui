"""
ASCII waveform renderer.

Renders audio samples as vertical bars with zoom and scroll support.
"""

import numpy as np

from ui.theme import Theme


class WaveformRenderer:
    """
    Renders audio waveform as vertical bars.

    Each column is a vertical bar whose height corresponds to amplitude.
    Supports zooming and horizontal scrolling.
    """

    FULL_BLOCK = "█"

    def __init__(self, width: int, height: int, theme: Theme):
        """
        Initialize waveform renderer.

        Args:
            width: Display width in characters
            height: Display height in characters (will be made odd)
            theme: Color theme
        """
        self.width = width
        # Ensure odd height for single center row
        self.height = height if height % 2 == 1 else height - 1
        self.theme = theme
        self.zoom_level = 1.0  # 1.0 = fit all, >1 = zoomed in
        self.scroll_offset = 0.0  # 0.0 to 1.0, position in waveform
        self.playback_position: float | None = None  # 0.0 to 1.0, or None if not playing

    def set_size(self, width: int, height: int) -> None:
        """
        Update display dimensions.

        Args:
            width: New width
            height: New height (will be made odd)
        """
        self.width = width
        self.height = height if height % 2 == 1 else height - 1

    def zoom_in(self) -> None:
        """Zoom in on waveform."""
        self.zoom_level = min(100.0, self.zoom_level * 1.5)

    def zoom_out(self) -> None:
        """Zoom out on waveform."""
        self.zoom_level = max(1.0, self.zoom_level / 1.5)

    def scroll_left(self) -> None:
        """Scroll waveform left."""
        step = 0.1 / self.zoom_level
        self.scroll_offset = max(0.0, self.scroll_offset - step)

    def scroll_right(self) -> None:
        """Scroll waveform right."""
        step = 0.1 / self.zoom_level
        max_offset = 1.0 - (1.0 / self.zoom_level)
        self.scroll_offset = min(max(0.0, max_offset), self.scroll_offset + step)

    def set_playback_position(self, position: float | None) -> None:
        """
        Set the playback position indicator.

        Args:
            position: Position as fraction 0.0-1.0, or None to hide
        """
        self.playback_position = position

    def _downsample(self, samples: np.ndarray, target_width: int) -> np.ndarray:
        """
        Downsample audio to fit display width.

        Args:
            samples: Audio samples
            target_width: Number of columns to render

        Returns:
            Array of peak values (0-1) for each column
        """
        if len(samples) == 0:
            return np.zeros(target_width)

        # Handle stereo by taking max of channels
        if samples.ndim == 2:
            samples = np.max(np.abs(samples), axis=1)
        else:
            samples = np.abs(samples)

        # Convert to float for normalization
        samples = samples.astype(np.float64)

        # Calculate visible range based on zoom and scroll
        visible_fraction = 1.0 / self.zoom_level
        start_fraction = self.scroll_offset
        end_fraction = min(1.0, start_fraction + visible_fraction)

        start_idx = int(start_fraction * len(samples))
        end_idx = int(end_fraction * len(samples))
        end_idx = max(start_idx + 1, end_idx)

        visible_samples = samples[start_idx:end_idx]

        if len(visible_samples) == 0:
            return np.zeros(target_width)

        # Find global max for consistent scaling
        global_max = np.max(samples) if np.max(samples) > 0 else 1.0

        # Downsample by taking max in each bucket
        samples_per_col = len(visible_samples) / target_width
        peaks = np.zeros(target_width)

        for i in range(target_width):
            start = int(i * samples_per_col)
            end = int((i + 1) * samples_per_col)
            end = max(start + 1, min(end, len(visible_samples)))

            if start < len(visible_samples):
                peaks[i] = np.max(visible_samples[start:end])

        # Normalize to 0-1 using global max
        peaks = peaks / global_max

        # Apply minimum visibility - even quiet sections show something
        min_visible = 0.05
        peaks = np.where(peaks > 0.001, np.maximum(peaks, min_visible), peaks)

        return peaks

    def _get_playback_column(self) -> int | None:
        """
        Get the column for the playback position indicator.

        Returns:
            Column index or None if not visible
        """
        if self.playback_position is None:
            return None

        visible_fraction = 1.0 / self.zoom_level
        start_fraction = self.scroll_offset
        end_fraction = start_fraction + visible_fraction

        # Check if playback position is visible
        if self.playback_position < start_fraction or self.playback_position > end_fraction:
            return None

        # Map to column
        col = int((self.playback_position - start_fraction) / visible_fraction * self.width)
        return max(0, min(self.width - 1, col))

    def get_placement_guides(self) -> tuple[int, int]:
        """
        Get the columns where [ and ] will place selection markers.

        Returns:
            Tuple of (start_guide_col, end_guide_col)
        """
        return (self.width // 4, 3 * self.width // 4)

    def render(
        self,
        samples: np.ndarray,
        selection_start: int = 0,
        selection_end: int = 0,
        num_samples: int = 0,
    ) -> list[tuple[list[str], int, int, int | None, int | None, int, int]]:
        """
        Render waveform as vertical bars.

        Args:
            samples: Audio samples to render
            selection_start: Selection start sample index
            selection_end: Selection end sample index
            num_samples: Total number of samples (for selection calc)

        Returns:
            List of tuples: (column_chars, sel_start_col, sel_end_col, 
                            marker_start_col, marker_end_col, guide_start, guide_end)
        """
        if num_samples == 0:
            num_samples = len(samples)

        peaks = self._downsample(samples, self.width)

        # Calculate selection columns
        visible_fraction = 1.0 / self.zoom_level
        start_fraction = self.scroll_offset
        end_fraction = start_fraction + visible_fraction

        sel_start_frac = selection_start / num_samples if num_samples > 0 else 0
        sel_end_frac = selection_end / num_samples if num_samples > 0 else 0

        # Map selection to visible columns
        sel_start_col = -1
        sel_end_col = -1

        if sel_end_frac > start_fraction and sel_start_frac < end_fraction:
            visible_sel_start = max(sel_start_frac, start_fraction)
            visible_sel_end = min(sel_end_frac, end_fraction)

            sel_start_col = int(
                (visible_sel_start - start_fraction) / visible_fraction * self.width
            )
            sel_end_col = int(
                (visible_sel_end - start_fraction) / visible_fraction * self.width
            )

        # Calculate marker columns (selection start/end indicators)
        # Only show markers if selection is NOT the entire waveform
        marker_start_col = None
        marker_end_col = None
        is_full_selection = (selection_start == 0 and selection_end == num_samples)

        if not is_full_selection:
            if sel_start_frac >= start_fraction and sel_start_frac <= end_fraction:
                marker_start_col = int(
                    (sel_start_frac - start_fraction) / visible_fraction * self.width
                )
                marker_start_col = max(0, min(self.width - 1, marker_start_col))

            if sel_end_frac >= start_fraction and sel_end_frac <= end_fraction:
                marker_end_col = int(
                    (sel_end_frac - start_fraction) / visible_fraction * self.width
                )
                marker_end_col = max(0, min(self.width - 1, marker_end_col))

        # Get placement guide columns
        guide_start, guide_end = self.get_placement_guides()

        # Get playback column
        playback_col = self._get_playback_column()

        # Convert peaks to bar heights in rows
        # With odd height, we have a true center row at index half_height
        half_height = self.height // 2  # Number of rows above AND below center

        # Bar heights: how many rows above/below center each bar extends
        # A bar_height of 0 means it only fills the center row (quietest)
        # A bar_height of half_height means it fills from top to bottom (loudest)
        bar_heights = np.zeros(self.width, dtype=int)
        for col in range(self.width):
            if peaks[col] > 0:
                # Scale peak (0-1) to bar height (0 to half_height)
                # peak of 0 -> 0 rows (only center)
                # peak of 1.0 -> half_height rows above/below center
                scaled_height = peaks[col] * half_height
                # Round: if less than 0.5, it's 0 (only center row)
                # Otherwise round normally
                if scaled_height < 0.5:
                    bar_heights[col] = 0
                else:
                    bar_heights[col] = int(scaled_height + 0.5)

        lines = []

        # Top half: row 0 is top, row (half_height-1) is row just above center
        for row in range(half_height):
            row_chars = []
            # How many rows above center is this row?
            rows_above_center = half_height - row

            for col in range(self.width):
                if playback_col is not None and col == playback_col:
                    row_chars.append("|")
                elif bar_heights[col] >= rows_above_center:
                    row_chars.append(self.FULL_BLOCK)
                else:
                    row_chars.append(" ")

            lines.append((row_chars, sel_start_col, sel_end_col, marker_start_col, marker_end_col, guide_start, guide_end))

        # Center row (index = half_height): show block for any signal, dash for silence
        row_chars = []
        for col in range(self.width):
            if playback_col is not None and col == playback_col:
                row_chars.append("|")
            elif peaks[col] > 0:
                # Show block for any signal, even if bar_height is 0 (quietest)
                row_chars.append(self.FULL_BLOCK)
            else:
                row_chars.append("-")
        lines.append((row_chars, sel_start_col, sel_end_col, marker_start_col, marker_end_col, guide_start, guide_end))

        # Bottom half: row 0 is row just below center, row (half_height-1) is bottom
        for row in range(half_height):
            row_chars = []
            # How many rows below center is this row?
            rows_below_center = row + 1

            for col in range(self.width):
                if playback_col is not None and col == playback_col:
                    row_chars.append("|")
                elif bar_heights[col] >= rows_below_center:
                    row_chars.append(self.FULL_BLOCK)
                else:
                    row_chars.append(" ")

            lines.append((row_chars, sel_start_col, sel_end_col, marker_start_col, marker_end_col, guide_start, guide_end))

        return lines

    def get_sample_at_column(self, col: int, total_samples: int) -> int:
        """
        Get the sample index at a given column.

        Args:
            col: Column index
            total_samples: Total number of samples

        Returns:
            Sample index
        """
        visible_fraction = 1.0 / self.zoom_level
        start_fraction = self.scroll_offset

        col_fraction = col / self.width
        sample_fraction = start_fraction + col_fraction * visible_fraction

        return int(sample_fraction * total_samples)
