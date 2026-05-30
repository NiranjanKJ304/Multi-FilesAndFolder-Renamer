"""
FileItem model — represents a single file in the rename pipeline.
"""

from dataclasses import dataclass, field
from pathlib import Path
from enum import Enum
from typing import Optional


class FileStatus(Enum):
    """Status of a file in the rename pipeline."""
    PENDING = "pending"
    PREVIEWED = "previewed"
    RENAMED = "renamed"
    MOVED = "moved"
    ERROR = "error"


@dataclass
class FileItem:
    """
    Represents a file to be renamed and moved.
    
    The extension is extracted once from the original path and
    is NEVER modified — only the stem (filename without extension)
    is changed during renaming.
    """
    original_path: Path
    original_name: str = field(init=False)
    stem: str = field(init=False)
    extension: str = field(init=False)  # Includes the dot, e.g. ".mov"
    new_name: Optional[str] = None
    new_stem: Optional[str] = None
    destination_path: Optional[Path] = None
    status: FileStatus = FileStatus.PENDING
    error_message: Optional[str] = None
    index: int = 0  # Position in the batch (for {number} token)

    def __post_init__(self) -> None:
        """Extract original filename components from the path."""
        self.original_name = self.original_path.name
        self.stem = self.original_path.stem
        # Preserve the EXACT original extension — this is critical
        self.extension = self.original_path.suffix

    @property
    def display_new_name(self) -> str:
        """Get the new filename for display (stem + original extension)."""
        if self.new_stem is not None:
            return f"{self.new_stem}{self.extension}"
        return self.original_name

    def set_new_name(self, new_stem: str) -> None:
        """
        Set the new filename stem. Extension is always preserved from original.
        
        Args:
            new_stem: The new filename WITHOUT extension.
        """
        self.new_stem = new_stem
        self.new_name = f"{new_stem}{self.extension}"

    def get_destination_filepath(self) -> Optional[Path]:
        """Get the full destination path including the new filename."""
        if self.destination_path and self.new_name:
            return self.destination_path / self.new_name
        return None

    def __repr__(self) -> str:
        return (
            f"FileItem(original='{self.original_name}', "
            f"new='{self.display_new_name}', "
            f"status={self.status.value})"
        )
