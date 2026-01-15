"""Tests for audio effects."""

import numpy as np
import pytest

from effects.base import BaseEffect
from effects.delay import DelayEffect
from effects.gain import GainEffect
from effects.highpass import HighpassEffect
from effects.lowpass import LowpassEffect
from effects.normalize import NormalizeEffect
from effects.reverse import ReverseEffect


class TestBaseEffect:
    """Tests for BaseEffect abstract class."""

    def test_cannot_instantiate_base(self):
        """Test BaseEffect cannot be instantiated directly."""
        with pytest.raises(TypeError):
            BaseEffect()

    def test_subclass_must_implement_apply(self):
        """Test subclass must implement apply method."""

        class IncompleteEffect(BaseEffect):
            name = "Incomplete"

        with pytest.raises(TypeError):
            IncompleteEffect()


class TestNormalizeEffect:
    """Tests for NormalizeEffect."""

    def test_normalize_scales_to_max(self):
        """Test normalization scales to maximum amplitude."""
        effect = NormalizeEffect()
        samples = np.array([100, -50, 25], dtype=np.int16)
        result = effect.apply(samples, 44100)

        # Should scale so max is near int16 max
        assert np.max(np.abs(result)) == 32767

    def test_normalize_preserves_dtype(self):
        """Test normalization preserves data type."""
        effect = NormalizeEffect()
        samples = np.array([100, -50], dtype=np.int16)
        result = effect.apply(samples, 44100)
        assert result.dtype == np.int16

    def test_normalize_silent_audio(self):
        """Test normalization of silent audio."""
        effect = NormalizeEffect()
        samples = np.zeros(100, dtype=np.int16)
        result = effect.apply(samples, 44100)
        assert np.all(result == 0)

    def test_normalize_float_audio(self):
        """Test normalization of float audio."""
        effect = NormalizeEffect()
        samples = np.array([0.5, -0.25, 0.1], dtype=np.float32)
        result = effect.apply(samples, 44100)
        assert np.isclose(np.max(np.abs(result)), 1.0)


class TestReverseEffect:
    """Tests for ReverseEffect."""

    def test_reverse_flips_samples(self):
        """Test reverse flips sample order."""
        effect = ReverseEffect()
        samples = np.array([1, 2, 3, 4, 5], dtype=np.int16)
        result = effect.apply(samples, 44100)
        expected = np.array([5, 4, 3, 2, 1], dtype=np.int16)
        np.testing.assert_array_equal(result, expected)

    def test_reverse_stereo(self):
        """Test reverse works with stereo audio."""
        effect = ReverseEffect()
        samples = np.array([[1, 10], [2, 20], [3, 30]], dtype=np.int16)
        result = effect.apply(samples, 44100)
        expected = np.array([[3, 30], [2, 20], [1, 10]], dtype=np.int16)
        np.testing.assert_array_equal(result, expected)

    def test_reverse_twice_restores_original(self):
        """Test reversing twice restores original."""
        effect = ReverseEffect()
        samples = np.array([1, 2, 3, 4, 5], dtype=np.int16)
        result = effect.apply(effect.apply(samples, 44100), 44100)
        np.testing.assert_array_equal(result, samples)


class TestLowpassEffect:
    """Tests for LowpassEffect."""

    def test_lowpass_reduces_high_frequencies(self):
        """Test lowpass filter reduces high frequency content."""
        effect = LowpassEffect(cutoff_hz=1000)
        sample_rate = 44100

        # Create signal with low and high frequency components
        t = np.linspace(0, 1, sample_rate, dtype=np.float32)
        low_freq = np.sin(2 * np.pi * 100 * t)  # 100 Hz
        high_freq = np.sin(2 * np.pi * 5000 * t)  # 5000 Hz
        samples = (low_freq + high_freq).astype(np.float32)

        result = effect.apply(samples, sample_rate)

        # High frequency should be attenuated
        # Compare energy in high frequency band before/after
        assert np.std(result) < np.std(samples)

    def test_lowpass_preserves_dtype(self):
        """Test lowpass preserves data type."""
        effect = LowpassEffect()
        samples = np.random.randint(-1000, 1000, 1000, dtype=np.int16)
        result = effect.apply(samples, 44100)
        assert result.dtype == np.int16


class TestHighpassEffect:
    """Tests for HighpassEffect."""

    def test_highpass_reduces_low_frequencies(self):
        """Test highpass filter reduces low frequency content."""
        effect = HighpassEffect(cutoff_hz=2000)
        sample_rate = 44100

        # Create low frequency signal
        t = np.linspace(0, 1, sample_rate, dtype=np.float32)
        low_freq = np.sin(2 * np.pi * 100 * t)  # 100 Hz

        result = effect.apply(low_freq, sample_rate)

        # Low frequency should be attenuated
        assert np.std(result) < np.std(low_freq) * 0.5

    def test_highpass_preserves_dtype(self):
        """Test highpass preserves data type."""
        effect = HighpassEffect()
        samples = np.random.randint(-1000, 1000, 1000, dtype=np.int16)
        result = effect.apply(samples, 44100)
        assert result.dtype == np.int16


class TestDelayEffect:
    """Tests for DelayEffect."""

    def test_delay_adds_echo(self):
        """Test delay adds delayed copy of signal."""
        effect = DelayEffect(delay_ms=100, feedback=0.5, mix=0.5)
        sample_rate = 44100

        # Create impulse
        samples = np.zeros(sample_rate, dtype=np.float32)
        samples[0] = 1.0

        result = effect.apply(samples, sample_rate)

        # Should have echo at delay position
        delay_samples = int(sample_rate * 0.1)  # 100ms
        assert result[delay_samples] > 0

    def test_delay_preserves_dtype(self):
        """Test delay preserves data type."""
        effect = DelayEffect()
        samples = np.random.randint(-1000, 1000, 1000, dtype=np.int16)
        result = effect.apply(samples, 44100)
        assert result.dtype == np.int16

    def test_delay_feedback_clamped(self):
        """Test feedback is clamped to prevent runaway."""
        effect = DelayEffect(feedback=1.5)  # Too high
        assert effect.feedback <= 0.95


class TestGainEffect:
    """Tests for GainEffect."""

    def test_gain_positive_increases_volume(self):
        """Test positive gain increases volume."""
        effect = GainEffect(gain_db=6.0)
        samples = np.array([1000, -1000], dtype=np.int16)
        result = effect.apply(samples, 44100)

        # 6dB is roughly 2x
        assert np.abs(result[0]) > np.abs(samples[0])

    def test_gain_negative_decreases_volume(self):
        """Test negative gain decreases volume."""
        effect = GainEffect(gain_db=-6.0)
        samples = np.array([1000, -1000], dtype=np.int16)
        result = effect.apply(samples, 44100)

        # -6dB is roughly 0.5x
        assert np.abs(result[0]) < np.abs(samples[0])

    def test_gain_zero_preserves_signal(self):
        """Test zero gain preserves signal."""
        effect = GainEffect(gain_db=0.0)
        samples = np.array([1000, -1000], dtype=np.int16)
        result = effect.apply(samples, 44100)
        np.testing.assert_array_equal(result, samples)

    def test_gain_clips_overflow(self):
        """Test gain clips to prevent overflow."""
        effect = GainEffect(gain_db=20.0)
        samples = np.array([10000, -10000], dtype=np.int16)
        result = effect.apply(samples, 44100)

        # Should be clipped to int16 max
        assert np.max(result) <= 32767
        assert np.min(result) >= -32768
