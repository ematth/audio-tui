"""
Audio file loading module.

Supports wav and mp3 formats using scipy and pydub.
"""

import os
from dataclasses import dataclass

import numpy as np
from scipy.io import wavfile


@dataclass
class AudioData:
    """
    Container for loaded audio data.

    Args:
        samples: Numpy array of audio samples (mono or stereo)
        sample_rate: Sample rate in Hz
        channels: Number of channels (1=mono, 2=stereo)
        filepath: Original file path
        dtype: Original data type
    """

    samples: np.ndarray
    sample_rate: int
    channels: int
    filepath: str
    dtype: np.dtype

    @property
    def duration(self) -> float:
        """Duration in seconds."""
        return len(self.samples) / self.sample_rate

    @property
    def num_samples(self) -> int:
        """Total number of samples."""
        return len(self.samples)


def load_wav(filepath: str) -> AudioData:
    """
    Load a WAV file.

    Args:
        filepath: Path to WAV file

    Returns:
        AudioData object with samples and metadata
    """
    sample_rate, samples = wavfile.read(filepath)

    # Determine channels
    if samples.ndim == 1:
        channels = 1
    else:
        channels = samples.shape[1]

    return AudioData(
        samples=samples,
        sample_rate=sample_rate,
        channels=channels,
        filepath=filepath,
        dtype=samples.dtype,
    )


def load_mp3(filepath: str) -> AudioData:
    """
    Load an MP3 file using pydub.

    Args:
        filepath: Path to MP3 file

    Returns:
        AudioData object with samples and metadata
    """
    from pydub import AudioSegment

    audio = AudioSegment.from_mp3(filepath)

    # Convert to numpy array
    samples = np.array(audio.get_array_of_samples())

    # Handle stereo
    if audio.channels == 2:
        samples = samples.reshape((-1, 2))

    return AudioData(
        samples=samples,
        sample_rate=audio.frame_rate,
        channels=audio.channels,
        filepath=filepath,
        dtype=samples.dtype,
    )


def load_audio(filepath: str) -> AudioData:
    """
    Load an audio file (auto-detect format).

    Args:
        filepath: Path to audio file

    Returns:
        AudioData object

    Raises:
        ValueError: If format not supported
        FileNotFoundError: If file doesn't exist
    """
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Audio file not found: {filepath}")

    ext = os.path.splitext(filepath)[1].lower()

    if ext == ".wav":
        return load_wav(filepath)
    elif ext == ".mp3":
        return load_mp3(filepath)
    else:
        raise ValueError(f"Unsupported audio format: {ext}")


def list_audio_files(directory: str = ".") -> list[str]:
    """
    List all supported audio files in a directory.

    Args:
        directory: Directory to scan (default: current)

    Returns:
        List of audio file paths
    """
    supported = {".wav", ".mp3"}
    files = []

    for f in os.listdir(directory):
        ext = os.path.splitext(f)[1].lower()
        if ext in supported:
            files.append(os.path.join(directory, f))

    return sorted(files)
