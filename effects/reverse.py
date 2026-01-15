"""Reverse effect - plays audio backwards."""

import numpy as np

from effects.base import BaseEffect


class ReverseEffect(BaseEffect):
    """
    Reverse audio playback.

    Flips the audio samples so it plays backwards.
    """

    name = "Reverse"
    description = "Play backwards"

    def apply(self, samples: np.ndarray, sample_rate: int) -> np.ndarray:
        """
        Reverse audio samples.

        Args:
            samples: Input audio samples
            sample_rate: Sample rate (unused but required by interface)

        Returns:
            Reversed audio samples
        """
        return np.flip(samples, axis=0)
