"""
Application-wide constants for Smart File Renamer.
"""

# Application metadata
APP_NAME = "Smart File Renamer"
APP_VERSION = "1.0.0"
APP_WINDOW_SIZE = "1100x820"
APP_MIN_WIDTH = 900
APP_MIN_HEIGHT = 700

# Pattern tokens
TOKEN_TEXT = "{text}"
TOKEN_DATE = "{date}"
TOKEN_TIME = "{time}"
TOKEN_NUMBER = "{number}"

ALL_TOKENS = [TOKEN_TEXT, TOKEN_DATE, TOKEN_TIME, TOKEN_NUMBER]

# Token display labels for the UI buttons
TOKEN_LABELS = {
    TOKEN_TEXT: "Text",
    TOKEN_DATE: "Date",
    TOKEN_TIME: "Time",
    TOKEN_NUMBER: "Number",
}

# Date format
DATE_INPUT_FORMAT = "%d-%m-%Y"  # DD-MM-YYYY
DATE_DISPLAY_EXAMPLE = "20-06-2026"

# Time formats (accepted input patterns)
TIME_FORMAT_24H = "HH:MM"
TIME_FORMAT_12H = "HH:MM AM/PM"
TIME_DISPLAY_EXAMPLE = "07:00 PM or 19:00"

# Log settings
LOG_DIRECTORY = "logs"
LOG_CSV_HEADERS = [
    "original_name",
    "new_name",
    "timestamp",
    "source_path",
    "destination_path",
    "status",
]

# File dialog filter — show all file types
FILE_DIALOG_FILETYPES = [
    ("All Files", "*.*"),
    ("Images", "*.jpg *.jpeg *.png *.gif *.bmp *.webp *.tiff *.svg *.ico"),
    ("Videos", "*.mp4 *.mov *.avi *.mkv *.wmv *.flv *.webm"),
    ("Audio", "*.mp3 *.wav *.flac *.aac *.ogg *.wma *.m4a"),
    ("Documents", "*.pdf *.doc *.docx *.xls *.xlsx *.ppt *.pptx *.txt *.rtf *.csv"),
]

# Characters invalid in filenames on Windows
INVALID_FILENAME_CHARS = set('<>:"/\\|?*')

# Maximum filename length (Windows NTFS limit)
MAX_FILENAME_LENGTH = 255

# Progress update interval (ms) for UI updates during file operations
PROGRESS_UPDATE_INTERVAL_MS = 50
