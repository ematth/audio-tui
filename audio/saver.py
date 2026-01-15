"""
Audio file saving module.

Supports wav and mp3 formats.
"""

import os

import numpy as np
from scipy.io import wavfile


def save_wav(filepath: str, samples: np.ndarray, sample_rate: int) -> None:
    """
    Save audio data to WAV file.

    Args:
        filepath: Output file path
        samples: Numpy array of audio samples
        sample_rate: Sample rate in Hz
    """
    # Ensure proper dtype for wav
    if samples.dtype == np.float64 or samples.dtype == np.float32:
        # Normalize to int16 range
        max_val = np.max(np.abs(samples))
        if max_val > 0:
            samples = (samples / max_val * 32767).astype(np.int16)
        else:
            samples = samples.astype(np.int16)

    wavfile.write(filepath, sample_rate, samples)


def save_mp3(filepath: str, samples: np.ndarray, sample_rate: int, channels: int = 1) -> None:
    """
    Save audio data to MP3 file using pydub.

    Args:
        filepath: Output file path
        samples: Numpy array of audio samples
        sample_rate: Sample rate in Hz
        channels: Number of channels (1 or 2)
    """
    from pydub import AudioSegment

    # Convert to int16 if needed
    if samples.dtype != np.int16:
        max_val = np.max(np.abs(samples))
        if max_val > 0:
            samples = (samples / max_val * 32767).astype(np.int16)
        else:
            samples = samples.astype(np.int16)

    # Flatten for pydub
    if samples.ndim == 2:
        samples = samples.flatten()

    # Create AudioSegment
    audio = AudioSegment(
        samples.tobytes(),
        frame_rate=sample_rate,
        sample_width=2,  # int16 = 2 bytes
        channels=channels,
    )

    audio.export(filepath, format="mp3")


def save_audio(
    filepath: str,
    samples: np.ndarray,
    sample_rate: int,
    channels: int = 1,
) -> None:
    """
    Save audio data to file (auto-detect format from extension).

    Args:
        filepath: Output file path
        samples: Numpy array of audio samples
        sample_rate: Sample rate in Hz
        channels: Number of channels

    Raises:
        ValueError: If format not supported
    """
    ext = os.path.splitext(filepath)[1].lower()

    if ext == ".wav":
        save_wav(filepath, samples, sample_rate)
    elif ext == ".mp3":
        save_mp3(filepath, samples, sample_rate, channels)
    else:
        raise ValueError(f"Unsupported audio format: {ext}")
