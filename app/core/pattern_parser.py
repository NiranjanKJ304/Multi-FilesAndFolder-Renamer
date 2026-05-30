"""
Pattern parser — tokenizes rename patterns and generates filenames.

Supports tokens: {text}, {date}, {time}, {number}
Tokens can be mixed with arbitrary separator characters.

Example patterns:
    {text}_{number}          → myfile_1
    {text}*{date}*{time}     → myfile_20-06-2026_07-00PM
    {date}_{number}          → 20-06-2026_1
"""

import re
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
from enum import Enum

from app.utils.constants import TOKEN_TEXT, TOKEN_DATE, TOKEN_TIME, TOKEN_NUMBER, ALL_TOKENS


class TokenType(Enum):
    """Types of components in a parsed pattern."""
    TEXT = "text"
    DATE = "date"
    TIME = "time"
    NUMBER = "number"
    SEPARATOR = "separator"  # Literal characters between tokens


@dataclass
class PatternComponent:
    """A single component of a parsed rename pattern."""
    type: TokenType
    value: str  # For separators, this is the literal text; for tokens, it's the token string


class PatternParser:
    """
    Parses rename patterns containing token placeholders and generates filenames.
    
    The parser splits a pattern string into a sequence of tokens and literal
    separator characters, then substitutes values to produce output filenames.
    """

    # Regex to find all tokens in a pattern
    _TOKEN_PATTERN = re.compile(
        r"(\{text\}|\{date\}|\{time\}|\{number\})",
        re.IGNORECASE
    )

    # Map token strings to their types
    _TOKEN_MAP = {
        TOKEN_TEXT: TokenType.TEXT,
        TOKEN_DATE: TokenType.DATE,
        TOKEN_TIME: TokenType.TIME,
        TOKEN_NUMBER: TokenType.NUMBER,
    }

    def __init__(self) -> None:
        self._components: List[PatternComponent] = []
        self._raw_pattern: str = ""

    @property
    def components(self) -> List[PatternComponent]:
        """Get the parsed components."""
        return self._components

    @property
    def required_tokens(self) -> List[TokenType]:
        """Get the list of token types required by this pattern (no separators)."""
        return [c.type for c in self._components if c.type != TokenType.SEPARATOR]

    @property
    def needs_text_input(self) -> bool:
        """Check if the pattern requires text input."""
        return any(c.type == TokenType.TEXT for c in self._components)

    @property
    def needs_date_input(self) -> bool:
        """Check if the pattern requires date input."""
        return any(c.type == TokenType.DATE for c in self._components)

    @property
    def needs_time_input(self) -> bool:
        """Check if the pattern requires time input."""
        return any(c.type == TokenType.TIME for c in self._components)

    @property
    def needs_number(self) -> bool:
        """Check if the pattern uses auto-increment numbers."""
        return any(c.type == TokenType.NUMBER for c in self._components)

    @property
    def text_count(self) -> int:
        """Count how many {text} tokens are in the pattern."""
        return sum(1 for c in self._components if c.type == TokenType.TEXT)

    def parse(self, pattern: str) -> List[PatternComponent]:
        """
        Parse a pattern string into components.
        
        Args:
            pattern: The rename pattern string, e.g. "{text}_{date}*{time}"
            
        Returns:
            List of PatternComponent objects.
            
        Raises:
            ValueError: If the pattern contains no valid tokens.
        """
        self._raw_pattern = pattern.strip()
        self._components = []

        if not self._raw_pattern:
            raise ValueError("Pattern cannot be empty.")

        # Split the pattern by tokens, keeping the tokens
        parts = self._TOKEN_PATTERN.split(self._raw_pattern)

        has_token = False
        for part in parts:
            if not part:
                continue

            lower_part = part.lower()
            if lower_part in self._TOKEN_MAP:
                token_type = self._TOKEN_MAP[lower_part]
                self._components.append(PatternComponent(type=token_type, value=part))
                has_token = True
            else:
                # This is a separator / literal text between tokens
                self._components.append(
                    PatternComponent(type=TokenType.SEPARATOR, value=part)
                )

        if not has_token:
            raise ValueError(
                "Pattern must contain at least one token: "
                "{text}, {date}, {time}, or {number}"
            )

        return self._components

    def generate_name(
        self,
        text_values: List[str],
        date_value: Optional[str],
        time_value: Optional[str],
        number: int,
    ) -> str:
        """
        Generate a filename stem from the parsed pattern and provided values.
        
        Args:
            text_values: List of text values for each {text} token (in order).
            date_value: The date string (pre-validated, e.g. "20-06-2026").
            time_value: The formatted time string (e.g. "07-00PM").
            number: The auto-increment number for {number} token.
            
        Returns:
            The generated filename stem (WITHOUT extension).
            
        Raises:
            ValueError: If required values are missing.
        """
        if not self._components:
            raise ValueError("No pattern has been parsed. Call parse() first.")

        text_index = 0
        parts: List[str] = []

        for component in self._components:
            if component.type == TokenType.SEPARATOR:
                parts.append(component.value)

            elif component.type == TokenType.TEXT:
                if text_index >= len(text_values) or not text_values[text_index].strip():
                    raise ValueError(f"Text value #{text_index + 1} is required but empty.")
                parts.append(text_values[text_index].strip())
                text_index += 1

            elif component.type == TokenType.DATE:
                if not date_value:
                    raise ValueError("Date value is required but not provided.")
                parts.append(date_value)

            elif component.type == TokenType.TIME:
                if not time_value:
                    raise ValueError("Time value is required but not provided.")
                parts.append(time_value)

            elif component.type == TokenType.NUMBER:
                parts.append(str(number))

        return "".join(parts)

    def get_input_requirements(self) -> Dict[str, any]:
        """
        Get a summary of what user inputs are needed for this pattern.
        
        Returns:
            Dictionary with keys: 'text_count', 'needs_date', 'needs_time', 'needs_number'
        """
        return {
            "text_count": self.text_count,
            "needs_date": self.needs_date_input,
            "needs_time": self.needs_time_input,
            "needs_number": self.needs_number,
        }

    def __repr__(self) -> str:
        return f"PatternParser(pattern='{self._raw_pattern}', components={len(self._components)})"
