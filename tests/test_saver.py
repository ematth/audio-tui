"""Tests for audio saver module."""

import os
import tempfile

import numpy as np
import pytest
from scipy.io import wavfile

from audio.saver import save_audio, save_wav


class TestSaveWav:
    """Tests for WAV saving."""

    def test_save_int16_wav(self):
        """Test saving int16 WAV file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = os.path.join(tmpdir, "test.wav")
            samples = np.random.randint(-1000, 1000, 1000, dtype=np.int16)
            save_wav(filepath, samples, 44100)

            # Verify file was created and is readable
            rate, loaded = wavfile.read(filepath)
            assert rate == 44100
            assert len(loaded) == 1000

    def test_save_float_wav(self):
        """Test saving float WAV file (converts to int16)."""
        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = os.path.join(tmpdir, "test.wav")
            samples = np.random.uniform(-1, 1, 1000).astype(np.float32)
            save_wav(filepath, samples, 44100)

            rate, loaded = wavfile.read(filepath)
            assert rate == 44100
            assert loaded.dtype == np.int16

    def test_save_stereo_wav(self):
        """Test saving stereo WAV file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = os.path.join(tmpdir, "test.wav")
            samples = np.random.randint(-1000, 1000, (1000, 2), dtype=np.int16)
            save_wav(filepath, samples, 44100)

            rate, loaded = wavfile.read(filepath)
            assert rate == 44100
            assert loaded.shape == (1000, 2)


class TestSaveAudio:
    """Tests for generic audio saving."""

    def test_save_wav_by_extension(self):
        """Test WAV is saved based on extension."""
        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = os.path.join(tmpdir, "test.wav")
            samples = np.random.randint(-1000, 1000, 1000, dtype=np.int16)
            save_audio(filepath, samples, 44100)

            assert os.path.exists(filepath)
            rate, _ = wavfile.read(filepath)
            assert rate == 44100

    def test_save_unsupported_format(self):
        """Test saving unsupported format raises error."""
        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = os.path.join(tmpdir, "test.xyz")
            samples = np.zeros(100, dtype=np.int16)

            with pytest.raises(ValueError):
                save_audio(filepath, samples, 44100)

    def test_save_preserves_sample_rate(self):
        """Test saving preserves sample rate."""
        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = os.path.join(tmpdir, "test.wav")
            samples = np.zeros(1000, dtype=np.int16)
            save_audio(filepath, samples, 22050)

            rate, _ = wavfile.read(filepath)
            assert rate == 22050
