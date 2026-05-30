"""
Utility helper functions for Smart File Renamer.
"""

import os
from pathlib import Path
from typing import List

from app.utils.constants import INVALID_FILENAME_CHARS, MAX_FILENAME_LENGTH


def get_files_from_directory(directory: Path, recursive: bool = False) -> List[Path]:
    """
    Get all files from a directory.
    
    Args:
        directory: Path to the directory to scan.
        recursive: If True, scan subdirectories as well.
        
    Returns:
        List of file paths (excludes directories and hidden files).
    """
    files: List[Path] = []
    if not directory.is_dir():
        return files

    if recursive:
        for item in directory.rglob("*"):
            if item.is_file() and not item.name.startswith("."):
                files.append(item)
    else:
        for item in directory.iterdir():
            if item.is_file() and not item.name.startswith("."):
                files.append(item)

    return sorted(files, key=lambda p: p.name.lower())


def sanitize_filename(name: str) -> str:
    """
    Remove invalid characters from a filename.
    
    Args:
        name: The filename to sanitize.
        
    Returns:
        Sanitized filename with invalid characters replaced by underscores.
    """
    sanitized = ""
    for char in name:
        if char in INVALID_FILENAME_CHARS:
            sanitized += "_"
        else:
            sanitized += char

    # Truncate if too long
    if len(sanitized) > MAX_FILENAME_LENGTH:
        sanitized = sanitized[:MAX_FILENAME_LENGTH]

    # Remove leading/trailing whitespace and dots
    sanitized = sanitized.strip().strip(".")

    return sanitized if sanitized else "unnamed"


def generate_unique_path(filepath: Path) -> Path:
    """
    Generate a unique file path by appending (1), (2), etc. if the file exists.
    
    Args:
        filepath: The desired file path.
        
    Returns:
        A unique file path that doesn't conflict with existing files.
    """
    if not filepath.exists():
        return filepath

    stem = filepath.stem
    suffix = filepath.suffix
    parent = filepath.parent
    counter = 1

    while True:
        new_name = f"{stem}({counter}){suffix}"
        new_path = parent / new_name
        if not new_path.exists():
            return new_path
        counter += 1


def format_file_size(size_bytes: int) -> str:
    """
    Format file size in human-readable format.
    
    Args:
        size_bytes: Size in bytes.
        
    Returns:
        Formatted string like "1.5 MB".
    """
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    elif size_bytes < 1024 * 1024 * 1024:
        return f"{size_bytes / (1024 * 1024):.1f} MB"
    else:
        return f"{size_bytes / (1024 * 1024 * 1024):.2f} GB"


def ensure_directory_exists(directory: Path) -> bool:
    """
    Ensure a directory exists, creating it if necessary.
    
    Args:
        directory: Path to the directory.
        
    Returns:
        True if the directory exists or was created successfully.
    """
    try:
        directory.mkdir(parents=True, exist_ok=True)
        return True
    except (PermissionError, OSError):
        return False


def is_valid_path(path_str: str) -> bool:
    """
    Check if a path string is valid and accessible.
    
    Args:
        path_str: The path string to validate.
        
    Returns:
        True if the path is valid.
    """
    try:
        path = Path(path_str)
        # Check if the parent directory exists (for files that don't exist yet)
        return path.parent.exists() or path.exists()
    except (ValueError, OSError):
        return False
