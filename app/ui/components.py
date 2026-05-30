"""
Reusable UI components for Smart File Renamer.

All components use CustomTkinter and the app's design system.
"""

import customtkinter as ctk
from tkinter import filedialog
from typing import Callable, List, Optional, Tuple
from pathlib import Path

from app.ui.styles import Colors, Fonts, Dimensions, Strings
from app.utils.constants import (
    TOKEN_TEXT, TOKEN_DATE, TOKEN_TIME, TOKEN_NUMBER,
    TOKEN_LABELS, FILE_DIALOG_FILETYPES,
)


class FileDropZone(ctk.CTkFrame):
    """
    File selection area with drag-and-drop styling and file/folder buttons.
    """

    def __init__(
        self,
        master,
        on_files_selected: Callable[[List[Path]], None],
        **kwargs,
    ) -> None:
        super().__init__(
            master,
            fg_color=Colors.DROP_ZONE_BG,
            corner_radius=Dimensions.RADIUS_LARGE,
            border_width=2,
            border_color=Colors.BORDER,
            **kwargs,
        )
        self._on_files_selected = on_files_selected
        self._setup_ui()

    def _setup_ui(self) -> None:
        """Build the drop zone layout."""
        # Inner padding frame
        inner = ctk.CTkFrame(self, fg_color="transparent")
        inner.pack(expand=True, fill="both", padx=20, pady=16)

        # Icon and text
        icon_label = ctk.CTkLabel(
            inner,
            text="📄",
            font=(Fonts.FAMILY, 36, "normal"),
            text_color=Colors.TEXT_MUTED,
        )
        icon_label.pack(pady=(4, 2))

        main_text = ctk.CTkLabel(
            inner,
            text=Strings.DROP_ZONE_TEXT,
            font=Fonts.HEADING,
            text_color=Colors.TEXT_PRIMARY,
        )
        main_text.pack(pady=(0, 2))

        sub_text = ctk.CTkLabel(
            inner,
            text=Strings.DROP_ZONE_SUBTEXT,
            font=Fonts.SMALL,
            text_color=Colors.TEXT_MUTED,
        )
        sub_text.pack(pady=(0, 10))

        # Buttons row
        btn_frame = ctk.CTkFrame(inner, fg_color="transparent")
        btn_frame.pack(pady=(0, 4))

        self._files_btn = ctk.CTkButton(
            btn_frame,
            text=Strings.SELECT_FILES,
            command=self._select_files,
            font=Fonts.BODY_BOLD,
            fg_color=Colors.ACCENT_PRIMARY,
            hover_color=Colors.ACCENT_HOVER,
            corner_radius=Dimensions.RADIUS_SMALL,
            height=Dimensions.BUTTON_HEIGHT,
            width=160,
        )
        self._files_btn.pack(side="left", padx=6)

        self._folder_btn = ctk.CTkButton(
            btn_frame,
            text=Strings.SELECT_FOLDER,
            command=self._select_folder,
            font=Fonts.BODY_BOLD,
            fg_color=Colors.BG_TERTIARY,
            hover_color=Colors.BG_HOVER,
            border_width=1,
            border_color=Colors.BORDER,
            corner_radius=Dimensions.RADIUS_SMALL,
            height=Dimensions.BUTTON_HEIGHT,
            width=160,
        )
        self._folder_btn.pack(side="left", padx=6)

    def _select_files(self) -> None:
        """Open file dialog to select multiple files."""
        filepaths = filedialog.askopenfilenames(
            title="Select Files to Rename",
            filetypes=FILE_DIALOG_FILETYPES,
        )
        if filepaths:
            paths = [Path(f) for f in filepaths]
            self._on_files_selected(paths)

    def _select_folder(self) -> None:
        """Open folder dialog to select a directory."""
        folder = filedialog.askdirectory(title="Select Folder Containing Files")
        if folder:
            folder_path = Path(folder)
            from app.utils.helpers import get_files_from_directory
            files = get_files_from_directory(folder_path)
            if files:
                self._on_files_selected(files)

    def set_active_style(self, active: bool = True) -> None:
        """Toggle the active/inactive visual state of the drop zone."""
        if active:
            self.configure(
                border_color=Colors.ACCENT_PRIMARY,
                fg_color=Colors.DROP_ZONE_ACTIVE,
            )
        else:
            self.configure(
                border_color=Colors.BORDER,
                fg_color=Colors.DROP_ZONE_BG,
            )


