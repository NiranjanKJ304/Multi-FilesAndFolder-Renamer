"""
Logging system — records rename operations to CSV files.

Each rename session creates a new timestamped log file in the logs/ directory.
"""

import csv
from datetime import datetime
from pathlib import Path
from typing import List

from app.models.file_item import FileItem
from app.utils.constants import LOG_DIRECTORY, LOG_CSV_HEADERS
from app.utils.helpers import ensure_directory_exists


class RenameLogger:
    """
    Logs rename operations to CSV files.
    
    Each session creates a new log file named with the current timestamp.
    Logs are stored in the LOG_DIRECTORY relative to the application root.
    """

    def __init__(self, base_dir: Path = None) -> None:
        """
        Initialize the logger.
        
        Args:
            base_dir: Base directory for the application. Defaults to current working directory.
        """
        if base_dir is None:
            base_dir = Path.cwd()
        self._log_dir = base_dir / LOG_DIRECTORY
        self._current_log_file: Path | None = None

    @property
    def log_directory(self) -> Path:
        """Get the log directory path."""
        return self._log_dir

    @property
    def current_log_file(self) -> Path | None:
        """Get the path of the current log file."""
        return self._current_log_file

    def _create_log_file(self) -> Path:
        """
        Create a new log file with a timestamp-based name.
        
        Returns:
            Path to the created log file.
        """
        ensure_directory_exists(self._log_dir)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_file = self._log_dir / f"rename_log_{timestamp}.csv"

        # Write CSV header
        with open(log_file, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(LOG_CSV_HEADERS)

        self._current_log_file = log_file
        return log_file

    def log_operation(
        self,
        files: List[FileItem],
        source_dir: str = "",
    ) -> Path:
        """
        Log a batch rename operation.
        
        Args:
            files: List of FileItem objects after rename/move.
            source_dir: The source directory path (for logging).
            
        Returns:
            Path to the log file.
        """
        log_file = self._create_log_file()
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        with open(log_file, "a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            for file_item in files:
                writer.writerow([
                    file_item.original_name,
                    file_item.display_new_name,
                    timestamp,
                    source_dir,
                    str(file_item.destination_path or ""),
                    file_item.status.value,
                ])

        return log_file

    def get_all_logs(self) -> List[Path]:
        """
        Get all log files sorted by date (newest first).
        
        Returns:
            List of log file paths.
        """
        if not self._log_dir.exists():
            return []
        return sorted(
            self._log_dir.glob("rename_log_*.csv"),
            key=lambda p: p.stat().st_mtime,
            reverse=True,
        )
