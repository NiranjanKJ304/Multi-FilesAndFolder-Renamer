"""
UI Styles — color palette, fonts, and theme constants for the dark theme.
"""


class Colors:
    """Dark theme color palette."""
    
    # Backgrounds
    BG_PRIMARY = "#0f0f1a"       # Deepest background
    BG_SECONDARY = "#1a1a2e"     # Card / panel background
    BG_TERTIARY = "#16213e"      # Elevated surface
    BG_INPUT = "#1e2a45"         # Input field background
    BG_HOVER = "#243352"         # Hover state
    
    # Accent colors
    ACCENT_PRIMARY = "#6c5ce7"   # Purple accent (main actions)
    ACCENT_HOVER = "#7f71ed"     # Purple hover
    ACCENT_PRESSED = "#5a4bd1"   # Purple pressed
    ACCENT_SECONDARY = "#00cec9" # Teal accent (secondary)
    ACCENT_WARM = "#e17055"      # Warm coral accent
    
    # Functional colors
    SUCCESS = "#00b894"          # Green for success states
    SUCCESS_DARK = "#00a381"     # Darker green
    WARNING = "#fdcb6e"          # Yellow warning
    ERROR = "#e74c3c"            # Red for errors
    ERROR_DARK = "#c0392b"       # Darker red
    INFO = "#74b9ff"             # Light blue info
    
    # Text colors
    TEXT_PRIMARY = "#eaeaea"     # Primary text (headings, labels)
    TEXT_SECONDARY = "#a0a0b8"   # Secondary text (descriptions)
    TEXT_MUTED = "#6c6c80"       # Muted text (placeholders)
    TEXT_ACCENT = "#b8b0f0"      # Accented text
    
    # Borders
    BORDER = "#2a2a42"           # Default border
    BORDER_FOCUS = "#6c5ce7"     # Focus border
    BORDER_SUBTLE = "#222238"    # Subtle separator
    
    # Special
    DROP_ZONE_BG = "#141428"     # Drag & drop area
    DROP_ZONE_ACTIVE = "#1e1e3a" # Active drag over
    TABLE_ROW_ALT = "#151528"    # Alternating table row
    TABLE_ROW_HOVER = "#1e1e3a"  # Table row hover
    
    # Gradient endpoints (for reference)
    GRADIENT_START = "#6c5ce7"
    GRADIENT_END = "#00cec9"
    
    # Progress bar
    PROGRESS_BG = "#1a1a2e"
    PROGRESS_FILL = "#6c5ce7"


class Fonts:
    """Font configurations."""
    
    # Font family with fallbacks
    FAMILY = "Segoe UI"
    FAMILY_MONO = "Consolas"
    
    # Sizes
    SIZE_TITLE = 22
    SIZE_HEADING = 16
    SIZE_SUBHEADING = 14
    SIZE_BODY = 13
    SIZE_SMALL = 11
    SIZE_TINY = 10
    
    # Presets (family, size, weight)
    TITLE = (FAMILY, SIZE_TITLE, "bold")
    HEADING = (FAMILY, SIZE_HEADING, "bold")
    SUBHEADING = (FAMILY, SIZE_SUBHEADING, "bold")
    BODY = (FAMILY, SIZE_BODY, "normal")
    BODY_BOLD = (FAMILY, SIZE_BODY, "bold")
    SMALL = (FAMILY, SIZE_SMALL, "normal")
    SMALL_BOLD = (FAMILY, SIZE_SMALL, "bold")
    TINY = (FAMILY, SIZE_TINY, "normal")
    MONO = (FAMILY_MONO, SIZE_BODY, "normal")
    MONO_SMALL = (FAMILY_MONO, SIZE_SMALL, "normal")


class Dimensions:
    """UI dimension constants."""
    
    # Corner radius
    RADIUS_LARGE = 16
    RADIUS_MEDIUM = 12
    RADIUS_SMALL = 8
    RADIUS_TINY = 6
    
    # Padding
    PAD_LARGE = 24
    PAD_MEDIUM = 16
    PAD_SMALL = 10
    PAD_TINY = 6
    
    # Widget heights
    BUTTON_HEIGHT = 40
    INPUT_HEIGHT = 38
    TOKEN_BUTTON_HEIGHT = 32
    
    # Border width
    BORDER_WIDTH = 1
    BORDER_WIDTH_FOCUS = 2
    
    # Drop zone
    DROP_ZONE_HEIGHT = 140
    
    # Preview table
    PREVIEW_ROW_HEIGHT = 32
    PREVIEW_MAX_ROWS = 15


class Strings:
    """UI string constants."""
    
    DROP_ZONE_TEXT = "Drag & Drop Files Here"
    DROP_ZONE_SUBTEXT = "or use the buttons below"
    SELECT_FILES = "📁  Select Files"
    SELECT_FOLDER = "📂  Select Folder"
    BROWSE_DESTINATION = "📂  Browse"
    PREVIEW_BUTTON = "👁  Preview"
    RENAME_BUTTON = "🚀  Rename & Move"
    CLEAR_BUTTON = "✕  Clear All"
    
    PATTERN_PLACEHOLDER = "Enter pattern e.g. {text}_{number}"
    DATE_PLACEHOLDER = "DD-MM-YYYY"
    TIME_PLACEHOLDER = "HH:MM AM/PM"
    TEXT_PLACEHOLDER = "Enter text value"
    DEST_PLACEHOLDER = "Select destination folder..."
    
    NO_FILES = "No files selected"
    READY = "Ready"
    PROCESSING = "Processing..."
    COMPLETE = "Complete!"
