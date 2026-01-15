"""Tests for effects panel UI component."""

import pytest

from effects import EFFECTS_REGISTRY
from ui.effects_panel import EffectsPanel
from ui.theme import Theme


@pytest.fixture
def panel():
    """Create an effects panel for testing."""
    theme = Theme(100, 200, 100)
    return EffectsPanel(width=80, height=5, theme=theme, columns=3)


class TestEffectsPanel:
    """Tests for EffectsPanel class."""

    def test_init(self, panel):
        """Test panel initialization."""
        assert panel.width == 80
        assert panel.height == 5
        assert panel.columns == 3
        assert panel.selected_index == 0

    def test_effects_loaded(self, panel):
        """Test effects are loaded from registry."""
        assert len(panel.effects) == len(EFFECTS_REGISTRY)

    def test_set_size(self, panel):
        """Test set_size updates dimensions."""
        panel.set_size(100, 10)
        assert panel.width == 100
        assert panel.height == 10

    def test_move_up(self, panel):
        """Test move_up navigation."""
        panel.selected_index = 3  # Second row
        panel.move_up()
        assert panel.selected_index == 0

    def test_move_up_at_top(self, panel):
        """Test move_up at top row stays at top."""
        panel.selected_index = 0
        panel.move_up()
        assert panel.selected_index == 0

    def test_move_down(self, panel):
        """Test move_down navigation."""
        panel.selected_index = 0
        panel.move_down()
        assert panel.selected_index == 3

    def test_move_down_at_bottom(self, panel):
        """Test move_down at bottom row stays at bottom."""
        # Move to last row
        while panel.selected_index + panel.columns < len(panel.effects):
            panel.move_down()
        last_index = panel.selected_index
        panel.move_down()
        assert panel.selected_index == last_index

    def test_move_left(self, panel):
        """Test move_left navigation."""
        panel.selected_index = 1
        panel.move_left()
        assert panel.selected_index == 0

    def test_move_left_at_start(self, panel):
        """Test move_left at start stays at start."""
        panel.selected_index = 0
        panel.move_left()
        assert panel.selected_index == 0

    def test_move_right(self, panel):
        """Test move_right navigation."""
        panel.selected_index = 0
        panel.move_right()
        assert panel.selected_index == 1

    def test_move_right_at_end(self, panel):
        """Test move_right at end stays at end."""
        panel.selected_index = len(panel.effects) - 1
        panel.move_right()
        assert panel.selected_index == len(panel.effects) - 1

    def test_get_selected_effect(self, panel):
        """Test get_selected_effect returns correct effect."""
        panel.selected_index = 0
        effect = panel.get_selected_effect()
        assert effect == panel.effects[0]

    def test_render_returns_lines(self, panel):
        """Test render returns list of lines."""
        lines = panel.render()
        assert isinstance(lines, list)
        assert len(lines) > 0

    def test_render_line_format(self, panel):
        """Test rendered lines have correct format."""
        lines = panel.render()
        for line, has_selection in lines:
            assert isinstance(line, str)
            assert isinstance(has_selection, bool)

    def test_render_shows_selection(self, panel):
        """Test render indicates selected effect."""
        panel.selected_index = 0
        lines = panel.render()
        # First line should have selection
        _, has_selection = lines[0]
        assert has_selection is True

    def test_add_effect(self, panel):
        """Test adding a new effect."""
        from effects.normalize import NormalizeEffect

        initial_count = len(panel.effects)
        panel.add_effect(NormalizeEffect)
        assert len(panel.effects) == initial_count + 1
