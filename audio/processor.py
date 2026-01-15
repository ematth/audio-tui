"""
Audio processor module.

Applies effects to selected regions of audio.
"""

import numpy as np

from audio.loader import AudioData
from effects.base import BaseEffect


class AudioProcessor:
    """
    Processes audio by applying effects to selections.

    Maintains the audio state and selection.
    """

    def __init__(self, audio_data: AudioData):
        """
        Initialize processor with audio data.

        Args:
            audio_data: Loaded audio data
        """
        self.audio_data = audio_data
        self.samples = audio_data.samples.copy()
        self.selection_start: int = 0
        self.selection_end: int = len(self.samples)
        self._undo_stack: list[np.ndarray] = []
        self._max_undo = 10

    @property
    def sample_rate(self) -> int:
        """Sample rate in Hz."""
        return self.audio_data.sample_rate

    @property
    def channels(self) -> int:
        """Number of audio channels."""
        return self.audio_data.channels

    @property
    def num_samples(self) -> int:
        """Total number of samples."""
        return len(self.samples)

    @property
    def duration(self) -> float:
        """Duration in seconds."""
        return self.num_samples / self.sample_rate

    def set_selection(self, start: int, end: int) -> None:
        """
        Set the selection range.

        Args:
            start: Start sample index
            end: End sample index
        """
        self.selection_start = max(0, min(start, self.num_samples))
        self.selection_end = max(0, min(end, self.num_samples))

        # Ensure start < end
        if self.selection_start > self.selection_end:
            self.selection_start, self.selection_end = self.selection_end, self.selection_start

    def select_all(self) -> None:
        """Select the entire audio."""
        self.selection_start = 0
        self.selection_end = self.num_samples

    def get_selection(self) -> tuple[int, int]:
        """
        Get current selection range.

        Returns:
            Tuple of (start, end) sample indices
        """
        return (self.selection_start, self.selection_end)

    def apply_effect(self, effect: BaseEffect) -> None:
        """
        Apply an effect to the current selection.

        Args:
            effect: Effect instance to apply
        """
        # Save state for undo
        self._push_undo()

        # Extract selection
        selection = self.samples[self.selection_start : self.selection_end]

        # Apply effect
        processed = effect.apply(selection, self.sample_rate)

        # Replace selection with processed audio
        self.samples[self.selection_start : self.selection_end] = processed

    def _push_undo(self) -> None:
        """Save current state to undo stack."""
        self._undo_stack.append(self.samples.copy())
        if len(self._undo_stack) > self._max_undo:
            self._undo_stack.pop(0)

    def undo(self) -> bool:
        """
        Undo the last effect application.

        Returns:
            True if undo was successful, False if nothing to undo
        """
        if not self._undo_stack:
            return False

        self.samples = self._undo_stack.pop()
        return True

    def get_samples(self) -> np.ndarray:
        """
        Get the current audio samples.

        Returns:
            Numpy array of audio samples
        """
        return self.samples

    def get_selection_samples(self) -> np.ndarray:
        """
        Get samples in the current selection.

        Returns:
            Numpy array of selected samples
        """
        return self.samples[self.selection_start : self.selection_end]
