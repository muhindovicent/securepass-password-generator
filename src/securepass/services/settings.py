"""Settings service for SecurePass.

Persists only non-sensitive application preferences (default length,
character selections, clipboard clearing preference, appearance).
Never persists generated passwords or analyzed password values.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any


@dataclass
class AppSettings:
    """Application preferences (non-sensitive only).

    Attributes:
        default_length: Default password length.
        default_uppercase: Default include uppercase.
        default_lowercase: Default include lowercase.
        default_digits: Default include digits.
        default_symbols: Default include symbols.
        default_exclude_ambiguous: Default exclude ambiguous characters.
        default_excluded_chars: Default excluded characters.
        clipboard_clear_seconds: Seconds before clearing clipboard (0 = disabled).
        theme: UI theme name ("dark" or "light").
        window_width: Last window width.
        window_height: Last window height.
    """

    default_length: int = 16
    default_uppercase: bool = True
    default_lowercase: bool = True
    default_digits: bool = True
    default_symbols: bool = True
    default_exclude_ambiguous: bool = True
    default_excluded_chars: str = ""
    clipboard_clear_seconds: int = 30
    theme: str = "dark"
    window_width: int = 1000
    window_height: int = 700

    def to_dict(self) -> dict[str, Any]:
        """Serialize settings to a dictionary."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "AppSettings":
        """Deserialize settings from a dictionary, ignoring unknown keys."""
        valid_fields = {f.name for f in cls.__dataclass_fields__.values()}
        filtered = {k: v for k, v in data.items() if k in valid_fields}
        return cls(**filtered)


class SettingsService:
    """Service for loading and saving application settings.

    Settings are stored as JSON in a user config directory. No secrets
    or passwords are ever persisted.
    """

    def __init__(self, settings_path: str | Path | None = None) -> None:
        """Initialize the settings service.

        Args:
            settings_path: Optional custom path for the settings file.
                           Defaults to the OS config directory.
        """
        if settings_path is None:
            config_dir = Path.home() / ".securepass"
            config_dir.mkdir(parents=True, exist_ok=True)
            self._settings_path = config_dir / "settings.json"
        else:
            self._settings_path = Path(settings_path)
        self._settings = AppSettings()
        self._loaded = False

    def load(self) -> AppSettings:
        """Load settings from disk, returning defaults if unavailable."""
        try:
            if self._settings_path.is_file():
                with self._settings_path.open("r", encoding="utf-8") as f:
                    data = json.load(f)
                self._settings = AppSettings.from_dict(data)
                self._loaded = True
        except (json.JSONDecodeError, OSError, TypeError):
            # Corrupted or unreadable settings: fall back to defaults
            self._settings = AppSettings()
            self._loaded = False
        return self._settings

    def save(self, settings: AppSettings) -> bool:
        """Save settings to disk.

        Args:
            settings: The settings to persist.

        Returns:
            True if saved successfully.
        """
        try:
            self._settings_path.parent.mkdir(parents=True, exist_ok=True)
            with self._settings_path.open("w", encoding="utf-8") as f:
                json.dump(settings.to_dict(), f, indent=2)
            self._settings = settings
            self._loaded = True
            return True
        except OSError:
            return False

    def get_settings(self) -> AppSettings:
        """Return current settings, loading from disk if needed."""
        if not self._loaded:
            self.load()
        return self._settings

    def reset(self) -> AppSettings:
        """Reset settings to defaults and persist."""
        self._settings = AppSettings()
        self.save(self._settings)
        return self._settings

    @property
    def settings_path(self) -> Path:
        """Return the path to the settings file."""
        return self._settings_path

    @property
    def contains_secrets(self) -> bool:
        """Always False: settings never contain secrets or passwords."""
        return False
