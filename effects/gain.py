"""Gain effect - adjusts volume."""

import numpy as np

from effects.base import BaseEffect


class GainEffect(BaseEffect):
    """
    Gain/Volume adjustment.

    Multiplies audio samples by a gain factor.
    """

    name = "Gain"
    description = "Adjust volume"

    def __init__(self, gain_db: float = 0.0):
        """
        Initialize gain effect.

        Args:
            gain_db: Gain in decibels (positive = louder, negative = quieter)
        """
        self.gain_db = gain_db

    def apply(self, samples: np.ndarray, sample_rate: int) -> np.ndarray:
        """
        Apply gain to audio samples.

        Args:
            samples: Input audio samples
            sample_rate: Sample rate (unused but required by interface)

        Returns:
            Gained audio samples
        """
        # Convert dB to linear
        gain_linear = 10 ** (self.gain_db / 20)

        output = samples.astype(np.float64) * gain_linear

        # Clip to prevent overflow
        if np.issubdtype(samples.dtype, np.integer):
            info = np.iinfo(samples.dtype)
            output = np.clip(output, info.min, info.max)

        return output.astype(samples.dtype)
