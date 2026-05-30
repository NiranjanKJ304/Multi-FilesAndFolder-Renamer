"""
File mover — moves renamed files to the destination folder.

Handles duplicate file protection with (1), (2), etc. suffixes.
Uses shutil.move for cross-drive compatibility.
"""

import shutil
from pathlib import Path
from typing import List, Optional, Callable

from app.models.file_item import FileItem, FileStatus
from app.utils.helpers import generate_unique_path, ensure_directory_exists


class MoveResult:
    """Result of a move operation for a single file."""

    def __init__(self, file_item: FileItem, success: bool, message: str = "") -> None:
        self.file_item = file_item
        self.success = success
        self.message = message


class FileMover:
    """
    Moves files to a destination directory with duplicate protection.
    
    If a file with the same name already exists in the destination,
    a counter suffix is appended: name(1).ext, name(2).ext, etc.
    """

    def move_files(
        self,
        files: List[FileItem],
        destination: Path,
        progress_callback: Optional[Callable[[int, int, str], None]] = None,
    ) -> List[MoveResult]:
        """
        Move all files to the destination directory.
        
        Args:
            files: List of FileItem objects (should already be renamed).
            destination: Destination directory path.
            progress_callback: Optional callback(current, total, filename) for progress.
            
        Returns:
            List of MoveResult objects.
        """
        results: List[MoveResult] = []
        total = len(files)

        # Ensure destination directory exists
        if not ensure_directory_exists(destination):
            for file_item in files:
                file_item.status = FileStatus.ERROR
                file_item.error_message = f"Cannot create destination directory: {destination}"
                results.append(MoveResult(file_item, False, file_item.error_message))
            return results

        for i, file_item in enumerate(files):
            try:
                # Skip files that had errors during renaming
                if file_item.status == FileStatus.ERROR:
                    results.append(
                        MoveResult(file_item, False, file_item.error_message or "Previous error")
                    )
                    continue

                source_path = file_item.original_path  # After rename, this is the renamed path

                if not source_path.exists():
                    file_item.status = FileStatus.ERROR
                    file_item.error_message = "Source file not found"
                    results.append(MoveResult(file_item, False, "Source file not found"))
                    continue

                # Determine destination filepath
                dest_filepath = destination / source_path.name

                # Handle duplicates in destination
                dest_filepath = generate_unique_path(dest_filepath)

                # Update file item with final name (may have been de-duped)
                if dest_filepath.stem != file_item.new_stem:
                    file_item.set_new_name(dest_filepath.stem)

                # Move the file (works across drives)
                shutil.move(str(source_path), str(dest_filepath))

                file_item.destination_path = destination
                file_item.status = FileStatus.MOVED
                results.append(MoveResult(file_item, True, f"Moved to {dest_filepath}"))

                if progress_callback:
                    progress_callback(i + 1, total, file_item.new_name or source_path.name)

            except PermissionError:
                file_item.status = FileStatus.ERROR
                file_item.error_message = "Permission denied"
                results.append(MoveResult(file_item, False, "Permission denied"))

            except shutil.Error as e:
                file_item.status = FileStatus.ERROR
                file_item.error_message = str(e)
                results.append(MoveResult(file_item, False, str(e)))

            except OSError as e:
                file_item.status = FileStatus.ERROR
                file_item.error_message = str(e)
                results.append(MoveResult(file_item, False, str(e)))

        return results
