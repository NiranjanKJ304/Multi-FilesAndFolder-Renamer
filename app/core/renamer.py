"""
Rename engine — orchestrates the rename pipeline.

Prepares rename previews and executes actual file renaming.
"""

from pathlib import Path
from typing import List, Optional, Dict, Callable

from app.models.file_item import FileItem, FileStatus
from app.core.pattern_parser import PatternParser
from app.core.validator import Validator
from app.utils.helpers import sanitize_filename


class RenameResult:
    """Result of a rename operation for a single file."""

    def __init__(self, file_item: FileItem, success: bool, message: str = "") -> None:
        self.file_item = file_item
        self.success = success
        self.message = message

    def __repr__(self) -> str:
        status = "OK" if self.success else "FAIL"
        return f"RenameResult({self.file_item.original_name} -> {self.file_item.display_new_name}: {status})"


class Renamer:
    """
    Core rename engine.
    
    Handles the generation of new filenames based on patterns and
    the execution of actual file rename operations.
    """

    def __init__(self) -> None:
        self._parser = PatternParser()
        self._validator = Validator()

    @property
    def parser(self) -> PatternParser:
        """Access the pattern parser."""
        return self._parser

    def prepare_renames(
        self,
        files: List[FileItem],
        pattern: str,
        text_values: List[str],
        date_value: Optional[str] = None,
        time_value: Optional[str] = None,
        start_number: int = 1,
    ) -> List[FileItem]:
        """
        Generate new filenames for all files based on the pattern.
        
        This is the PREVIEW step — no files are actually renamed.
        
        Args:
            files: List of FileItem objects to rename.
            pattern: The rename pattern string.
            text_values: Text values for {text} tokens.
            date_value: Formatted date string (already validated).
            time_value: Formatted time string (already validated).
            start_number: Starting number for {number} token.
            
        Returns:
            Updated list of FileItem objects with new_name set.
            
        Raises:
            ValueError: If the pattern is invalid or required values are missing.
        """
        # Parse the pattern
        self._parser.parse(pattern)

        # Track generated names to detect duplicates within the batch
        name_counts: Dict[str, int] = {}

        for i, file_item in enumerate(files):
            try:
                current_number = start_number + i
                file_item.index = current_number

                # Generate the new stem
                new_stem = self._parser.generate_name(
                    text_values=text_values,
                    date_value=date_value,
                    time_value=time_value,
                    number=current_number,
                )

                # Sanitize the stem
                new_stem = sanitize_filename(new_stem)

                # Handle duplicates within the batch
                full_name = f"{new_stem}{file_item.extension}"
                if full_name in name_counts:
                    name_counts[full_name] += 1
                    counter = name_counts[full_name]
                    new_stem = f"{new_stem}({counter})"
                else:
                    name_counts[full_name] = 0

                # Set the new name (extension preserved automatically)
                file_item.set_new_name(new_stem)
                file_item.status = FileStatus.PREVIEWED

            except Exception as e:
                file_item.status = FileStatus.ERROR
                file_item.error_message = str(e)

        return files

    def execute_renames(
        self,
        files: List[FileItem],
        progress_callback: Optional[Callable[[int, int, str], None]] = None,
    ) -> List[RenameResult]:
        """
        Execute the actual file rename operations.
        
        Files are renamed in-place (same directory). Moving to destination
        is handled by the Mover class.
        
        Args:
            files: List of FileItem objects with new_name already set.
            progress_callback: Optional callback(current, total, filename) for progress updates.
            
        Returns:
            List of RenameResult objects.
        """
        results: List[RenameResult] = []
        total = len(files)

        for i, file_item in enumerate(files):
            try:
                if file_item.status == FileStatus.ERROR:
                    results.append(RenameResult(file_item, False, file_item.error_message or "Previous error"))
                    continue

                if not file_item.new_name:
                    file_item.status = FileStatus.ERROR
                    file_item.error_message = "No new name generated"
                    results.append(RenameResult(file_item, False, "No new name generated"))
                    continue

                # Validate the new filename
                is_valid, error_msg = self._validator.validate_filename(file_item.new_name)
                if not is_valid:
                    file_item.status = FileStatus.ERROR
                    file_item.error_message = error_msg
                    results.append(RenameResult(file_item, False, error_msg))
                    continue

                original_path = file_item.original_path
                new_path = original_path.parent / file_item.new_name

                # Handle name collisions with existing files on disk
                if new_path.exists() and new_path != original_path:
                    from app.utils.helpers import generate_unique_path
                    new_path = generate_unique_path(new_path)
                    # Update the file item with the de-duped name
                    file_item.set_new_name(new_path.stem)

                # Perform the rename
                original_path.rename(new_path)

                # Update the file item's path to the new location
                file_item.original_path = new_path
                file_item.status = FileStatus.RENAMED

                results.append(RenameResult(file_item, True, "Renamed successfully"))

                if progress_callback:
                    progress_callback(i + 1, total, file_item.new_name)

            except PermissionError:
                file_item.status = FileStatus.ERROR
                file_item.error_message = "Permission denied"
                results.append(RenameResult(file_item, False, "Permission denied"))

            except FileNotFoundError:
                file_item.status = FileStatus.ERROR
                file_item.error_message = "File not found"
                results.append(RenameResult(file_item, False, "File not found"))

            except OSError as e:
                file_item.status = FileStatus.ERROR
                file_item.error_message = str(e)
                results.append(RenameResult(file_item, False, str(e)))

        return results
