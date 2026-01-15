"""Normalize effect - scales audio to maximum amplitude."""

import numpy as np

from effects.base import BaseEffect


class NormalizeEffect(BaseEffect):
    """
    Normalize audio to peak amplitude.

    Scales the audio so the loudest sample reaches maximum level.
    """

    name = "Normalize"
    description = "Scale to max amplitude"

    def apply(self, samples: np.ndarray, sample_rate: int) -> np.ndarray:
        """
        Normalize audio samples to peak amplitude.

        Args:
            samples: Input audio samples
            sample_rate: Sample rate (unused but required by interface)

        Returns:
            Normalized audio samples
        """
        max_val = np.max(np.abs(samples))
        if max_val == 0:
            return samples

        # Determine target max based on dtype
        if np.issubdtype(samples.dtype, np.integer):
            info = np.iinfo(samples.dtype)
            target = info.max
        else:
            target = 1.0

        scale = target / max_val
        return (samples * scale).astype(samples.dtype)
