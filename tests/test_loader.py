"""Tests for audio loader module."""

import os
import tempfile

import numpy as np
import pytest
from scipy.io import wavfile

from audio.loader import AudioData, list_audio_files, load_audio, load_wav


class TestAudioData:
    """Tests for AudioData dataclass."""

    def test_duration_calculation(self):
        """Test duration is calculated correctly."""
        samples = np.zeros(44100, dtype=np.int16)  # 1 second
        data = AudioData(
            samples=samples,
            sample_rate=44100,
            channels=1,
            filepath="test.wav",
            dtype=np.int16,
        )
        assert data.duration == 1.0

    def test_num_samples(self):
        """Test num_samples property."""
        samples = np.zeros(1000, dtype=np.int16)
        data = AudioData(
            samples=samples,
            sample_rate=44100,
            channels=1,
            filepath="test.wav",
            dtype=np.int16,
        )
        assert data.num_samples == 1000


class TestLoadWav:
    """Tests for WAV loading."""

    def test_load_mono_wav(self):
        """Test loading mono WAV file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = os.path.join(tmpdir, "test.wav")
            samples = np.random.randint(-1000, 1000, 1000, dtype=np.int16)
            wavfile.write(filepath, 44100, samples)

            data = load_wav(filepath)
            assert data.channels == 1
            assert data.sample_rate == 44100
            assert len(data.samples) == 1000

    def test_load_stereo_wav(self):
        """Test loading stereo WAV file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = os.path.join(tmpdir, "test.wav")
            samples = np.random.randint(-1000, 1000, (1000, 2), dtype=np.int16)
            wavfile.write(filepath, 44100, samples)

            data = load_wav(filepath)
            assert data.channels == 2
            assert data.sample_rate == 44100


class TestLoadAudio:
    """Tests for generic audio loading."""

    def test_load_wav_by_extension(self):
        """Test WAV is loaded based on extension."""
        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = os.path.join(tmpdir, "test.wav")
            samples = np.random.randint(-1000, 1000, 1000, dtype=np.int16)
            wavfile.write(filepath, 44100, samples)

            data = load_audio(filepath)
            assert data is not None

    def test_load_nonexistent_file(self):
        """Test loading nonexistent file raises error."""
        with pytest.raises(FileNotFoundError):
            load_audio("nonexistent.wav")

    def test_load_unsupported_format(self):
        """Test loading unsupported format raises error."""
        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = os.path.join(tmpdir, "test.xyz")
            with open(filepath, "w") as f:
                f.write("test")

            with pytest.raises(ValueError):
                load_audio(filepath)


class TestListAudioFiles:
    """Tests for listing audio files."""

    def test_list_finds_wav_files(self):
        """Test listing finds WAV files."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create test files
            wav_path = os.path.join(tmpdir, "test.wav")
            samples = np.zeros(100, dtype=np.int16)
            wavfile.write(wav_path, 44100, samples)

            txt_path = os.path.join(tmpdir, "test.txt")
            with open(txt_path, "w") as f:
                f.write("test")

            files = list_audio_files(tmpdir)
            assert len(files) == 1
            assert files[0].endswith(".wav")

    def test_list_empty_directory(self):
        """Test listing empty directory returns empty list."""
        with tempfile.TemporaryDirectory() as tmpdir:
            files = list_audio_files(tmpdir)
            assert files == []

    def test_list_returns_sorted(self):
        """Test listing returns sorted results."""
        with tempfile.TemporaryDirectory() as tmpdir:
            for name in ["c.wav", "a.wav", "b.wav"]:
                path = os.path.join(tmpdir, name)
                samples = np.zeros(100, dtype=np.int16)
                wavfile.write(path, 44100, samples)

            files = list_audio_files(tmpdir)
            basenames = [os.path.basename(f) for f in files]
            assert basenames == ["a.wav", "b.wav", "c.wav"]
