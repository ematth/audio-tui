"""Tests for audio processor module."""

import numpy as np
import pytest

from audio.loader import AudioData
from audio.processor import AudioProcessor
from effects.normalize import NormalizeEffect
from effects.reverse import ReverseEffect


@pytest.fixture
def sample_audio_data():
    """Create sample AudioData for testing."""
    samples = np.arange(1000, dtype=np.int16)
    return AudioData(
        samples=samples,
        sample_rate=44100,
        channels=1,
        filepath="test.wav",
        dtype=np.int16,
    )


class TestAudioProcessor:
    """Tests for AudioProcessor class."""

    def test_init_copies_samples(self, sample_audio_data):
        """Test processor copies samples on init."""
        processor = AudioProcessor(sample_audio_data)
        # Modify original
        sample_audio_data.samples[0] = 9999
        # Processor should have original value
        assert processor.samples[0] == 0

    def test_sample_rate_property(self, sample_audio_data):
        """Test sample_rate property."""
        processor = AudioProcessor(sample_audio_data)
        assert processor.sample_rate == 44100

    def test_channels_property(self, sample_audio_data):
        """Test channels property."""
        processor = AudioProcessor(sample_audio_data)
        assert processor.channels == 1

    def test_num_samples_property(self, sample_audio_data):
        """Test num_samples property."""
        processor = AudioProcessor(sample_audio_data)
        assert processor.num_samples == 1000

    def test_duration_property(self, sample_audio_data):
        """Test duration property."""
        processor = AudioProcessor(sample_audio_data)
        expected = 1000 / 44100
        assert abs(processor.duration - expected) < 0.001

    def test_set_selection(self, sample_audio_data):
        """Test setting selection range."""
        processor = AudioProcessor(sample_audio_data)
        processor.set_selection(100, 500)
        assert processor.get_selection() == (100, 500)

    def test_set_selection_clamps_to_bounds(self, sample_audio_data):
        """Test selection is clamped to valid range."""
        processor = AudioProcessor(sample_audio_data)
        processor.set_selection(-100, 2000)
        start, end = processor.get_selection()
        assert start >= 0
        assert end <= processor.num_samples

    def test_set_selection_swaps_if_reversed(self, sample_audio_data):
        """Test selection swaps start/end if reversed."""
        processor = AudioProcessor(sample_audio_data)
        processor.set_selection(500, 100)
        start, end = processor.get_selection()
        assert start < end

    def test_select_all(self, sample_audio_data):
        """Test select_all selects entire audio."""
        processor = AudioProcessor(sample_audio_data)
        processor.set_selection(100, 200)  # Partial selection
        processor.select_all()
        assert processor.get_selection() == (0, 1000)

    def test_apply_effect(self, sample_audio_data):
        """Test applying effect to selection."""
        processor = AudioProcessor(sample_audio_data)
        processor.set_selection(0, 100)

        effect = ReverseEffect()
        processor.apply_effect(effect)

        # First 100 samples should be reversed
        expected = np.arange(99, -1, -1, dtype=np.int16)
        np.testing.assert_array_equal(processor.samples[:100], expected)

    def test_apply_effect_only_affects_selection(self, sample_audio_data):
        """Test effect only affects selected region."""
        processor = AudioProcessor(sample_audio_data)
        processor.set_selection(100, 200)

        original_before = processor.samples[:100].copy()
        original_after = processor.samples[200:].copy()

        effect = ReverseEffect()
        processor.apply_effect(effect)

        # Before and after selection should be unchanged
        np.testing.assert_array_equal(processor.samples[:100], original_before)
        np.testing.assert_array_equal(processor.samples[200:], original_after)

    def test_undo_restores_previous_state(self, sample_audio_data):
        """Test undo restores previous state."""
        processor = AudioProcessor(sample_audio_data)
        original = processor.samples.copy()

        processor.select_all()
        effect = ReverseEffect()
        processor.apply_effect(effect)

        # Undo
        result = processor.undo()
        assert result is True
        np.testing.assert_array_equal(processor.samples, original)

    def test_undo_returns_false_when_empty(self, sample_audio_data):
        """Test undo returns False when nothing to undo."""
        processor = AudioProcessor(sample_audio_data)
        result = processor.undo()
        assert result is False

    def test_multiple_undo(self, sample_audio_data):
        """Test multiple undo operations."""
        processor = AudioProcessor(sample_audio_data)

        processor.select_all()

        # Apply two effects
        processor.apply_effect(ReverseEffect())
        after_first = processor.samples.copy()

        processor.apply_effect(NormalizeEffect())

        # Undo second
        processor.undo()
        np.testing.assert_array_equal(processor.samples, after_first)

    def test_get_samples(self, sample_audio_data):
        """Test get_samples returns current samples."""
        processor = AudioProcessor(sample_audio_data)
        samples = processor.get_samples()
        np.testing.assert_array_equal(samples, processor.samples)

    def test_get_selection_samples(self, sample_audio_data):
        """Test get_selection_samples returns selected region."""
        processor = AudioProcessor(sample_audio_data)
        processor.set_selection(100, 200)
        selection = processor.get_selection_samples()
        assert len(selection) == 100
        np.testing.assert_array_equal(selection, processor.samples[100:200])
