"""Tests for waveform renderer."""

import numpy as np
import pytest

from ui.theme import Theme
from ui.waveform import WaveformRenderer


@pytest.fixture
def renderer():
    """Create a waveform renderer for testing."""
    theme = Theme(100, 200, 100)
    return WaveformRenderer(width=80, height=11, theme=theme)


class TestWaveformRenderer:
    """Tests for WaveformRenderer class."""

    def test_init(self, renderer):
        """Test renderer initialization."""
        assert renderer.width == 80
        assert renderer.height == 11  # Odd number
        assert renderer.zoom_level == 1.0
        assert renderer.scroll_offset == 0.0

    def test_height_made_odd(self):
        """Test that even height is made odd."""
        theme = Theme(100, 200, 100)
        renderer = WaveformRenderer(width=80, height=10, theme=theme)
        assert renderer.height == 9  # 10 - 1 = 9 (odd)

    def test_set_size(self, renderer):
        """Test set_size updates dimensions."""
        renderer.set_size(100, 20)
        assert renderer.width == 100
        assert renderer.height == 19  # Made odd

    def test_zoom_in(self, renderer):
        """Test zoom_in increases zoom level."""
        initial = renderer.zoom_level
        renderer.zoom_in()
        assert renderer.zoom_level > initial

    def test_zoom_out(self, renderer):
        """Test zoom_out decreases zoom level."""
        renderer.zoom_in()
        renderer.zoom_in()
        level = renderer.zoom_level
        renderer.zoom_out()
        assert renderer.zoom_level < level

    def test_zoom_out_minimum(self, renderer):
        """Test zoom cannot go below 1.0."""
        renderer.zoom_out()
        renderer.zoom_out()
        assert renderer.zoom_level >= 1.0

    def test_zoom_in_maximum(self, renderer):
        """Test zoom has a maximum."""
        for _ in range(50):
            renderer.zoom_in()
        assert renderer.zoom_level <= 100.0

    def test_scroll_left(self, renderer):
        """Test scroll_left decreases offset."""
        renderer.zoom_in()
        renderer.zoom_in()
        renderer.scroll_offset = 0.5
        renderer.scroll_left()
        assert renderer.scroll_offset < 0.5

    def test_scroll_right(self, renderer):
        """Test scroll_right increases offset."""
        renderer.zoom_in()
        renderer.zoom_in()
        initial = renderer.scroll_offset
        renderer.scroll_right()
        assert renderer.scroll_offset > initial

    def test_scroll_left_minimum(self, renderer):
        """Test scroll cannot go below 0."""
        renderer.scroll_left()
        renderer.scroll_left()
        assert renderer.scroll_offset >= 0.0

    def test_render_returns_lines(self, renderer):
        """Test render returns list of lines."""
        samples = np.random.randint(-1000, 1000, 1000, dtype=np.int16)
        lines = renderer.render(samples)
        assert isinstance(lines, list)
        assert len(lines) == renderer.height

    def test_render_line_width(self, renderer):
        """Test rendered lines match width."""
        samples = np.random.randint(-1000, 1000, 1000, dtype=np.int16)
        lines = renderer.render(samples)
        for col_chars, *_ in lines:
            assert len(col_chars) == renderer.width

    def test_render_empty_samples(self, renderer):
        """Test render handles empty samples."""
        samples = np.array([], dtype=np.int16)
        lines = renderer.render(samples)
        assert len(lines) == renderer.height

    def test_render_with_selection(self, renderer):
        """Test render with selection range."""
        samples = np.random.randint(-1000, 1000, 1000, dtype=np.int16)
        lines = renderer.render(
            samples,
            selection_start=100,
            selection_end=500,
            num_samples=1000,
        )
        # Should return lines with selection info
        assert len(lines) == renderer.height

    def test_get_sample_at_column(self, renderer):
        """Test get_sample_at_column returns correct sample."""
        total_samples = 1000

        # At zoom 1.0, column 0 should be sample 0
        sample = renderer.get_sample_at_column(0, total_samples)
        assert sample == 0

        # Last column should be near end
        sample = renderer.get_sample_at_column(renderer.width - 1, total_samples)
        assert sample > 0

    def test_get_sample_at_column_with_zoom(self, renderer):
        """Test get_sample_at_column respects zoom."""
        total_samples = 1000
        renderer.zoom_level = 2.0

        # With 2x zoom, visible range is 0.5 of total
        sample = renderer.get_sample_at_column(renderer.width - 1, total_samples)
        assert sample < total_samples  # Should be less than total

    def test_get_sample_at_column_with_scroll(self, renderer):
        """Test get_sample_at_column respects scroll."""
        total_samples = 1000
        renderer.zoom_level = 2.0
        renderer.scroll_offset = 0.25

        # With scroll, first column should not be sample 0
        sample = renderer.get_sample_at_column(0, total_samples)
        assert sample > 0

    def test_downsample_stereo(self, renderer):
        """Test downsampling handles stereo audio."""
        samples = np.random.randint(-1000, 1000, (1000, 2), dtype=np.int16)
        result = renderer._downsample(samples, 80)
        assert len(result) == 80

    def test_downsample_mono(self, renderer):
        """Test downsampling handles mono audio."""
        samples = np.random.randint(-1000, 1000, 1000, dtype=np.int16)
        result = renderer._downsample(samples, 80)
        assert len(result) == 80

    def test_render_returns_tuple_format(self, renderer):
        """Test render returns correct tuple format."""
        samples = np.random.randint(-1000, 1000, 1000, dtype=np.int16)
        lines = renderer.render(samples, 100, 500, 1000)
        for item in lines:
            assert isinstance(item, tuple)
            assert len(item) == 7  # col_chars, sel_start, sel_end, marker_start, marker_end, guide_start, guide_end
            col_chars, sel_start, sel_end, marker_start, marker_end, guide_start, guide_end = item
            assert isinstance(col_chars, list)
            assert isinstance(sel_start, int)
            assert isinstance(sel_end, int)
            assert isinstance(guide_start, int)
            assert isinstance(guide_end, int)

    def test_minimum_visibility(self, renderer):
        """Test quiet sections still show some waveform."""
        # Create samples with very quiet section
        samples = np.zeros(1000, dtype=np.int16)
        samples[0:100] = 10000  # Loud section
        samples[100:200] = 10  # Very quiet section

        result = renderer._downsample(samples, 100)

        # Quiet section should still have some visibility
        quiet_peaks = result[10:20]
        assert np.any(quiet_peaks > 0)

    def test_playback_position(self, renderer):
        """Test playback position indicator."""
        renderer.set_playback_position(0.5)
        assert renderer.playback_position == 0.5

        renderer.set_playback_position(None)
        assert renderer.playback_position is None

    def test_playback_column_calculation(self, renderer):
        """Test playback column is calculated correctly."""
        renderer.set_playback_position(0.5)
        col = renderer._get_playback_column()
        assert col == renderer.width // 2

    def test_playback_column_with_zoom(self, renderer):
        """Test playback column respects zoom."""
        renderer.zoom_level = 2.0
        renderer.scroll_offset = 0.0
        renderer.set_playback_position(0.25)  # Middle of visible area
        col = renderer._get_playback_column()
        assert col == renderer.width // 2

    def test_playback_column_not_visible(self, renderer):
        """Test playback column returns None when not visible."""
        renderer.zoom_level = 2.0
        renderer.scroll_offset = 0.0
        renderer.set_playback_position(0.75)  # Outside visible area
        col = renderer._get_playback_column()
        assert col is None

    def test_center_row_exists(self, renderer):
        """Test that center row is rendered."""
        samples = np.random.randint(-1000, 1000, 1000, dtype=np.int16)
        lines = renderer.render(samples)
        # With odd height, center row is at height // 2
        center_idx = renderer.height // 2
        center_row = lines[center_idx]
        # Center row should have content
        assert len(center_row[0]) == renderer.width

    def test_placement_guides(self, renderer):
        """Test placement guides are at 1/4 and 3/4 of width."""
        guide_start, guide_end = renderer.get_placement_guides()
        assert guide_start == renderer.width // 4
        assert guide_end == 3 * renderer.width // 4

    def test_single_center_row(self, renderer):
        """Test that there is exactly one center row."""
        # Create silent audio - only center row should have content
        samples = np.zeros(1000, dtype=np.int16)
        lines = renderer.render(samples)

        # Count rows with dashes (center row indicator for silence)
        dash_rows = sum(1 for line in lines if "-" in line[0])
        assert dash_rows == 1  # Only one center row