class PatternBuilder(ctk.CTkFrame):
    """
    Pattern input with token insert buttons.
    """

    def __init__(
        self,
        master,
        on_pattern_change: Optional[Callable[[str], None]] = None,
        **kwargs,
    ) -> None:
        super().__init__(master, fg_color="transparent", **kwargs)
        self._on_pattern_change = on_pattern_change
        self._setup_ui()

    def _setup_ui(self) -> None:
        """Build the pattern builder layout."""
        # Section label
        label = ctk.CTkLabel(
            self,
            text="Rename Pattern",
            font=Fonts.SUBHEADING,
            text_color=Colors.TEXT_PRIMARY,
            anchor="w",
        )
        label.pack(fill="x", pady=(0, 6))

        # Pattern entry
        entry_frame = ctk.CTkFrame(self, fg_color="transparent")
        entry_frame.pack(fill="x", pady=(0, 8))

        self._pattern_entry = ctk.CTkEntry(
            entry_frame,
            placeholder_text=Strings.PATTERN_PLACEHOLDER,
            font=Fonts.MONO,
            fg_color=Colors.BG_INPUT,
            border_color=Colors.BORDER,
            text_color=Colors.TEXT_PRIMARY,
            placeholder_text_color=Colors.TEXT_MUTED,
            corner_radius=Dimensions.RADIUS_SMALL,
            height=Dimensions.INPUT_HEIGHT,
            border_width=1,
        )
        self._pattern_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))

        # Token insert buttons
        tokens_frame = ctk.CTkFrame(self, fg_color="transparent")
        tokens_frame.pack(fill="x")

        tokens_label = ctk.CTkLabel(
            tokens_frame,
            text="Insert Token:",
            font=Fonts.SMALL,
            text_color=Colors.TEXT_SECONDARY,
        )
        tokens_label.pack(side="left", padx=(0, 8))

        token_colors = {
            TOKEN_TEXT: Colors.ACCENT_PRIMARY,
            TOKEN_DATE: Colors.ACCENT_WARM,
            TOKEN_TIME: Colors.ACCENT_SECONDARY,
            TOKEN_NUMBER: Colors.SUCCESS,
        }

        for token in [TOKEN_TEXT, TOKEN_DATE, TOKEN_TIME, TOKEN_NUMBER]:
            btn = ctk.CTkButton(
                tokens_frame,
                text=TOKEN_LABELS[token],
                command=lambda t=token: self._insert_token(t),
                font=Fonts.SMALL_BOLD,
                fg_color=token_colors.get(token, Colors.ACCENT_PRIMARY),
                hover_color=Colors.BG_HOVER,
                corner_radius=Dimensions.RADIUS_TINY,
                height=Dimensions.TOKEN_BUTTON_HEIGHT,
                width=80,
            )
            btn.pack(side="left", padx=3)

    def _insert_token(self, token: str) -> None:
        """Insert a token at the current cursor position."""
        current = self._pattern_entry.get()
        cursor_pos = self._pattern_entry.index("insert") if self._pattern_entry.index("insert") else len(current)
        # Insert the token at cursor position
        new_text = current[:cursor_pos] + token + current[cursor_pos:]
        self._pattern_entry.delete(0, "end")
        self._pattern_entry.insert(0, new_text)
        # Move cursor after the inserted token
        self._pattern_entry.icursor(cursor_pos + len(token))
        self._pattern_entry.focus()

        if self._on_pattern_change:
            self._on_pattern_change(new_text)

    def get_pattern(self) -> str:
        """Get the current pattern string."""
        return self._pattern_entry.get().strip()

    def set_pattern(self, pattern: str) -> None:
        """Set the pattern string."""
        self._pattern_entry.delete(0, "end")
        self._pattern_entry.insert(0, pattern)

    def clear(self) -> None:
        """Clear the pattern entry."""
        self._pattern_entry.delete(0, "end")


