#!/usr/bin/env python3
"""
Audio TUI - Terminal-based audio editor.

A text user interface for applying audio effects to sound files.
"""

import argparse
import sys

from app import AudioApp
from ui.theme import Theme


def parse_args() -> argparse.Namespace:
    """
    Parse command line arguments.

    Returns:
        Parsed arguments namespace
    """
    parser = argparse.ArgumentParser(
        description="Audio TUI - Terminal-based audio editor",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py                    # Start with file browser
  python main.py audio.wav          # Open specific file
  python main.py -c 255,100,50      # Custom color theme

Key Bindings:
  V/N         Scroll waveform left/right
  +/-         Zoom in/out
  Arrows      Navigate effects menu
  Enter       Apply selected effect
  [           Set selection start
  ]           Set selection end
  Esc         Clear selection
  Ctrl+A      Select all
  p           Play/stop audio
  u           Undo
  s           Save
  S           Save as
  c           Change color
  o           Open file
  q           Quit
        """,
    )

    parser.add_argument(
        "file",
        nargs="?",
        help="Audio file to open (wav or mp3)",
    )

    parser.add_argument(
        "-c",
        "--color",
        type=str,
        help="Theme color as R,G,B (e.g., 255,100,50)",
    )

    return parser.parse_args()


def main() -> int:
    """
    Main entry point.

    Returns:
        Exit code (0 for success)
    """
    args = parse_args()

    # Parse color if provided
    theme = None
    if args.color:
        try:
            parts = args.color.replace(" ", "").split(",")
            if len(parts) == 3:
                r, g, b = int(parts[0]), int(parts[1]), int(parts[2])
                theme = Theme(r, g, b)
        except ValueError:
            print(f"Invalid color format: {args.color}", file=sys.stderr)
            print("Expected format: R,G,B (e.g., 255,100,50)", file=sys.stderr)
            return 1

    # Create and run app
    app = AudioApp(filepath=args.file, theme=theme)

    try:
        app.run()
    except KeyboardInterrupt:
        pass

    return 0


if __name__ == "__main__":
    sys.exit(main())
