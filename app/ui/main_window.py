"""
Main application window for Smart File Renamer.

Assembles all UI components and orchestrates the rename pipeline.
Uses threading for non-blocking file operations.
"""

import threading
from pathlib import Path
from typing import List, Optional
from tkinter import messagebox

import customtkinter as ctk

from app.ui.styles import Colors, Fonts, Dimensions, Strings
from app.ui.components import (
    FileDropZone,
    PatternBuilder,
    DynamicInputFields,
    PreviewTable,
    DestinationSelector,
    FileListBadge,
    StatusBar,
)
from app.core.renamer import Renamer
from app.core.mover import FileMover
from app.core.validator import Validator
from app.core.pattern_parser import PatternParser
from app.core.logger import RenameLogger
from app.models.file_item import FileItem, FileStatus
from app.utils.constants import APP_NAME, APP_VERSION, APP_WINDOW_SIZE, APP_MIN_WIDTH, APP_MIN_HEIGHT


class SmartFileRenamer(ctk.CTk):
    """
    Main application window.
    
    Manages the full rename pipeline:
    File Selection → Pattern → Input → Preview → Rename → Move → Log
    """

    def __init__(self) -> None:
        super().__init__()

        # Configure window
        self.title(f"{APP_NAME} v{APP_VERSION}")
        self.geometry(APP_WINDOW_SIZE)
        self.minsize(APP_MIN_WIDTH, APP_MIN_HEIGHT)
        self.configure(fg_color=Colors.BG_PRIMARY)

        # State
        self._file_items: List[FileItem] = []
        self._is_processing = False
        self._source_dir: str = ""

        # Core engines
        self._renamer = Renamer()
        self._mover = FileMover()
        self._validator = Validator()
        self._logger = RenameLogger()

        # Try to set up drag and drop
        self._dnd_available = False
        self._setup_dnd()

        # Build the UI
        self._build_ui()

    def _setup_dnd(self) -> None:
        """Attempt to initialize drag-and-drop support."""
        try:
            from tkinterdnd2 import DND_FILES, TkinterDnD
            # We can't mix CTk and TkinterDnD easily, so we'll skip
            # and rely on button-based selection
            self._dnd_available = False
        except ImportError:
            self._dnd_available = False

    def _build_ui(self) -> None:
        """Build the complete application UI."""
        # Main scrollable container
        self._main_scroll = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            scrollbar_button_color=Colors.BG_TERTIARY,
            scrollbar_button_hover_color=Colors.BG_HOVER,
        )
        self._main_scroll.pack(fill="both", expand=True, padx=0, pady=0)

        # Content wrapper for max-width centering
        content = ctk.CTkFrame(self._main_scroll, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=24, pady=16)

        # ─── HEADER ───
        self._build_header(content)

        # ─── FILE SELECTION ───
        self._build_file_selection(content)

        # ─── PATTERN BUILDER ───
        self._build_pattern_section(content)

        # ─── PREVIEW ───
        self._build_preview_section(content)

        # ─── DESTINATION ───
        self._build_destination_section(content)

        # ─── ACTION BUTTONS ───
        self._build_action_buttons(content)

        # ─── STATUS BAR ───
        self._status_bar = StatusBar(self)
        self._status_bar.pack(fill="x", padx=16, pady=(0, 12))

    def _build_header(self, parent: ctk.CTkFrame) -> None:
        """Build the app header section."""
        header = ctk.CTkFrame(parent, fg_color="transparent")
        header.pack(fill="x", pady=(0, 16))

        # Title row
        title_row = ctk.CTkFrame(header, fg_color="transparent")
        title_row.pack(fill="x")

        # App icon
        icon = ctk.CTkLabel(
            title_row,
            text="⚡",
            font=(Fonts.FAMILY, 28, "normal"),
        )
        icon.pack(side="left", padx=(0, 10))

        # Title text
        title = ctk.CTkLabel(
            title_row,
            text=APP_NAME,
            font=Fonts.TITLE,
            text_color=Colors.TEXT_PRIMARY,
        )
        title.pack(side="left")

        # Version badge
        version_badge = ctk.CTkLabel(
            title_row,
            text=f"v{APP_VERSION}",
            font=Fonts.TINY,
            text_color=Colors.TEXT_MUTED,
            fg_color=Colors.BG_TERTIARY,
            corner_radius=4,
            padx=8,
            pady=2,
        )
        version_badge.pack(side="left", padx=(10, 0))

        # Subtitle
        subtitle = ctk.CTkLabel(
            header,
            text="Bulk rename, organize, and move your files with powerful patterns",
            font=Fonts.SMALL,
            text_color=Colors.TEXT_MUTED,
            anchor="w",
        )
        subtitle.pack(fill="x", pady=(4, 0), padx=(42, 0))

        # Separator
        sep = ctk.CTkFrame(
            header,
            fg_color=Colors.BORDER_SUBTLE,
            height=1,
        )
        sep.pack(fill="x", pady=(12, 0))

    def _build_file_selection(self, parent: ctk.CTkFrame) -> None:
        """Build the file selection section."""
        section = ctk.CTkFrame(parent, fg_color="transparent")
        section.pack(fill="x", pady=(0, 12))

        # Section label
        label = ctk.CTkLabel(
            section,
            text="File Selection",
            font=Fonts.SUBHEADING,
            text_color=Colors.TEXT_PRIMARY,
            anchor="w",
        )
        label.pack(fill="x", pady=(0, 8))

        # Drop zone
        self._drop_zone = FileDropZone(
            section,
            on_files_selected=self._on_files_selected,
        )
        self._drop_zone.pack(fill="x")

        # File count badge
        badge_row = ctk.CTkFrame(section, fg_color="transparent")
        badge_row.pack(fill="x", pady=(8, 0))

        self._file_badge = FileListBadge(badge_row)
        self._file_badge.pack(side="left")

        # Clear button (initially hidden)
        self._clear_files_btn = ctk.CTkButton(
            badge_row,
            text="✕ Clear",
            command=self._clear_all,
            font=Fonts.SMALL,
            fg_color="transparent",
            hover_color=Colors.BG_HOVER,
            text_color=Colors.TEXT_MUTED,
            corner_radius=Dimensions.RADIUS_TINY,
            height=28,
            width=70,
        )

    def _build_pattern_section(self, parent: ctk.CTkFrame) -> None:
        """Build the pattern builder section."""
        section = ctk.CTkFrame(
            parent,
            fg_color=Colors.BG_SECONDARY,
            corner_radius=Dimensions.RADIUS_MEDIUM,
            border_width=1,
            border_color=Colors.BORDER,
        )
        section.pack(fill="x", pady=(0, 12))

        inner = ctk.CTkFrame(section, fg_color="transparent")
        inner.pack(fill="x", padx=20, pady=16)

        # Pattern builder
        self._pattern_builder = PatternBuilder(
            inner,
            on_pattern_change=self._on_pattern_change,
        )
        self._pattern_builder.pack(fill="x")

        # Dynamic input fields
        self._input_fields = DynamicInputFields(inner)
        self._input_fields.pack(fill="x")

    def _build_preview_section(self, parent: ctk.CTkFrame) -> None:
        """Build the preview table section."""
        section = ctk.CTkFrame(parent, fg_color="transparent")
        section.pack(fill="x", pady=(0, 12))

        # Header row with label and preview button
        header = ctk.CTkFrame(section, fg_color="transparent")
        header.pack(fill="x", pady=(0, 8))

        label = ctk.CTkLabel(
            header,
            text="Preview",
            font=Fonts.SUBHEADING,
            text_color=Colors.TEXT_PRIMARY,
            anchor="w",
        )
        label.pack(side="left")

        self._preview_btn = ctk.CTkButton(
            header,
            text=Strings.PREVIEW_BUTTON,
            command=self._generate_preview,
            font=Fonts.SMALL_BOLD,
            fg_color=Colors.ACCENT_SECONDARY,
            hover_color="#00b5b0",
            corner_radius=Dimensions.RADIUS_TINY,
            height=32,
            width=110,
        )
        self._preview_btn.pack(side="right")

        # Preview table
        self._preview_table = PreviewTable(section, height=250)
        self._preview_table.pack(fill="x")

    def _build_destination_section(self, parent: ctk.CTkFrame) -> None:
        """Build the destination folder section."""
        section = ctk.CTkFrame(
            parent,
            fg_color=Colors.BG_SECONDARY,
            corner_radius=Dimensions.RADIUS_MEDIUM,
            border_width=1,
            border_color=Colors.BORDER,
        )
        section.pack(fill="x", pady=(0, 12))

        inner = ctk.CTkFrame(section, fg_color="transparent")
        inner.pack(fill="x", padx=20, pady=16)

        self._dest_selector = DestinationSelector(inner)
        self._dest_selector.pack(fill="x")

    def _build_action_buttons(self, parent: ctk.CTkFrame) -> None:
        """Build the action buttons row."""
        actions = ctk.CTkFrame(parent, fg_color="transparent")
        actions.pack(fill="x", pady=(0, 8))

        # Rename & Move button (primary)
        self._rename_btn = ctk.CTkButton(
            actions,
            text=Strings.RENAME_BUTTON,
            command=self._execute_rename,
            font=(Fonts.FAMILY, 15, "bold"),
            fg_color=Colors.ACCENT_PRIMARY,
            hover_color=Colors.ACCENT_HOVER,
            corner_radius=Dimensions.RADIUS_SMALL,
            height=48,
        )
        self._rename_btn.pack(fill="x", pady=(0, 8))

        # Secondary buttons row
        secondary = ctk.CTkFrame(actions, fg_color="transparent")
        secondary.pack(fill="x")

        self._clear_btn = ctk.CTkButton(
            secondary,
            text=Strings.CLEAR_BUTTON,
            command=self._clear_all,
            font=Fonts.SMALL_BOLD,
            fg_color="transparent",
            hover_color=Colors.BG_HOVER,
            text_color=Colors.TEXT_MUTED,
            border_width=1,
            border_color=Colors.BORDER,
            corner_radius=Dimensions.RADIUS_SMALL,
            height=36,
            width=120,
        )
        self._clear_btn.pack(side="right")

    # ──────────────────────────────────────────────
    # EVENT HANDLERS
    # ──────────────────────────────────────────────

    def _on_files_selected(self, paths: List[Path]) -> None:
        """Handle file selection from drop zone or file dialog."""
        self._file_items = [FileItem(original_path=p) for p in paths]

        # Track source directory
        if paths:
            self._source_dir = str(paths[0].parent)

        # Update UI
        self._file_badge.update_count(len(self._file_items))
        self._clear_files_btn.pack(side="right", padx=(8, 0))
        self._drop_zone.set_active_style(True)

        # Update status
        self._status_bar.set_status(
            f"{len(self._file_items)} file{'s' if len(self._file_items) != 1 else ''} loaded — set a pattern and preview",
            Colors.INFO,
        )

    def _on_pattern_change(self, pattern: str) -> None:
        """Handle pattern text changes — update dynamic input fields."""
        try:
            parser = PatternParser()
            parser.parse(pattern)
            requirements = parser.get_input_requirements()
            self._input_fields.update_fields(
                text_count=requirements["text_count"],
                needs_date=requirements["needs_date"],
                needs_time=requirements["needs_time"],
            )
        except ValueError:
            # Pattern is incomplete/invalid — clear input fields
            self._input_fields.update_fields(0, False, False)

    def _generate_preview(self) -> None:
        """Generate rename preview and display in the table."""
        # Validate state
        if not self._file_items:
            messagebox.showwarning("No Files", "Please select files first.")
            return

        pattern = self._pattern_builder.get_pattern()
        if not pattern:
            messagebox.showwarning("No Pattern", "Please enter a rename pattern.")
            return

        # Validate pattern
        is_valid, error = self._validator.validate_pattern(pattern)
        if not is_valid:
            messagebox.showerror("Invalid Pattern", error)
            return

        # Gather input values
        text_values = self._input_fields.get_text_values()
        date_raw = self._input_fields.get_date_value()
        time_raw = self._input_fields.get_time_value()

        # Parse pattern to check requirements
        parser = PatternParser()
        parser.parse(pattern)
        reqs = parser.get_input_requirements()

        # Validate text inputs
        if reqs["text_count"] > 0:
            for i, text_val in enumerate(text_values):
                is_valid_text, text_err = self._validator.validate_text_input(text_val)
                if not is_valid_text:
                    label = f"Text {i + 1}" if reqs["text_count"] > 1 else "Text"
                    messagebox.showerror("Invalid Input", f"{label}: {text_err}")
                    return

        # Validate date
        date_formatted = None
        if reqs["needs_date"]:
            if not date_raw:
                messagebox.showerror("Missing Date", "Please enter a date value (DD-MM-YYYY).")
                return
            is_valid_date, date_err, date_formatted = self._validator.validate_date(date_raw)
            if not is_valid_date:
                messagebox.showerror("Invalid Date", date_err)
                return

        # Validate time
        time_formatted = None
        if reqs["needs_time"]:
            if not time_raw:
                messagebox.showerror("Missing Time", "Please enter a time value.")
                return
            is_valid_time, time_err, time_formatted = self._validator.validate_time(time_raw)
            if not is_valid_time:
                messagebox.showerror("Invalid Time", time_err)
                return

        # Reset file items to fresh state for re-preview
        fresh_items = [FileItem(original_path=fi.original_path) for fi in self._file_items]
        self._file_items = fresh_items

        # Generate preview
        try:
            self._renamer.prepare_renames(
                files=self._file_items,
                pattern=pattern,
                text_values=text_values,
                date_value=date_formatted,
                time_value=time_formatted,
            )

            # Build preview data
            preview_data = [
                (item.original_name, item.display_new_name)
                for item in self._file_items
            ]

            self._preview_table.update_preview(preview_data)

            # Count errors
            errors = [f for f in self._file_items if f.status == FileStatus.ERROR]
            if errors:
                self._status_bar.set_status(
                    f"Preview generated with {len(errors)} error(s)",
                    Colors.WARNING,
                )
            else:
                self._status_bar.set_status(
                    f"Preview ready — {len(self._file_items)} files to rename",
                    Colors.SUCCESS,
                )

        except ValueError as e:
            messagebox.showerror("Pattern Error", str(e))

    def _execute_rename(self) -> None:
        """Execute the rename and move operations in a background thread."""
        if self._is_processing:
            return

        # Validate everything before starting
        if not self._file_items:
            messagebox.showwarning("No Files", "Please select files first.")
            return

        pattern = self._pattern_builder.get_pattern()
        if not pattern:
            messagebox.showwarning("No Pattern", "Please enter a rename pattern.")
            return

        destination = self._dest_selector.get_path()
        if not destination:
            messagebox.showwarning("No Destination", "Please select a destination folder.")
            return

        # Check if preview has been generated
        has_preview = any(
            fi.status == FileStatus.PREVIEWED for fi in self._file_items
        )
        if not has_preview:
            # Auto-generate preview first
            self._generate_preview()
            has_preview = any(
                fi.status == FileStatus.PREVIEWED for fi in self._file_items
            )
            if not has_preview:
                return  # Preview failed

        # Confirm with user
        count = len([f for f in self._file_items if f.status != FileStatus.ERROR])
        if count == 0:
            messagebox.showwarning("No Valid Files", "All files have errors. Fix the pattern and try again.")
            return

        confirm = messagebox.askyesno(
            "Confirm Rename & Move",
            f"Rename {count} file(s) and move to:\n\n{destination}\n\nThis action cannot be undone. Continue?",
        )
        if not confirm:
            return

        # Start processing in background thread
        self._is_processing = True
        self._rename_btn.configure(state="disabled", text="Processing...")
        self._preview_btn.configure(state="disabled")
        self._status_bar.set_status(Strings.PROCESSING, Colors.ACCENT_SECONDARY)
        self._status_bar.set_progress(0)

        thread = threading.Thread(
            target=self._rename_worker,
            args=(destination,),
            daemon=True,
        )
        thread.start()

    def _rename_worker(self, destination: Path) -> None:
        """
        Background worker thread for rename + move operations.
        
        Updates the UI via after() callbacks.
        """
        total = len(self._file_items)
        valid_files = [f for f in self._file_items if f.status != FileStatus.ERROR]

        try:
            # Phase 1: Rename files
            self.after(0, lambda: self._status_bar.set_status(
                "Renaming files...", Colors.ACCENT_SECONDARY
            ))

            def rename_progress(current: int, total_count: int, filename: str) -> None:
                progress = current / (total_count * 2)  # First half of total progress
                self.after(0, lambda p=progress: self._status_bar.set_progress(p))
                self.after(0, lambda f=filename: self._status_bar.set_status(
                    f"Renaming: {f}", Colors.ACCENT_SECONDARY
                ))

            rename_results = self._renamer.execute_renames(
                files=valid_files,
                progress_callback=rename_progress,
            )

            # Phase 2: Move files
            self.after(0, lambda: self._status_bar.set_status(
                "Moving files to destination...", Colors.ACCENT_SECONDARY
            ))

            renamed_files = [f for f in self._file_items if f.status == FileStatus.RENAMED]

            def move_progress(current: int, total_count: int, filename: str) -> None:
                progress = 0.5 + (current / (total_count * 2))  # Second half
                self.after(0, lambda p=progress: self._status_bar.set_progress(p))
                self.after(0, lambda f=filename: self._status_bar.set_status(
                    f"Moving: {f}", Colors.ACCENT_SECONDARY
                ))

            move_results = self._mover.move_files(
                files=renamed_files,
                destination=destination,
                progress_callback=move_progress,
            )

            # Phase 3: Log results
            log_file = self._logger.log_operation(
                files=self._file_items,
                source_dir=self._source_dir,
            )

            # Report results
            success_count = sum(1 for f in self._file_items if f.status == FileStatus.MOVED)
            error_count = sum(1 for f in self._file_items if f.status == FileStatus.ERROR)

            self.after(0, lambda: self._on_operation_complete(
                success_count, error_count, log_file
            ))

        except Exception as e:
            self.after(0, lambda: self._on_operation_error(str(e)))

    def _on_operation_complete(
        self, success_count: int, error_count: int, log_file: Path
    ) -> None:
        """Handle completion of the rename/move operation (on UI thread)."""
        self._is_processing = False
        self._rename_btn.configure(state="normal", text=Strings.RENAME_BUTTON)
        self._preview_btn.configure(state="normal")
        self._status_bar.set_progress(1.0)

        if error_count == 0:
            self._status_bar.set_status(
                f"✓ {success_count} files renamed and moved successfully!",
                Colors.SUCCESS,
            )
            messagebox.showinfo(
                "Success",
                f"All {success_count} files have been renamed and moved.\n\n"
                f"Log saved to:\n{log_file}",
            )
        else:
            self._status_bar.set_status(
                f"Completed with {error_count} error(s). {success_count} succeeded.",
                Colors.WARNING,
            )
            messagebox.showwarning(
                "Completed with Errors",
                f"{success_count} files succeeded, {error_count} failed.\n\n"
                f"Log saved to:\n{log_file}",
            )

        # Update preview to show final state
        preview_data = [
            (item.original_name, item.display_new_name)
            for item in self._file_items
        ]
        self._preview_table.update_preview(preview_data)

    def _on_operation_error(self, error: str) -> None:
        """Handle an unexpected error during operation (on UI thread)."""
        self._is_processing = False
        self._rename_btn.configure(state="normal", text=Strings.RENAME_BUTTON)
        self._preview_btn.configure(state="normal")
        self._status_bar.set_status(f"Error: {error}", Colors.ERROR)
        messagebox.showerror("Operation Failed", f"An error occurred:\n\n{error}")

    def _clear_all(self) -> None:
        """Clear all state and reset the UI."""
        self._file_items = []
        self._source_dir = ""

        self._file_badge.update_count(0)
        self._clear_files_btn.pack_forget()
        self._drop_zone.set_active_style(False)
        self._pattern_builder.clear()
        self._input_fields.clear()
        self._input_fields.update_fields(0, False, False)
        self._preview_table.clear()
        self._dest_selector.clear()
        self._status_bar.reset()