class DynamicInputFields(ctk.CTkFrame):
    """
    Dynamic input fields that appear based on which tokens are in the pattern.
    Shows text inputs, date input, and time input as needed.
    """

    def __init__(self, master, **kwargs) -> None:
        super().__init__(master, fg_color="transparent", **kwargs)
        self._text_entries: List[ctk.CTkEntry] = []
        self._date_entry: Optional[ctk.CTkEntry] = None
        self._time_entry: Optional[ctk.CTkEntry] = None
        self._current_frame: Optional[ctk.CTkFrame] = None

    def update_fields(
        self,
        text_count: int = 0,
        needs_date: bool = False,
        needs_time: bool = False,
    ) -> None:
        """
        Rebuild the input fields based on pattern requirements.
        
        Args:
            text_count: Number of {text} tokens in the pattern.
            needs_date: Whether the pattern contains {date}.
            needs_time: Whether the pattern contains {time}.
        """
        # Clear existing widgets
        if self._current_frame:
            self._current_frame.destroy()

        self._text_entries = []
        self._date_entry = None
        self._time_entry = None

        if text_count == 0 and not needs_date and not needs_time:
            return

        self._current_frame = ctk.CTkFrame(self, fg_color="transparent")
        self._current_frame.pack(fill="x", pady=(8, 0))

        # Section label
        section_label = ctk.CTkLabel(
            self._current_frame,
            text="Input Values",
            font=Fonts.SUBHEADING,
            text_color=Colors.TEXT_PRIMARY,
            anchor="w",
        )
        section_label.pack(fill="x", pady=(0, 8))

        # Fields container with grid
        fields = ctk.CTkFrame(self._current_frame, fg_color="transparent")
        fields.pack(fill="x")

        row = 0

        # Text inputs
        for i in range(text_count):
            label_text = f"Text {i + 1}" if text_count > 1 else "Text"
            label = ctk.CTkLabel(
                fields,
                text=label_text,
                font=Fonts.BODY,
                text_color=Colors.TEXT_SECONDARY,
                width=80,
                anchor="w",
            )
            label.grid(row=row, column=0, sticky="w", padx=(0, 10), pady=4)

            entry = ctk.CTkEntry(
                fields,
                placeholder_text=Strings.TEXT_PLACEHOLDER,
                font=Fonts.BODY,
                fg_color=Colors.BG_INPUT,
                border_color=Colors.BORDER,
                text_color=Colors.TEXT_PRIMARY,
                placeholder_text_color=Colors.TEXT_MUTED,
                corner_radius=Dimensions.RADIUS_SMALL,
                height=Dimensions.INPUT_HEIGHT,
                border_width=1,
            )
            entry.grid(row=row, column=1, sticky="ew", pady=4)
            self._text_entries.append(entry)
            row += 1

        # Date input
        if needs_date:
            label = ctk.CTkLabel(
                fields,
                text="Date",
                font=Fonts.BODY,
                text_color=Colors.TEXT_SECONDARY,
                width=80,
                anchor="w",
            )
            label.grid(row=row, column=0, sticky="w", padx=(0, 10), pady=4)

            self._date_entry = ctk.CTkEntry(
                fields,
                placeholder_text=Strings.DATE_PLACEHOLDER,
                font=Fonts.BODY,
                fg_color=Colors.BG_INPUT,
                border_color=Colors.BORDER,
                text_color=Colors.TEXT_PRIMARY,
                placeholder_text_color=Colors.TEXT_MUTED,
                corner_radius=Dimensions.RADIUS_SMALL,
                height=Dimensions.INPUT_HEIGHT,
                border_width=1,
            )
            self._date_entry.grid(row=row, column=1, sticky="ew", pady=4)
            row += 1

        # Time input
        if needs_time:
            label = ctk.CTkLabel(
                fields,
                text="Time",
                font=Fonts.BODY,
                text_color=Colors.TEXT_SECONDARY,
                width=80,
                anchor="w",
            )
            label.grid(row=row, column=0, sticky="w", padx=(0, 10), pady=4)

            self._time_entry = ctk.CTkEntry(
                fields,
                placeholder_text=Strings.TIME_PLACEHOLDER,
                font=Fonts.BODY,
                fg_color=Colors.BG_INPUT,
                border_color=Colors.BORDER,
                text_color=Colors.TEXT_PRIMARY,
                placeholder_text_color=Colors.TEXT_MUTED,
                corner_radius=Dimensions.RADIUS_SMALL,
                height=Dimensions.INPUT_HEIGHT,
                border_width=1,
            )
            self._time_entry.grid(row=row, column=1, sticky="ew", pady=4)

        # Make entry column expand
        fields.columnconfigure(1, weight=1)

    def get_text_values(self) -> List[str]:
        """Get all text input values."""
        return [entry.get().strip() for entry in self._text_entries]

    def get_date_value(self) -> Optional[str]:
        """Get the date input value, or None if no date field."""
        if self._date_entry:
            return self._date_entry.get().strip()
        return None

    def get_time_value(self) -> Optional[str]:
        """Get the time input value, or None if no time field."""
        if self._time_entry:
            return self._time_entry.get().strip()
        return None

    def clear(self) -> None:
        """Clear all input fields."""
        for entry in self._text_entries:
            entry.delete(0, "end")
        if self._date_entry:
            self._date_entry.delete(0, "end")
        if self._time_entry:
            self._time_entry.delete(0, "end")


