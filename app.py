"""
Main application class for Audio TUI.

Handles the event loop, rendering, and user input.
"""

import os
import sys
import threading
import time

from blessed import Terminal

from audio.loader import AudioData, list_audio_files, load_audio
from audio.processor import AudioProcessor
from audio.saver import save_audio
from ui.effects_panel import EffectsPanel
from ui.status_bar import StatusBar
from ui.theme import DEFAULT_THEME, Theme
from ui.waveform import WaveformRenderer

# Try to import simpleaudio for playback
try:
    import simpleaudio as sa
    import numpy as np
    HAS_AUDIO_PLAYBACK = True
except ImportError:
    HAS_AUDIO_PLAYBACK = False


class AudioApp:
    """
    Main Audio TUI application.

    Manages the UI, audio processing, and user interaction.
    """

    def __init__(self, filepath: str | None = None, theme: Theme | None = None):
        """
        Initialize the application.

        Args:
            filepath: Path to audio file to load (optional)
            theme: Color theme (optional, uses default green)
        """
        self.term = Terminal()
        self.theme = theme or DEFAULT_THEME
        self.running = False
        self.mode = "normal"  # normal, file_select, color_input, save_as

        # Audio state
        self.audio_data: AudioData | None = None
        self.processor: AudioProcessor | None = None
        self.filepath = filepath

        # UI components (initialized in setup)
        self.waveform: WaveformRenderer | None = None
        self.effects_panel: EffectsPanel | None = None
        self.status_bar: StatusBar | None = None

        # File selection state
        self.audio_files: list[str] = []
        self.file_select_index = 0

        # Input buffer for text input modes
        self.input_buffer = ""

        # Track if we need full redraw
        self._needs_clear = True

        # Playback state
        self._play_obj = None
        self._playback_thread: threading.Thread | None = None
        self._playback_start_time: float = 0
        self._playback_duration: float = 0
        self._is_playing = False

    def setup(self) -> None:
        """Initialize UI components based on terminal size."""
        # Calculate layout - ensure odd waveform height
        waveform_height = max(7, self.term.height - 10)
        if waveform_height % 2 == 0:
            waveform_height -= 1
        effects_height = max(3, self.term.height - waveform_height - 3)

        self.waveform = WaveformRenderer(
            width=self.term.width,
            height=waveform_height,
            theme=self.theme,
        )

        self.effects_panel = EffectsPanel(
            width=self.term.width,
            height=effects_height,
            theme=self.theme,
        )

        self.status_bar = StatusBar(
            width=self.term.width,
            theme=self.theme,
        )

    def load_file(self, filepath: str) -> bool:
        """
        Load an audio file.

        Args:
            filepath: Path to audio file

        Returns:
            True if successful, False otherwise
        """
        try:
            self.audio_data = load_audio(filepath)
            self.processor = AudioProcessor(self.audio_data)
            self.filepath = filepath
            self.processor.select_all()
            self._needs_clear = True
            return True
        except Exception as e:
            if self.status_bar:
                self.status_bar.set_message(f"Error: {e}")
            return False

    def _start_playback(self) -> None:
        """Start audio playback."""
        if not HAS_AUDIO_PLAYBACK or not self.processor:
            if self.status_bar:
                self.status_bar.set_message("Playback not available")
            return

        # Stop any existing playback
        self._stop_playback()

        try:
            samples = self.processor.samples
            sample_rate = self.processor.sample_rate

            # Convert to int16 if needed
            if samples.dtype != np.int16:
                max_val = np.max(np.abs(samples))
                if max_val > 0:
                    samples = (samples / max_val * 32767).astype(np.int16)
                else:
                    samples = samples.astype(np.int16)

            # Handle mono/stereo
            if samples.ndim == 1:
                num_channels = 1
            else:
                num_channels = samples.shape[1]

            self._play_obj = sa.play_buffer(
                samples.tobytes(),
                num_channels=num_channels,
                bytes_per_sample=2,
                sample_rate=sample_rate,
            )

            self._playback_start_time = time.time()
            self._playback_duration = self.processor.duration
            self._is_playing = True

            if self.status_bar:
                self.status_bar.set_message("Playing...")

        except Exception as e:
            if self.status_bar:
                self.status_bar.set_message(f"Playback error: {e}")

    def _stop_playback(self) -> None:
        """Stop audio playback."""
        if self._play_obj:
            self._play_obj.stop()
            self._play_obj = None
        self._is_playing = False
        if self.waveform:
            self.waveform.set_playback_position(None)

    def _update_playback_position(self) -> None:
        """Update the playback position indicator."""
        if not self._is_playing or not self.waveform:
            return

        elapsed = time.time() - self._playback_start_time
        if elapsed >= self._playback_duration:
            self._stop_playback()
            if self.status_bar:
                self.status_bar.set_message("Playback finished")
            return

        # Update position as fraction
        position = elapsed / self._playback_duration
        self.waveform.set_playback_position(position)

    def render(self) -> None:
        """Render the entire UI."""
        # Update playback position
        self._update_playback_position()

        if self.mode == "file_select":
            self._render_file_select()
        elif self.mode == "color_input":
            self._render_color_input()
        elif self.mode == "save_as":
            self._render_save_as()
        else:
            self._render_main()

    def _render_main(self) -> None:
        """Render the main audio editing view."""
        # Only clear on first render or mode change
        if self._needs_clear:
            print(self.term.home + self.term.clear, end="")
            self._needs_clear = False

        # Get theme colors
        r, g, b = self.theme.base
        dark_r, dark_g, dark_b = self.theme.darker
        bg_r, bg_g, bg_b = self.theme.bg
        light_r, light_g, light_b = self.theme.light

        row = 0

        # Waveform section
        if self.processor and self.waveform:
            sel_start, sel_end = self.processor.get_selection()
            waveform_lines = self.waveform.render(
                self.processor.samples,
                sel_start,
                sel_end,
                self.processor.num_samples,
            )

            for line_data in waveform_lines:
                col_chars, sel_start_col, sel_end_col, marker_start, marker_end, guide_start, guide_end = line_data

                # Build the line with proper coloring
                line = ""
                for col, char in enumerate(col_chars):
                    # Check if this is a marker column
                    is_start_marker = marker_start is not None and col == marker_start
                    is_end_marker = marker_end is not None and col == marker_end
                    is_start_guide = col == guide_start
                    is_end_guide = col == guide_end

                    if char == "|":
                        # Playback indicator - bright/light color
                        line += self.term.color_rgb(light_r, light_g, light_b) + char
                    elif is_start_marker or is_end_marker:
                        # Selection markers - show as bright vertical line
                        if char == " " or char == "-":
                            line += self.term.color_rgb(light_r, light_g, light_b) + "|"
                        else:
                            line += self.term.color_rgb(light_r, light_g, light_b) + char
                    elif is_start_guide or is_end_guide:
                        # Placement guides - show where [ and ] will place markers
                        if char == " " or char == "-":
                            line += self.term.color_rgb(dark_r, dark_g, dark_b) + ":"
                        else:
                            line += self.term.color_rgb(r, g, b) + char
                    elif 0 <= sel_start_col <= col < sel_end_col:
                        line += self.term.color_rgb(r, g, b) + char
                    else:
                        line += self.term.color_rgb(dark_r, dark_g, dark_b) + char

                # Pad to full width to overwrite old content
                line += self.term.normal
                padding = self.term.width - len(col_chars)
                if padding > 0:
                    line += " " * padding

                print(self.term.move_xy(0, row) + line, end="")
                row += 1
        else:
            # No audio loaded - single centered message
            waveform_height = self.waveform.height if self.waveform else 11
            middle_row = waveform_height // 2
            for i in range(waveform_height):
                if i == middle_row:
                    msg = "No audio loaded. Press 'o' to open file.".center(self.term.width)
                    print(
                        self.term.move_xy(0, row)
                        + self.term.color_rgb(dark_r, dark_g, dark_b)
                        + msg
                        + self.term.normal,
                        end="",
                    )
                else:
                    print(self.term.move_xy(0, row) + " " * self.term.width, end="")
                row += 1

        # Separator
        sep_r, sep_g, sep_b = self.theme.dark
        sep_line = self.term.color_rgb(sep_r, sep_g, sep_b) + "-" * self.term.width + self.term.normal
        print(self.term.move_xy(0, row) + sep_line, end="")
        row += 1

        # Effects panel
        if self.effects_panel:
            for line, has_selection in self.effects_panel.render():
                # Ensure line fills width
                padded_line = line.ljust(self.term.width)
                if has_selection:
                    styled = self.term.color_rgb(r, g, b) + self.term.bold + padded_line + self.term.normal
                else:
                    styled = self.term.color_rgb(dark_r, dark_g, dark_b) + padded_line + self.term.normal
                print(self.term.move_xy(0, row) + styled, end="")
                row += 1

        # Status bar
        if self.status_bar:
            self.status_bar.tick()

            if self.processor:
                status = self.status_bar.render(
                    zoom_level=self.waveform.zoom_level if self.waveform else 1.0,
                    selection_start=self.processor.selection_start,
                    selection_end=self.processor.selection_end,
                    total_samples=self.processor.num_samples,
                    sample_rate=self.processor.sample_rate,
                    filename=os.path.basename(self.filepath) if self.filepath else "",
                )
            else:
                status = " " * self.term.width

            status_styled = (
                self.term.color_rgb(r, g, b)
                + self.term.on_color_rgb(bg_r, bg_g, bg_b)
                + status.ljust(self.term.width)
                + self.term.normal
            )
            print(self.term.move_xy(0, row) + status_styled, end="")
            row += 1

            help_line = self.status_bar.render_help().ljust(self.term.width)
            print(
                self.term.move_xy(0, row)
                + self.term.color_rgb(dark_r, dark_g, dark_b)
                + help_line
                + self.term.normal,
                end="",
            )
            row += 1

        sys.stdout.flush()

    def _render_file_select(self) -> None:
        """Render file selection dialog."""
        if self._needs_clear:
            print(self.term.home + self.term.clear, end="")
            self._needs_clear = False

        r, g, b = self.theme.base
        dark_r, dark_g, dark_b = self.theme.darker

        title = " Select Audio File "
        print(
            self.term.move_xy(0, 0)
            + self.term.color_rgb(r, g, b)
            + title.center(self.term.width, "-")
            + self.term.normal,
            end="",
        )

        if not self.audio_files:
            msg = "No audio files found in current directory.".center(self.term.width)
            print(
                self.term.move_xy(0, 2)
                + self.term.color_rgb(dark_r, dark_g, dark_b)
                + msg
                + self.term.normal,
                end="",
            )
        else:
            for i, filepath in enumerate(self.audio_files[: self.term.height - 4]):
                filename = os.path.basename(filepath)
                if i == self.file_select_index:
                    line = f"  > {filename}".ljust(self.term.width)
                    print(
                        self.term.move_xy(0, i + 2)
                        + self.term.color_rgb(r, g, b)
                        + self.term.bold
                        + line
                        + self.term.normal,
                        end="",
                    )
                else:
                    line = f"    {filename}".ljust(self.term.width)
                    print(
                        self.term.move_xy(0, i + 2)
                        + self.term.color_rgb(dark_r, dark_g, dark_b)
                        + line
                        + self.term.normal,
                        end="",
                    )

        help_text = "Up/Down: select  Enter: open  Esc: cancel".center(self.term.width)
        print(
            self.term.move_xy(0, self.term.height - 1)
            + self.term.color_rgb(dark_r, dark_g, dark_b)
            + help_text
            + self.term.normal,
            end="",
        )

        sys.stdout.flush()

    def _render_color_input(self) -> None:
        """Render color input dialog."""
        if self._needs_clear:
            print(self.term.home + self.term.clear, end="")
            self._needs_clear = False

        r, g, b = self.theme.base
        dark_r, dark_g, dark_b = self.theme.darker

        title = " Enter RGB Color (e.g., 255,100,50) "
        print(
            self.term.move_xy(0, self.term.height // 2 - 2)
            + self.term.color_rgb(r, g, b)
            + title.center(self.term.width)
            + self.term.normal,
            end="",
        )

        input_line = f"> {self.input_buffer}_"
        print(
            self.term.move_xy(0, self.term.height // 2)
            + self.term.color_rgb(r, g, b)
            + input_line.center(self.term.width)
            + self.term.normal,
            end="",
        )

        help_text = "Enter: confirm  Esc: cancel".center(self.term.width)
        print(
            self.term.move_xy(0, self.term.height - 1)
            + self.term.color_rgb(dark_r, dark_g, dark_b)
            + help_text
            + self.term.normal,
            end="",
        )

        sys.stdout.flush()

    def _render_save_as(self) -> None:
        """Render save-as dialog."""
        if self._needs_clear:
            print(self.term.home + self.term.clear, end="")
            self._needs_clear = False

        r, g, b = self.theme.base
        dark_r, dark_g, dark_b = self.theme.darker

        title = " Save As (enter filename) "
        print(
            self.term.move_xy(0, self.term.height // 2 - 2)
            + self.term.color_rgb(r, g, b)
            + title.center(self.term.width)
            + self.term.normal,
            end="",
        )

        input_line = f"> {self.input_buffer}_"
        print(
            self.term.move_xy(0, self.term.height // 2)
            + self.term.color_rgb(r, g, b)
            + input_line.center(self.term.width)
            + self.term.normal,
            end="",
        )

        help_text = "Enter: save  Esc: cancel".center(self.term.width)
        print(
            self.term.move_xy(0, self.term.height - 1)
            + self.term.color_rgb(dark_r, dark_g, dark_b)
            + help_text
            + self.term.normal,
            end="",
        )

        sys.stdout.flush()

    def handle_input(self, key) -> None:
        """
        Handle keyboard input.

        Args:
            key: Key press from blessed
        """
        if self.mode == "file_select":
            self._handle_file_select_input(key)
        elif self.mode == "color_input":
            self._handle_color_input(key)
        elif self.mode == "save_as":
            self._handle_save_as_input(key)
        else:
            self._handle_main_input(key)

    def _handle_main_input(self, key) -> None:
        """Handle input in main editing mode."""
        # Quit
        if key.lower() == "q":
            self._stop_playback()
            self.running = False
            return

        # Open file
        if key.lower() == "o":
            self._stop_playback()
            self.audio_files = list_audio_files()
            self.file_select_index = 0
            self.mode = "file_select"
            self._needs_clear = True
            return

        # Playback
        if key.lower() == "p":
            if self._is_playing:
                self._stop_playback()
                if self.status_bar:
                    self.status_bar.set_message("Playback stopped")
            else:
                self._start_playback()
            return

        # Zoom
        if key == "+" or key == "=":
            if self.waveform:
                self.waveform.zoom_in()
        elif key == "-":
            if self.waveform:
                self.waveform.zoom_out()

        # Scroll waveform with V and N
        if key.lower() == "v":
            if self.waveform:
                self.waveform.scroll_left()
        elif key.lower() == "n":
            if self.waveform:
                self.waveform.scroll_right()

        # Navigate effects with arrow keys
        if key.name == "KEY_LEFT":
            if self.effects_panel:
                self.effects_panel.move_left()
        elif key.name == "KEY_RIGHT":
            if self.effects_panel:
                self.effects_panel.move_right()
        elif key.name == "KEY_UP":
            if self.effects_panel:
                self.effects_panel.move_up()
        elif key.name == "KEY_DOWN":
            if self.effects_panel:
                self.effects_panel.move_down()

        # Apply effect
        if key.name == "KEY_ENTER":
            if self.processor and self.effects_panel:
                effect = self.effects_panel.get_selected_effect()
                self.processor.apply_effect(effect)
                if self.status_bar:
                    self.status_bar.set_message(f"Applied: {effect.name}")

        # Selection
        if key == "[":
            if self.processor and self.waveform:
                col = self.term.width // 4
                sample = self.waveform.get_sample_at_column(col, self.processor.num_samples)
                _, end = self.processor.get_selection()
                self.processor.set_selection(sample, end)
                if self.status_bar:
                    self.status_bar.set_message("Selection start set")

        if key == "]":
            if self.processor and self.waveform:
                col = 3 * self.term.width // 4
                sample = self.waveform.get_sample_at_column(col, self.processor.num_samples)
                start, _ = self.processor.get_selection()
                self.processor.set_selection(start, sample)
                if self.status_bar:
                    self.status_bar.set_message("Selection end set")

        # Cancel/clear selection (Escape)
        if key.name == "KEY_ESCAPE":
            if self.processor:
                self.processor.select_all()
                if self.status_bar:
                    self.status_bar.set_message("Selection cleared")

        # Select all (Ctrl+A)
        if key == "\x01":
            if self.processor:
                self.processor.select_all()
                if self.status_bar:
                    self.status_bar.set_message("Selected all")

        # Undo
        if key.lower() == "u":
            if self.processor:
                if self.processor.undo():
                    if self.status_bar:
                        self.status_bar.set_message("Undo successful")
                else:
                    if self.status_bar:
                        self.status_bar.set_message("Nothing to undo")

        # Save
        if key == "s":
            if self.processor and self.filepath:
                try:
                    save_audio(
                        self.filepath,
                        self.processor.samples,
                        self.processor.sample_rate,
                        self.processor.channels,
                    )
                    if self.status_bar:
                        self.status_bar.set_message(f"Saved: {os.path.basename(self.filepath)}")
                except Exception as e:
                    if self.status_bar:
                        self.status_bar.set_message(f"Save error: {e}")

        # Save as
        if key == "S":
            self.input_buffer = ""
            self.mode = "save_as"
            self._needs_clear = True

        # Change color
        if key.lower() == "c":
            self.input_buffer = ""
            self.mode = "color_input"
            self._needs_clear = True

    def _handle_file_select_input(self, key) -> None:
        """Handle input in file selection mode."""
        if key.name == "KEY_ESCAPE":
            self.mode = "normal"
            self._needs_clear = True
            return

        if key.name == "KEY_UP":
            if self.file_select_index > 0:
                self.file_select_index -= 1

        if key.name == "KEY_DOWN":
            if self.file_select_index < len(self.audio_files) - 1:
                self.file_select_index += 1

        if key.name == "KEY_ENTER":
            if self.audio_files:
                filepath = self.audio_files[self.file_select_index]
                if self.load_file(filepath):
                    if self.status_bar:
                        self.status_bar.set_message(f"Loaded: {os.path.basename(filepath)}")
                self.mode = "normal"
                self._needs_clear = True

    def _handle_color_input(self, key) -> None:
        """Handle input in color input mode."""
        if key.name == "KEY_ESCAPE":
            self.mode = "normal"
            self._needs_clear = True
            return

        if key.name == "KEY_ENTER":
            try:
                parts = self.input_buffer.replace(" ", "").split(",")
                if len(parts) == 3:
                    r, g, b = int(parts[0]), int(parts[1]), int(parts[2])
                    self.theme = Theme(r, g, b)
                    if self.status_bar:
                        self.status_bar.set_message(f"Color set to RGB({r},{g},{b})")
            except ValueError:
                if self.status_bar:
                    self.status_bar.set_message("Invalid RGB format")
            self.mode = "normal"
            self._needs_clear = True
            return

        if key.name == "KEY_BACKSPACE":
            self.input_buffer = self.input_buffer[:-1]
        elif len(key) == 1 and (key.isdigit() or key == ","):
            self.input_buffer += key

    def _handle_save_as_input(self, key) -> None:
        """Handle input in save-as mode."""
        if key.name == "KEY_ESCAPE":
            self.mode = "normal"
            self._needs_clear = True
            return

        if key.name == "KEY_ENTER":
            if self.processor and self.input_buffer:
                filepath = self.input_buffer
                if not filepath.endswith((".wav", ".mp3")):
                    filepath += ".wav"
                try:
                    save_audio(
                        filepath,
                        self.processor.samples,
                        self.processor.sample_rate,
                        self.processor.channels,
                    )
                    self.filepath = filepath
                    if self.status_bar:
                        self.status_bar.set_message(f"Saved: {filepath}")
                except Exception as e:
                    if self.status_bar:
                        self.status_bar.set_message(f"Save error: {e}")
            self.mode = "normal"
            self._needs_clear = True
            return

        if key.name == "KEY_BACKSPACE":
            self.input_buffer = self.input_buffer[:-1]
        elif len(key) == 1 and key.isprintable():
            self.input_buffer += key

    def run(self) -> None:
        """Run the main application loop."""
        self.setup()
        self.running = True

        # Load file if provided
        if self.filepath:
            self.load_file(self.filepath)

        with self.term.fullscreen(), self.term.cbreak(), self.term.hidden_cursor():
            while self.running:
                self.render()

                # Wait for input with timeout for responsive UI
                key = self.term.inkey(timeout=0.03)  # Faster for smooth playback indicator
                if key:
                    self.handle_input(key)

        # Clean exit
        self._stop_playback()
        print(self.term.clear)
