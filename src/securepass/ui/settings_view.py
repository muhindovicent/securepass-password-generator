"""Settings view for SecurePass."""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk

from securepass.services.settings import AppSettings
from securepass.ui.components import StatusBanner


class SettingsView(ttk.Frame):
    """Application settings screen."""

    def __init__(
        self,
        parent: tk.Widget,
        settings_service,
        on_settings_changed=None,
        **kwargs,
    ) -> None:
        super().__init__(parent, style="TFrame", **kwargs)
        self._settings_service = settings_service
        self._on_settings_changed = on_settings_changed
        self._settings = settings_service.get_settings()

        self._build_ui()

    def _build_ui(self) -> None:
        self.configure(padding=24)

        # Defaults panel
        defaults = ttk.Frame(self, style="Card.TFrame")
        defaults.pack(fill="x", pady=(0, 24))
        defaults.configure(padding=20)

        ttk.Label(
            defaults,
            text="Default Generation Settings",
            style="Subheading.TLabel",
        ).pack(anchor="w", pady=(0, 16))

        # Default length
        row_len = ttk.Frame(defaults, style="Card.TFrame")
        row_len.pack(fill="x", pady=6)
        ttk.Label(
            row_len,
            text="Default Password Length:",
            style="Body.TLabel",
            width=28,
        ).pack(side="left")
        self.length_var = tk.IntVar(value=self._settings.default_length)
        ttk.Entry(
            row_len,
            textvariable=self.length_var,
            width=8,
        ).pack(side="left")

        # Default checkboxes
        self.upper_var = tk.BooleanVar(value=self._settings.default_uppercase)
        ttk.Checkbutton(
            defaults,
            text="Include uppercase by default",
            variable=self.upper_var,
        ).pack(anchor="w", pady=3)

        self.lower_var = tk.BooleanVar(value=self._settings.default_lowercase)
        ttk.Checkbutton(
            defaults,
            text="Include lowercase by default",
            variable=self.lower_var,
        ).pack(anchor="w", pady=3)

        self.digits_var = tk.BooleanVar(value=self._settings.default_digits)
        ttk.Checkbutton(
            defaults,
            text="Include digits by default",
            variable=self.digits_var,
        ).pack(anchor="w", pady=3)

        self.symbols_var = tk.BooleanVar(value=self._settings.default_symbols)
        ttk.Checkbutton(
            defaults,
            text="Include symbols by default",
            variable=self.symbols_var,
        ).pack(anchor="w", pady=3)

        self.ambiguous_var = tk.BooleanVar(
            value=self._settings.default_exclude_ambiguous
        )
        ttk.Checkbutton(
            defaults,
            text="Exclude ambiguous characters by default",
            variable=self.ambiguous_var,
        ).pack(anchor="w", pady=3)

        # Clipboard settings
        clipboard_frame = ttk.Frame(self, style="Card.TFrame")
        clipboard_frame.pack(fill="x", pady=(0, 24))
        clipboard_frame.configure(padding=20)

        ttk.Label(
            clipboard_frame,
            text="Clipboard Settings",
            style="Subheading.TLabel",
        ).pack(anchor="w", pady=(0, 16))

        self.clipboard_clear_var = tk.BooleanVar(
            value=self._settings.clipboard_clear_seconds > 0
        )
        ttk.Checkbutton(
            clipboard_frame,
            text="Clear clipboard automatically after copy",
            variable=self.clipboard_clear_var,
        ).pack(anchor="w", pady=3)

        row_delay = ttk.Frame(clipboard_frame, style="Card.TFrame")
        row_delay.pack(fill="x", pady=6)
        ttk.Label(
            row_delay,
            text="Clear after (seconds):",
            style="Body.TLabel",
            width=28,
        ).pack(side="left")
        self.delay_var = tk.IntVar(value=self._settings.clipboard_clear_seconds)
        ttk.Entry(
            row_delay,
            textvariable=self.delay_var,
            width=8,
        ).pack(side="left")
        ttk.Label(
            row_delay,
            text="(0 = disabled, best-effort only)",
            style="BodySmall.TLabel",
        ).pack(side="left", padx=(8, 0))

        # Theme
        theme_frame = ttk.Frame(self, style="Card.TFrame")
        theme_frame.pack(fill="x", pady=(0, 24))
        theme_frame.configure(padding=20)

        ttk.Label(
            theme_frame,
            text="Appearance",
            style="Subheading.TLabel",
        ).pack(anchor="w", pady=(0, 16))

        self.theme_var = tk.StringVar(value=self._settings.theme)
        ttk.Label(
            theme_frame,
            text="Theme:",
            style="Body.TLabel",
            width=12,
        ).pack(side="left", padx=(0, 12))
        ttk.Combobox(
            theme_frame,
            textvariable=self.theme_var,
            values=["dark", "light"],
            state="readonly",
            width=12,
        ).pack(side="left")

        # Actions
        actions = ttk.Frame(self, style="TFrame")
        actions.pack(fill="x", pady=24)

        ttk.Button(
            actions,
            text="Save Settings",
            style="TButton",
            command=self._save,
        ).pack(side="left", padx=(0, 12))

        ttk.Button(
            actions,
            text="Reset to Defaults",
            style="Danger.TButton",
            command=self._reset,
        ).pack(side="left")

        # Disclaimer
        ttk.Label(
            self,
            text="Generated passwords and analyzed values are never persisted. "
            "Only non-sensitive preferences are saved.",
            style="BodySmall.TLabel",
        ).pack(anchor="w", pady=(24, 0))

        self.status = StatusBanner(self)
        self.status.pack(fill="x", pady=(12, 0))

    def _save(self) -> None:
        """Save settings."""
        try:
            settings = AppSettings(
                default_length=self.length_var.get(),
                default_uppercase=self.upper_var.get(),
                default_lowercase=self.lower_var.get(),
                default_digits=self.digits_var.get(),
                default_symbols=self.symbols_var.get(),
                default_exclude_ambiguous=self.ambiguous_var.get(),
                default_excluded_chars=self._settings.default_excluded_chars,
                clipboard_clear_seconds=self.delay_var.get(),
                theme=self.theme_var.get(),
                window_width=self._settings.window_width,
                window_height=self._settings.window_height,
            )
            self._settings_service.save(settings)
            self._settings = settings
            if self._on_settings_changed:
                self._on_settings_changed(settings)
            self.status.show("Settings saved.", level="success")
        except Exception:  # noqa: BLE001
            self.status.show("Failed to save settings.", level="error")

    def _reset(self) -> None:
        """Reset settings to defaults."""
        if messagebox.askyesno(
            "Reset Settings",
            "Reset all settings to default values?",
        ):
            settings = self._settings_service.reset()
            self.length_var.set(settings.default_length)
            self.upper_var.set(settings.default_uppercase)
            self.lower_var.set(settings.default_lowercase)
            self.digits_var.set(settings.default_digits)
            self.symbols_var.set(settings.default_symbols)
            self.ambiguous_var.set(settings.default_exclude_ambiguous)
            self.clipboard_clear_var.set(settings.clipboard_clear_seconds > 0)
            self.delay_var.set(settings.clipboard_clear_seconds)
            self.theme_var.set(settings.theme)
            self.status.show("Settings reset to defaults.", level="success")