class PreviewTable(ctk.CTkFrame):
    """
    Scrollable preview table showing old name → new name mapping.
    """

    def __init__(self, master, **kwargs) -> None:
        super().__init__(
            master,
            fg_color=Colors.BG_SECONDARY,
            corner_radius=Dimensions.RADIUS_MEDIUM,
            border_width=1,
            border_color=Colors.BORDER,
            **kwargs,
        )
        self._rows: List[ctk.CTkFrame] = []
        self._setup_ui()

    def _setup_ui(self) -> None:
        """Build the preview table layout."""
        # Header
        header = ctk.CTkFrame(
            self,
            fg_color=Colors.BG_TERTIARY,
            corner_radius=0,
            height=36,
        )
        header.pack(fill="x", padx=1, pady=(1, 0))
        header.pack_propagate(False)

        # Number column header
        num_header = ctk.CTkLabel(
            header,
            text="#",
            font=Fonts.SMALL_BOLD,
            text_color=Colors.TEXT_SECONDARY,
            width=40,
            anchor="center",
        )
        num_header.pack(side="left", padx=(10, 0))

        old_header = ctk.CTkLabel(
            header,
            text="Original Name",
            font=Fonts.SMALL_BOLD,
            text_color=Colors.TEXT_SECONDARY,
            anchor="w",
        )
        old_header.pack(side="left", fill="x", expand=True, padx=10)

        arrow_header = ctk.CTkLabel(
            header,
            text="→",
            font=Fonts.BODY_BOLD,
            text_color=Colors.ACCENT_SECONDARY,
            width=30,
            anchor="center",
        )
        arrow_header.pack(side="left")

        new_header = ctk.CTkLabel(
            header,
            text="New Name",
            font=Fonts.SMALL_BOLD,
            text_color=Colors.TEXT_SECONDARY,
            anchor="w",
        )
        new_header.pack(side="left", fill="x", expand=True, padx=10)

        # Scrollable body
        self._scroll_frame = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            corner_radius=0,
        )
        self._scroll_frame.pack(fill="both", expand=True, padx=1, pady=(0, 1))

        # Empty state label
        self._empty_label = ctk.CTkLabel(
            self._scroll_frame,
            text="No preview available. Select files and set a pattern to preview.",
            font=Fonts.SMALL,
            text_color=Colors.TEXT_MUTED,
        )
        self._empty_label.pack(pady=20)

    def update_preview(
        self,
        items: List[Tuple[str, str]],
    ) -> None:
        """
        Update the preview table with old → new name pairs.
        
        Args:
            items: List of (old_name, new_name) tuples.
        """
        # Clear existing rows
        self._clear_rows()

        if not items:
            self._empty_label.pack(pady=20)
            return

        self._empty_label.pack_forget()

        for i, (old_name, new_name) in enumerate(items):
            bg_color = Colors.TABLE_ROW_ALT if i % 2 == 0 else "transparent"

            row_frame = ctk.CTkFrame(
                self._scroll_frame,
                fg_color=bg_color,
                corner_radius=4,
                height=Dimensions.PREVIEW_ROW_HEIGHT,
            )
            row_frame.pack(fill="x", pady=1, padx=2)
            row_frame.pack_propagate(False)

            # Row number
            num_label = ctk.CTkLabel(
                row_frame,
                text=str(i + 1),
                font=Fonts.MONO_SMALL,
                text_color=Colors.TEXT_MUTED,
                width=40,
                anchor="center",
            )
            num_label.pack(side="left", padx=(10, 0))

            old_label = ctk.CTkLabel(
                row_frame,
                text=old_name,
                font=Fonts.MONO_SMALL,
                text_color=Colors.TEXT_SECONDARY,
                anchor="w",
            )
            old_label.pack(side="left", fill="x", expand=True, padx=10)

            arrow_label = ctk.CTkLabel(
                row_frame,
                text="→",
                font=Fonts.BODY_BOLD,
                text_color=Colors.ACCENT_SECONDARY,
                width=30,
                anchor="center",
            )
            arrow_label.pack(side="left")

            new_label = ctk.CTkLabel(
                row_frame,
                text=new_name,
                font=Fonts.MONO_SMALL,
                text_color=Colors.SUCCESS,
                anchor="w",
            )
            new_label.pack(side="left", fill="x", expand=True, padx=10)

            self._rows.append(row_frame)

    def _clear_rows(self) -> None:
        """Remove all preview rows."""
        for row in self._rows:
            row.destroy()
        self._rows.clear()

    def clear(self) -> None:
        """Clear the preview and show empty state."""
        self._clear_rows()
        self._empty_label.pack(pady=20)


