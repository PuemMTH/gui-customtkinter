"""Configuration management for the application"""
import json
from pathlib import Path
from typing import Any


class Config:
    """Application configuration manager"""

    def __init__(self, config_path: Path | None = None) -> None:
        """Initialize config manager

        Args:
            config_path: Path to config file. If None, uses default location.
        """
        if config_path is None:
            # Store config in user's home directory
            config_dir = Path.home() / ".gui-customtkinter"
            config_dir.mkdir(exist_ok=True)
            self.config_path = config_dir / "config.json"
        else:
            self.config_path = config_path

        # Default settings
        self.defaults: dict[str, Any] = {
            "font_size": 20,
            "always_on_top": True,
            "window_width": 800,
            "window_height": 600,
        }

        self.settings: dict[str, Any] = {}
        self.load()

    def load(self) -> None:
        """Load settings from config file"""
        if self.config_path.exists():
            try:
                with open(self.config_path, "r", encoding="utf-8") as f:
                    self.settings = json.load(f)
            except (json.JSONDecodeError, IOError) as e:
                print(f"Error loading config: {e}")
                self.settings = self.defaults.copy()
        else:
            self.settings = self.defaults.copy()

    def save(self) -> None:
        """Save settings to config file"""
        try:
            with open(self.config_path, "w", encoding="utf-8") as f:
                json.dump(self.settings, f, indent=2, ensure_ascii=False)
        except IOError as e:
            print(f"Error saving config: {e}")

    def get(self, key: str, default: Any = None) -> Any:
        """Get a setting value

        Args:
            key: Setting key
            default: Default value if key doesn't exist

        Returns:
            Setting value or default
        """
        return self.settings.get(key, default or self.defaults.get(key))

    def set(self, key: str, value: Any) -> None:
        """Set a setting value and save

        Args:
            key: Setting key
            value: Setting value
        """
        self.settings[key] = value
        self.save()

    def reset(self) -> None:
        """Reset all settings to defaults"""
        self.settings = self.defaults.copy()
        self.save()


# Global config instance
_config: Config | None = None


def get_config() -> Config:
    """Get global config instance"""
    global _config
    if _config is None:
        _config = Config()
    return _config
