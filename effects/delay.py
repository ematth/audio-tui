"""Delay/Echo effect - adds delayed copies of the signal."""

import numpy as np

from effects.base import BaseEffect


class DelayEffect(BaseEffect):
    """
    Delay/Echo effect.

    Adds a delayed copy of the signal mixed with the original.
    """

    name = "Delay"
    description = "Add echo effect"

    def __init__(self, delay_ms: int = 300, feedback: float = 0.5, mix: float = 0.5):
        """
        Initialize delay effect.

        Args:
            delay_ms: Delay time in milliseconds
            feedback: Amount of delayed signal fed back (0-1)
            mix: Wet/dry mix (0 = dry, 1 = wet)
        """
        self.delay_ms = delay_ms
        self.feedback = min(0.95, max(0.0, feedback))  # Prevent runaway
        self.mix = min(1.0, max(0.0, mix))

    def apply(self, samples: np.ndarray, sample_rate: int) -> np.ndarray:
        """
        Apply delay effect to audio samples.

        Args:
            samples: Input audio samples
            sample_rate: Sample rate in Hz

        Returns:
            Processed audio samples with delay
        """
        delay_samples = int(sample_rate * self.delay_ms / 1000)

        # Work with float for mixing
        output = samples.astype(np.float64)
        delayed = np.zeros_like(output)

        # Simple delay line
        if samples.ndim == 2:
            for ch in range(samples.shape[1]):
                delayed[delay_samples:, ch] = output[:-delay_samples, ch] * self.feedback
        else:
            delayed[delay_samples:] = output[:-delay_samples] * self.feedback

        # Mix
        output = output * (1 - self.mix) + (output + delayed) * self.mix

        # Normalize if clipping
        max_val = np.max(np.abs(output))
        if np.issubdtype(samples.dtype, np.integer):
            limit = np.iinfo(samples.dtype).max
            if max_val > limit:
                output = output * (limit / max_val)

        return output.astype(samples.dtype)
