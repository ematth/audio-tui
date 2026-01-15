"""
Effects panel UI component.

Displays a grid of selectable audio effects.
"""

from effects import EFFECTS_REGISTRY
from effects.base import BaseEffect
from ui.theme import Theme


class EffectsPanel:
    """
    Grid panel for selecting audio effects.

    Displays effects in a multi-column layout.
    """

    def __init__(self, width: int, height: int, theme: Theme, columns: int = 3):
        """
        Initialize effects panel.

        Args:
            width: Panel width in characters
            height: Panel height in characters
            theme: Color theme
            columns: Number of columns in grid
        """
        self.width = width
        self.height = height
        self.theme = theme
        self.columns = columns
        self.selected_index = 0
        self.effects: list[BaseEffect] = [effect() for effect in EFFECTS_REGISTRY]

    def set_size(self, width: int, height: int) -> None:
        """
        Update panel dimensions.

        Args:
            width: New width
            height: New height
        """
        self.width = width
        self.height = height

    def move_up(self) -> None:
        """Move selection up."""
        if self.selected_index >= self.columns:
            self.selected_index -= self.columns

    def move_down(self) -> None:
        """Move selection down."""
        if self.selected_index + self.columns < len(self.effects):
            self.selected_index += self.columns

    def move_left(self) -> None:
        """Move selection left."""
        if self.selected_index > 0:
            self.selected_index -= 1

    def move_right(self) -> None:
        """Move selection right."""
        if self.selected_index < len(self.effects) - 1:
            self.selected_index += 1

    def get_selected_effect(self) -> BaseEffect:
        """
        Get the currently selected effect.

        Returns:
            Selected effect instance
        """
        return self.effects[self.selected_index]

    def render(self) -> list[tuple[str, bool]]:
        """
        Render the effects panel.

        Returns:
            List of (line_string, contains_selection) tuples
        """
        lines = []
        col_width = self.width // self.columns

        # Calculate rows needed
        num_effects = len(self.effects)
        rows = (num_effects + self.columns - 1) // self.columns

        for row in range(min(rows, self.height)):
            line_parts = []
            has_selection = False

            for col in range(self.columns):
                idx = row * self.columns + col

                if idx < num_effects:
                    effect = self.effects[idx]
                    name = effect.name[:col_width - 4]  # Leave room for brackets

                    if idx == self.selected_index:
                        # Selected effect
                        cell = f"[{name}]".center(col_width)
                        has_selection = True
                    else:
                        cell = f" {name} ".center(col_width)
                else:
                    cell = " " * col_width

                line_parts.append(cell)

            lines.append(("".join(line_parts), has_selection))

        return lines

    def add_effect(self, effect_class: type) -> None:
        """
        Add a new effect to the panel.

        Args:
            effect_class: Effect class to instantiate and add
        """
        self.effects.append(effect_class())
