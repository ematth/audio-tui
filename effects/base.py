"""
Base class for audio effects.

All effects inherit from BaseEffect for modularity.
"""

from abc import ABC, abstractmethod

import numpy as np


class BaseEffect(ABC):
    """
    Abstract base class for audio effects.

    Subclasses must implement:
        - name: Display name for the effect
        - apply(): Process audio samples
    """

    name: str = "Base Effect"
    description: str = "Base effect class"

    @abstractmethod
    def apply(self, samples: np.ndarray, sample_rate: int) -> np.ndarray:
        """
        Apply the effect to audio samples.

        Args:
            samples: Input audio samples (numpy array)
            sample_rate: Sample rate in Hz

        Returns:
            Processed audio samples
        """
        pass

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__}: {self.name}>"