class DestinationSelector(ctk.CTkFrame):
    """
    Destination folder selection widget.
    """

    def __init__(self, master, **kwargs) -> None:
        super().__init__(master, fg_color="transparent", **kwargs)
        self._selected_path: Optional[Path] = None
        self._setup_ui()

    def _setup_ui(self) -> None:
        """Build the destination selector layout."""
        label = ctk.CTkLabel(
            self,
            text="Destination Folder",
            font=Fonts.SUBHEADING,
            text_color=Colors.TEXT_PRIMARY,
            anchor="w",
        )
        label.pack(fill="x", pady=(0, 6))

        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x")

        self._path_entry = ctk.CTkEntry(
            row,
            placeholder_text=Strings.DEST_PLACEHOLDER,
            font=Fonts.BODY,
            fg_color=Colors.BG_INPUT,
            border_color=Colors.BORDER,
            text_color=Colors.TEXT_PRIMARY,
            placeholder_text_color=Colors.TEXT_MUTED,
            corner_radius=Dimensions.RADIUS_SMALL,
            height=Dimensions.INPUT_HEIGHT,
            border_width=1,
            state="disabled",
        )
        self._path_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))

        self._browse_btn = ctk.CTkButton(
            row,
            text=Strings.BROWSE_DESTINATION,
            command=self._browse,
            font=Fonts.BODY_BOLD,
            fg_color=Colors.BG_TERTIARY,
            hover_color=Colors.BG_HOVER,
            border_width=1,
            border_color=Colors.BORDER,
            corner_radius=Dimensions.RADIUS_SMALL,
            height=Dimensions.BUTTON_HEIGHT,
            width=120,
        )
        self._browse_btn.pack(side="right")

    def _browse(self) -> None:
        """Open folder browser dialog."""
        folder = filedialog.askdirectory(title="Select Destination Folder")
        if folder:
            self._selected_path = Path(folder)
            self._path_entry.configure(state="normal")
            self._path_entry.delete(0, "end")
            self._path_entry.insert(0, str(self._selected_path))
            self._path_entry.configure(state="disabled")

    def get_path(self) -> Optional[Path]:
        """Get the selected destination path."""
        return self._selected_path

    def clear(self) -> None:
        """Clear the selected path."""
        self._selected_path = None
        self._path_entry.configure(state="normal")
        self._path_entry.delete(0, "end")
        self._path_entry.configure(state="disabled")


