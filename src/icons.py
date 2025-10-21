"""Icon helper module for loading Material Icons"""
from pathlib import Path
import customtkinter as ctk

# Get the project root directory
PROJECT_ROOT: Path = Path(__file__).parent.parent
FONT_PATH: Path = PROJECT_ROOT / "assets" / "fonts" / "MaterialIcons-Regular.ttf"

# Material Icons Unicode mapping
ICONS: dict[str, str] = {
    "menu": "\ue5d2",  # menu icon (hamburger)
    "close": "\ue5cd",  # close icon (X)
    "home": "\ue88a",  # home icon
    "settings": "\ue8b8",  # settings icon
    "info": "\ue88e",  # info icon
    "pin": "\ue8cd",  # push pin icon (for always on top)
    "pin_off": "\ue8ce",  # pin off icon
}


def load_icon_font(size: int = 20) -> ctk.CTkFont:
    """Load Material Icons font with specified size"""
    if not FONT_PATH.exists():
        raise FileNotFoundError(f"Font file not found at {FONT_PATH}")

    return ctk.CTkFont(family=str(FONT_PATH), size=size)


def get_icon(icon_name: str) -> str:
    """Get icon unicode character by name"""
    return ICONS.get(icon_name, "?")
