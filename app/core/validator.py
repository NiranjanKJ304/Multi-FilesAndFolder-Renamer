"""
Input validation for Smart File Renamer.

Validates date, time, filename, and pattern inputs.
"""

import re
from datetime import datetime
from typing import Tuple, Optional

from app.utils.constants import (
    DATE_INPUT_FORMAT,
    INVALID_FILENAME_CHARS,
    MAX_FILENAME_LENGTH,
    ALL_TOKENS,
)


class Validator:
    """Validates user inputs for the rename pipeline."""

    # Regex for 24-hour time: HH:MM
    _TIME_24H_PATTERN = re.compile(r"^([01]\d|2[0-3]):([0-5]\d)$")

    # Regex for 12-hour time: HH:MM AM/PM or HH:MMAM/PM
    _TIME_12H_PATTERN = re.compile(
        r"^(0?\d|1[0-2]):([0-5]\d)\s*(AM|PM)$",
        re.IGNORECASE
    )

    # Date pattern: DD-MM-YYYY
    _DATE_PATTERN = re.compile(r"^(\d{2})-(\d{2})-(\d{4})$")

    @staticmethod
    def validate_date(date_str: str) -> Tuple[bool, str, Optional[str]]:
        """
        Validate a date string in DD-MM-YYYY format.
        
        Args:
            date_str: The date string to validate.
            
        Returns:
            Tuple of (is_valid, error_message, formatted_date).
            If valid, error_message is empty and formatted_date is the cleaned string.
        """
        date_str = date_str.strip()

        if not date_str:
            return False, "Date cannot be empty.", None

        if not Validator._DATE_PATTERN.match(date_str):
            return False, "Date must be in DD-MM-YYYY format (e.g., 20-06-2026).", None

        try:
            # Validate it's a real calendar date
            parsed = datetime.strptime(date_str, DATE_INPUT_FORMAT)
            return True, "", date_str
        except ValueError:
            return False, f"'{date_str}' is not a valid calendar date.", None

    @staticmethod
    def validate_time(time_str: str) -> Tuple[bool, str, Optional[str]]:
        """
        Validate a time string and return a normalized display format.
        
        Accepted formats:
            - HH:MM (24-hour): "07:00", "19:00", "00:00", "23:59"
            - HH:MM AM/PM (12-hour): "07:00 PM", "07:00PM", "12:00 AM"
            
        Args:
            time_str: The time string to validate.
            
        Returns:
            Tuple of (is_valid, error_message, formatted_time).
            The formatted_time uses dashes instead of colons for filename safety,
            e.g. "07-00PM", "19-00".
        """
        time_str = time_str.strip()

        if not time_str:
            return False, "Time cannot be empty.", None

        # Try 12-hour format first (with AM/PM)
        match_12h = Validator._TIME_12H_PATTERN.match(time_str)
        if match_12h:
            hour = int(match_12h.group(1))
            minute = int(match_12h.group(2))
            period = match_12h.group(3).upper()

            if hour < 1 or hour > 12:
                return False, f"Hour must be 1-12 for AM/PM format, got {hour}.", None

            # Format: HH-MMAM/PM (filename-safe)
            formatted = f"{hour:02d}-{minute:02d}{period}"
            return True, "", formatted

        # Try 24-hour format
        match_24h = Validator._TIME_24H_PATTERN.match(time_str)
        if match_24h:
            hour = int(match_24h.group(1))
            minute = int(match_24h.group(2))

            # Format: HH-MM (filename-safe)
            formatted = f"{hour:02d}-{minute:02d}"
            return True, "", formatted

        return (
            False,
            "Invalid time format. Use HH:MM (e.g., 19:00) or HH:MM AM/PM (e.g., 07:00 PM).",
            None,
        )

    @staticmethod
    def validate_pattern(pattern: str) -> Tuple[bool, str]:
        """
        Validate a rename pattern string.
        
        Args:
            pattern: The pattern to validate.
            
        Returns:
            Tuple of (is_valid, error_message).
        """
        pattern = pattern.strip()

        if not pattern:
            return False, "Rename pattern cannot be empty."

        # Check that it contains at least one valid token
        has_token = False
        for token in ALL_TOKENS:
            if token.lower() in pattern.lower():
                has_token = True
                break

        if not has_token:
            return (
                False,
                "Pattern must contain at least one token: {text}, {date}, {time}, or {number}",
            )

        # Check for unrecognized tokens (curly braces that aren't valid tokens)
        # Remove all known tokens, then check for remaining curly braces
        remaining = pattern.lower()
        for token in ALL_TOKENS:
            remaining = remaining.replace(token, "")

        if "{" in remaining or "}" in remaining:
            return False, "Pattern contains unrecognized tokens. Valid tokens: {text}, {date}, {time}, {number}"

        return True, ""

    @staticmethod
    def validate_filename(name: str) -> Tuple[bool, str]:
        """
        Validate a generated filename for OS compatibility.
        
        Args:
            name: The filename (without path) to validate.
            
        Returns:
            Tuple of (is_valid, error_message).
        """
        if not name or not name.strip():
            return False, "Filename cannot be empty."

        if len(name) > MAX_FILENAME_LENGTH:
            return False, f"Filename exceeds maximum length of {MAX_FILENAME_LENGTH} characters."

        invalid_found = [c for c in name if c in INVALID_FILENAME_CHARS]
        if invalid_found:
            chars = ", ".join(repr(c) for c in set(invalid_found))
            return False, f"Filename contains invalid characters: {chars}"

        # Windows reserved names
        reserved_names = {
            "CON", "PRN", "AUX", "NUL",
            "COM1", "COM2", "COM3", "COM4", "COM5", "COM6", "COM7", "COM8", "COM9",
            "LPT1", "LPT2", "LPT3", "LPT4", "LPT5", "LPT6", "LPT7", "LPT8", "LPT9",
        }
        stem = name.split(".")[0].upper()
        if stem in reserved_names:
            return False, f"'{stem}' is a reserved filename on Windows."

        return True, ""

    @staticmethod
    def validate_text_input(text: str) -> Tuple[bool, str]:
        """
        Validate a text input value for the {text} token.
        
        Args:
            text: The text value to validate.
            
        Returns:
            Tuple of (is_valid, error_message).
        """
        text = text.strip()

        if not text:
            return False, "Text value cannot be empty."

        # Check for invalid filename characters in the text
        invalid_found = [c for c in text if c in INVALID_FILENAME_CHARS]
        if invalid_found:
            chars = ", ".join(repr(c) for c in set(invalid_found))
            return False, f"Text contains characters not allowed in filenames: {chars}"

        return True, ""
