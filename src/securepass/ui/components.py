"""Reusable UI components for SecurePass."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from securepass.ui.theme import COLORS, FONTS, ThemeManager  # noqa: F401 - re-exported for app.py


class PasswordDisplay(ttk.Frame):
    """A read-only password display with copy and clear actions."""

    def __init__(
        self,
        parent: tk.Widget,
        on_copy=None,
        on_clear=None,
        on_generate=None,
        **kwargs,
    ) -> None:
        super().__init__(parent, style="Card.TFrame", **kwargs)
        self._on_copy = on_copy
        self._on_clear = on_clear
        self._on_generate = on_generate
        self._password_var = tk.StringVar(value="")
        self._strength_var = tk.StringVar(value="")
        self._entropy_var = tk.StringVar(value="")

        self._build_ui()

    def _build_ui(self) -> None:
        self.configure(padding=20)

        # Password display field
        display_frame = ttk.Frame(self, style="Card.TFrame")
        display_frame.pack(fill="x", pady=(0, 16))

        self.password_entry = ttk.Entry(
            display_frame,
            textvariable=self._password_var,
            font=FONTS["mono"],
            state="readonly",
            justify="center",
        )
        self.password_entry.pack(side="left", fill="x", expand=True, padx=(0, 12))

        btn_frame = ttk.Frame(display_frame, style="Card.TFrame")
        btn_frame.pack(side="right")

        self.copy_btn = ttk.Button(
            btn_frame,
            text="Copy",
            style="Success.TButton",
            command=self._handle_copy,
            width=10,
        )
        self.copy_btn.pack(side="top", pady=(0, 6))

        self.clear_btn = ttk.Button(
            btn_frame,
            text="Clear",
            style="Danger.TButton",
            command=self._handle_clear,
            width=10,
        )
        self.clear_btn.pack(side="top")

        # Generate button (if provided)
        if self._on_generate:
            self.generate_btn = ttk.Button(
                self,
                text="Generate Password",
                style="TButton",
                command=self._handle_generate,
            )
            self.generate_btn.pack(pady=(0, 16))

        # Strength indicator
        strength_frame = ttk.Frame(self, style="Card.TFrame")
        strength_frame.pack(fill="x", pady=(0, 8))

        ttk.Label(
            strength_frame,
            text="Strength:",
            style="BodySmall.TLabel",
        ).pack(side="left")

        self.strength_label = ttk.Label(
            strength_frame,
            textvariable=self._strength_var,
            style="Accent.TLabel",
        )
        self.strength_label.pack(side="left", padx=(8, 0))

        # Entropy label
        self.entropy_label = ttk.Label(
            self,
            textvariable=self._entropy_var,
            style="BodySmall.TLabel",
        )
        self.entropy_label.pack(anchor="w", pady=(4, 0))

    def _handle_copy(self) -> None:
        if self._on_copy and self._password_var.get():
            self._on_copy(self._password_var.get())

    def _handle_clear(self) -> None:
        self._password_var.set("")
        self._strength_var.set("")
        self._entropy_var.set("")
        if self._on_clear:
            self._on_clear()

    def _handle_generate(self) -> None:
        if self._on_generate:
            self._on_generate()

    def set_password(self, password: str) -> None:
        """Set the displayed password."""
        self._password_var.set(password)

    def clear(self) -> None:
        """Clear the display."""
        self._password_var.set("")
        self._strength_var.set("")
        self._entropy_var.set("")

    def set_strength(self, text: str, color_key: str = "accent") -> None:
        """Set the strength indicator text and color."""
        self._strength_var.set(text)
        self.strength_label.configure(foreground=COLORS.get(color_key, COLORS["accent"]))

    def set_entropy(self, text: str) -> None:
        """Set the entropy display text."""
        self._entropy_var.set(text)

    def get_password(self) -> str:
        """Return the currently displayed password."""
        return self._password_var.get()


class CategoryCheckboxes(ttk.Frame):
    """Group of checkboxes for character category selection."""

    def __init__(self, parent: tk.Widget, **kwargs) -> None:
        super().__init__(parent, style="Card.TFrame", **kwargs)
        self.vars: dict[str, tk.BooleanVar] = {}

        self._build_ui()

    def _build_ui(self) -> None:
        self.configure(padding=16)

        ttk.Label(
            self,
            text="Character Categories",
            style="Subheading.TLabel",
        ).pack(anchor="w", pady=(0, 12))

        categories = [
            ("uppercase", "Uppercase (A-Z)"),
            ("lowercase", "Lowercase (a-z)"),
            ("digits", "Numbers (0-9)"),
            ("symbols", "Special Characters"),
        ]

        for key, label in categories:
            var = tk.BooleanVar(value=True)
            self.vars[key] = var
            cb = ttk.Checkbutton(
                self,
                text=label,
                variable=var,
            )
            cb.pack(anchor="w", pady=3)

        # Exclude ambiguous
        self.ambiguous_var = tk.BooleanVar(value=True)
        cb_amb = ttk.Checkbutton(
            self,
            text="Exclude ambiguous characters (i, l, 1, L, o, 0, O)",
            variable=self.ambiguous_var,
        )
        cb_amb.pack(anchor="w", pady=(10, 0))

    def get_values(self) -> dict[str, bool]:
        """Return the current checkbox values."""
        return {
            "require_uppercase": self.vars["uppercase"].get(),
            "require_lowercase": self.vars["lowercase"].get(),
            "require_digits": self.vars["digits"].get(),
            "require_symbols": self.vars["symbols"].get(),
            "exclude_ambiguous": self.ambiguous_var.get(),
        }

    def set_values(self, values: dict[str, bool]) -> None:
        """Set checkbox values from a dictionary."""
        self.vars["uppercase"].set(values.get("require_uppercase", True))
        self.vars["lowercase"].set(values.get("require_lowercase", True))
        self.vars["digits"].set(values.get("require_digits", True))
        self.vars["symbols"].set(values.get("require_symbols", True))
        self.ambiguous_var.set(values.get("exclude_ambiguous", True))


class LengthSlider(ttk.Frame):
    """Password length selector with slider and numeric input."""

    def __init__(
        self,
        parent: tk.Widget,
        min_value: int = 8,
        max_value: int = 64,
        default: int = 16,
        on_change=None,
        **kwargs,
    ) -> None:
        super().__init__(parent, style="Card.TFrame", **kwargs)
        self._min = min_value
        self._max = max_value
        self._on_change = on_change
        self._value_var = tk.IntVar(value=default)

        self._build_ui()

    def _build_ui(self) -> None:
        self.configure(padding=16)

        ttk.Label(
            self,
            text="Password Length",
            style="Subheading.TLabel",
        ).pack(anchor="w", pady=(0, 8))

        # Slider and value row
        row = ttk.Frame(self, style="Card.TFrame")
        row.pack(fill="x", pady=(0, 8))

        self.scale = ttk.Scale(
            row,
            from_=self._min,
            to=self._max,
            orient="horizontal",
            command=self._on_scale_change,
        )
        self.scale.set(self._value_var.get())
        self.scale.pack(side="left", fill="x", expand=True, padx=(0, 12))

        self.value_label = ttk.Label(
            row,
            textvariable=self._value_var,
            font=FONTS["mono"],
            width=4,
            anchor="e",
        )
        self.value_label.pack(side="right")

        # Direct input
        input_row = ttk.Frame(self, style="Card.TFrame")
        input_row.pack(fill="x")

        ttk.Label(
            input_row,
            text="Or enter value:",
            style="BodySmall.TLabel",
        ).pack(side="left", padx=(0, 8))

        self.entry_var = tk.StringVar(value=str(self._value_var.get()))
        self.entry = ttk.Entry(
            input_row,
            textvariable=self.entry_var,
            width=6,
        )
        self.entry.pack(side="left")
        self.entry.bind("<Return>", self._on_entry_change)
        self.entry.bind("<FocusOut>", self._on_entry_change)

    def _on_scale_change(self, value) -> None:
        try:
            ival = int(float(value))
            self._value_var.set(ival)
            self.entry_var.set(str(ival))
            if self._on_change:
                self._on_change(ival)
        except (ValueError, TypeError):
            pass

    def _on_entry_change(self, event=None) -> None:
        try:
            ival = int(self.entry_var.get())
            if self._min <= ival <= self._max:
                self._value_var.set(ival)
                self.scale.set(ival)
                if self._on_change:
                    self._on_change(ival)
            else:
                self.entry_var.set(str(self._value_var.get()))
        except ValueError:
            self.entry_var.set(str(self._value_var.get()))

    def get_value(self) -> int:
        """Return the current length value."""
        return self._value_var.get()

    def set_value(self, value: int) -> None:
        """Set the length value."""
        self._value_var.set(value)
        self.scale.set(value)
        self.entry_var.set(str(value))


class ExcludedCharsInput(ttk.Frame):
    """Input for custom excluded characters."""

    def __init__(self, parent: tk.Widget, **kwargs) -> None:
        super().__init__(parent, style="Card.TFrame", **kwargs)
        self._var = tk.StringVar(value="")

        self._build_ui()

    def _build_ui(self) -> None:
        self.configure(padding=16)

        ttk.Label(
            self,
            text="Custom Excluded Characters",
            style="Subheading.TLabel",
        ).pack(anchor="w", pady=(0, 8))

        ttk.Label(
            self,
            text="Characters to never include in generated passwords",
            style="BodySmall.TLabel",
        ).pack(anchor="w", pady=(0, 8))

        self.entry = ttk.Entry(
            self,
            textvariable=self._var,
            width=40,
        )
        self.entry.pack(fill="x")

    def get_value(self) -> str:
        """Return the excluded characters string."""
        return self._var.get()

    def set_value(self, value: str) -> None:
        """Set the excluded characters."""
        self._var.set(value)


class StatusBanner(ttk.Frame):
    """A status banner for success/error/info messages."""

    def __init__(self, parent: tk.Widget, **kwargs) -> None:
        super().__init__(parent, style="Card.TFrame", **kwargs)
        self._var = tk.StringVar(value="")
        self._color_var = tk.StringVar(value=COLORS["accent"])

        self._build_ui()

    def _build_ui(self) -> None:
        self.configure(padding=12)

        self.label = ttk.Label(
            self,
            textvariable=self._var,
            style="Body.TLabel",
        )
        self.label.pack(fill="x")

    def show(self, message: str, level: str = "info") -> None:
        """Show a status message.

        Args:
            message: The message to display.
            level: One of "info", "success", "warning", "error".
        """
        self._var.set(message)
        color_map = {
            "info": COLORS["accent"],
            "success": COLORS["success"],
            "warning": COLORS["warning"],
            "error": COLORS["error"],
        }
        self.label.configure(foreground=color_map.get(level, COLORS["accent"]))
        self.pack(fill="x", pady=(0, 12))

    def hide(self) -> None:
        """Hide the banner."""
        self._var.set("")
        self.pack_forget()


class NavigationSidebar(ttk.Frame):
    """Sidebar navigation with tab-style buttons."""

    def __init__(self, parent: tk.Widget, on_navigate=None, **kwargs) -> None:
        super().__init__(parent, style="Panel.TFrame", **kwargs)
        self._on_navigate = on_navigate
        self._buttons: dict[str, ttk.Button] = {}
        self._active = None

        self._build_ui()

    def _build_ui(self) -> None:
        self.configure(padding=0)

        # App title
        title_frame = ttk.Frame(self, style="Panel.TFrame")
        title_frame.pack(fill="x", padx=20, pady=24)

        ttk.Label(
            title_frame,
            text="SECUREPASS",
            style="Heading.TLabel",
        ).pack(anchor="w")
        ttk.Label(
            title_frame,
            text="Password Security",
            style="BodySmall.TLabel",
        ).pack(anchor="w", pady=(2, 0))

        ttk.Separator(self, orient="horizontal").pack(
            fill="x", padx=20, pady=20
        )

        # Navigation items
        nav_items = [
            ("dashboard", "Dashboard"),
            ("generator", "Password Generator"),
            ("passphrase", "Passphrase Generator"),
            ("analyzer", "Password Analyzer"),
            ("settings", "Settings"),
            ("about", "About SecurePass"),
        ]

        for key, label in nav_items:
            btn = ttk.Button(
                self,
                text=label,
                style="Secondary.TButton",
                command=lambda k=key: self._on_click(k),
            )
            btn.pack(fill="x", padx=20, pady=3)
            self._buttons[key] = btn

    def _on_click(self, key: str) -> None:
        self.set_active(key)
        if self._on_navigate:
            self._on_navigate(key)

    def set_active(self, key: str) -> None:
        """Mark a navigation item as active."""
        self._active = key
        for k, btn in self._buttons.items():
            if k == key:
                btn.configure(style="TButton")
            else:
                btn.configure(style="Secondary.TButton")
