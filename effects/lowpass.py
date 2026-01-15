"""Lowpass filter effect - removes high frequencies."""

import numpy as np
from scipy import signal

from effects.base import BaseEffect


class LowpassEffect(BaseEffect):
    """
    Lowpass filter.

    Removes frequencies above the cutoff frequency.
    """

    name = "Lowpass"
    description = "Remove high frequencies"

    def __init__(self, cutoff_hz: int = 2000, order: int = 5):
        """
        Initialize lowpass filter.

        Args:
            cutoff_hz: Cutoff frequency in Hz
            order: Filter order (higher = sharper cutoff)
        """
        self.cutoff_hz = cutoff_hz
        self.order = order

    def apply(self, samples: np.ndarray, sample_rate: int) -> np.ndarray:
        """
        Apply lowpass filter to audio samples.

        Args:
            samples: Input audio samples
            sample_rate: Sample rate in Hz

        Returns:
            Filtered audio samples
        """
        nyquist = sample_rate / 2
        normalized_cutoff = self.cutoff_hz / nyquist

        # Clamp to valid range
        normalized_cutoff = min(0.99, max(0.01, normalized_cutoff))

        b, a = signal.butter(self.order, normalized_cutoff, btype="low")

        # Handle stereo
        if samples.ndim == 2:
            filtered = np.zeros_like(samples, dtype=np.float64)
            for ch in range(samples.shape[1]):
                filtered[:, ch] = signal.filtfilt(b, a, samples[:, ch])
        else:
            filtered = signal.filtfilt(b, a, samples)

        return filtered.astype(samples.dtype)
