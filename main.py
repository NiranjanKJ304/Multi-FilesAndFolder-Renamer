"""
Smart File Renamer — Entry Point

A professional desktop application for bulk file renaming and organization.
Built with Python and CustomTkinter.

Usage:
    python main.py
"""

import sys
from pathlib import Path

# Ensure the project root is in the Python path
project_root = Path(__file__).parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

import customtkinter as ctk

from app.ui.main_window import SmartFileRenamer


def main() -> None:
    """Launch the Smart File Renamer application."""
    # Set appearance and theme
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("dark-blue")

    # Create and run the application
    app = SmartFileRenamer()
    app.mainloop()


if __name__ == "__main__":
    main()