class FileListBadge(ctk.CTkFrame):
    """
    Compact badge showing the number of selected files.
    """

    def __init__(self, master, **kwargs) -> None:
        super().__init__(
            master,
            fg_color=Colors.BG_TERTIARY,
            corner_radius=Dimensions.RADIUS_SMALL,
            **kwargs,
        )
        self._setup_ui()

    def _setup_ui(self) -> None:
        """Build the badge layout."""
        self._icon = ctk.CTkLabel(
            self,
            text="📋",
            font=(Fonts.FAMILY, 14, "normal"),
        )
        self._icon.pack(side="left", padx=(10, 4), pady=6)

        self._label = ctk.CTkLabel(
            self,
            text=Strings.NO_FILES,
            font=Fonts.BODY,
            text_color=Colors.TEXT_SECONDARY,
        )
        self._label.pack(side="left", padx=(0, 10), pady=6)

    def update_count(self, count: int) -> None:
        """Update the file count display."""
        if count == 0:
            self._label.configure(
                text=Strings.NO_FILES,
                text_color=Colors.TEXT_MUTED,
            )
        else:
            self._label.configure(
                text=f"{count} file{'s' if count != 1 else ''} selected",
                text_color=Colors.TEXT_PRIMARY,
            )


class StatusBar(ctk.CTkFrame):
    """
    Bottom status bar with progress bar and status text.
    """

    def __init__(self, master, **kwargs) -> None:
        super().__init__(
            master,
            fg_color=Colors.BG_SECONDARY,
            corner_radius=Dimensions.RADIUS_MEDIUM,
            height=50,
            **kwargs,
        )
        self.pack_propagate(False)
        self._setup_ui()

    def _setup_ui(self) -> None:
        """Build the status bar layout."""
        inner = ctk.CTkFrame(self, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=16, pady=8)

        self._status_label = ctk.CTkLabel(
            inner,
            text=Strings.READY,
            font=Fonts.SMALL,
            text_color=Colors.TEXT_SECONDARY,
            anchor="w",
        )
        self._status_label.pack(side="left", padx=(0, 16))

        self._progress_bar = ctk.CTkProgressBar(
            inner,
            fg_color=Colors.PROGRESS_BG,
            progress_color=Colors.ACCENT_PRIMARY,
            corner_radius=4,
            height=8,
        )
        self._progress_bar.pack(side="left", fill="x", expand=True, padx=(0, 12))
        self._progress_bar.set(0)

        self._percent_label = ctk.CTkLabel(
            inner,
            text="0%",
            font=Fonts.SMALL_BOLD,
            text_color=Colors.TEXT_MUTED,
            width=45,
            anchor="e",
        )
        self._percent_label.pack(side="right")

    def set_status(self, text: str, color: str = Colors.TEXT_SECONDARY) -> None:
        """Update the status text."""
        self._status_label.configure(text=text, text_color=color)

    def set_progress(self, value: float) -> None:
        """Set progress bar value (0.0 to 1.0)."""
        self._progress_bar.set(value)
        percent = int(value * 100)
        self._percent_label.configure(text=f"{percent}%")

        # Update color based on completion
        if value >= 1.0:
            self._percent_label.configure(text_color=Colors.SUCCESS)
        else:
            self._percent_label.configure(text_color=Colors.TEXT_ACCENT)

    def reset(self) -> None:
        """Reset the status bar."""
        self.set_status(Strings.READY)
        self.set_progress(0)
        self._percent_label.configure(text_color=Colors.TEXT_MUTED)
