"""UI theme for SecurePass.

Dark, professional cybersecurity-inspired design with deep navy/charcoal
backgrounds and restrained blue/cyan accents.
"""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

# Color palette - deep navy / charcoal cybersecurity theme
COLORS = {
    "background": "#0f172a",      # Deep navy background
    "surface": "#1e293b",         # Card surface
    "surface_light": "#334155",   # Lighter surface for inputs
    "border": "#475569",          # Subtle borders
    "text": "#f8fafc",            # Primary text (near white)
    "text_secondary": "#94a3b8",  # Secondary text (muted slate)
    "accent": "#38bdf8",          # Sky blue accent
    "accent_hover": "#0ea5e9",    # Hover state
    "success": "#22c55e",         # Green
    "warning": "#f59e0b",         # Amber
    "error": "#ef4444",           # Red
    "info": "#38bdf8",            # Cyan/info
    "weak": "#ef4444",            # Red for weak
    "moderate": "#f59e0b",        # Amber for moderate
    "strong": "#22c55e",          # Green for strong
    "very_strong": "#10b981",     # Emerald for very strong
}

FONTS = {
    "heading": ("Segoe UI", 16, "bold"),
    "subheading": ("Segoe UI", 12, "bold"),
    "body": ("Segoe UI", 10),
    "body_small": ("Segoe UI", 9),
    "mono": ("Consolas", 11),
    "mono_small": ("Consolas", 9),
    "button": ("Segoe UI", 10, "bold"),
    "nav": ("Segoe UI", 10),
}


class ThemeManager:
    """Manages ttk styles and theme application for SecurePass."""

    def __init__(self, root: tk.Tk) -> None:
        """Initialize the theme manager.

        Args:
            root: The root Tkinter window.
        """
        self.root = root
        self.style = ttk.Style(root)
        self._apply_theme("dark")

    def _apply_theme(self, theme_name: str) -> None:
        """Apply the dark professional theme to all ttk widgets."""
        style = self.style

        # Use clam base for better color control
        style.theme_use("clam")

        bg = COLORS["background"]
        surface = COLORS["surface"]
        surface_light = COLORS["surface_light"]
        border = COLORS["border"]
        text = COLORS["text"]
        text_secondary = COLORS["text_secondary"]
        accent = COLORS["accent"]
        accent_hover = COLORS["accent_hover"]

        # Root window
        self.root.configure(bg=bg)

        # Frame styles
        style.configure("TFrame", background=bg, borderwidth=0)
        style.configure(
            "Card.TFrame",
            background=surface,
            borderwidth=1,
            relief="solid",
        )
        style.configure(
            "Panel.TFrame",
            background=surface,
            borderwidth=0,
        )

        # Label styles
        style.configure("TLabel", background=bg, foreground=text, font=FONTS["body"])
        style.configure(
            "Heading.TLabel",
            background=bg,
            foreground=text,
            font=FONTS["heading"],
        )
        style.configure(
            "Subheading.TLabel",
            background=bg,
            foreground=text,
            font=FONTS["subheading"],
        )
        style.configure(
            "Body.TLabel",
            background=surface,
            foreground=text,
            font=FONTS["body"],
        )
        style.configure(
            "BodySmall.TLabel",
            background=surface,
            foreground=text_secondary,
            font=FONTS["body_small"],
        )
        style.configure(
            "Muted.TLabel",
            background=bg,
            foreground=text_secondary,
            font=FONTS["body_small"],
        )
        style.configure(
            "Accent.TLabel",
            background=bg,
            foreground=accent,
            font=FONTS["body"],
        )

        # Button styles
        style.configure(
            "TButton",
            background=accent,
            foreground=bg,
            font=FONTS["button"],
            borderwidth=0,
            focuscolor=accent,
            padding=(16, 8),
        )
        style.map(
            "TButton",
            background=[("active", accent_hover), ("pressed", accent_hover)],
            foreground=[("active", bg), ("pressed", bg)],
        )

        style.configure(
            "Secondary.TButton",
            background=surface_light,
            foreground=text,
            font=FONTS["button"],
            borderwidth=1,
            relief="solid",
            focuscolor=border,
            padding=(16, 8),
        )
        style.map(
            "Secondary.TButton",
            background=[("active", border), ("pressed", border)],
        )

        style.configure(
            "Danger.TButton",
            background=COLORS["error"],
            foreground=text,
            font=FONTS["button"],
            borderwidth=0,
            focuscolor=COLORS["error"],
            padding=(16, 8),
        )
        style.map(
            "Danger.TButton",
            background=[("active", "#dc2626"), ("pressed", "#dc2626")],
        )

        style.configure(
            "Success.TButton",
            background=COLORS["success"],
            foreground=bg,
            font=FONTS["button"],
            borderwidth=0,
            focuscolor=COLORS["success"],
            padding=(16, 8),
        )

        # Entry styles
        style.configure(
            "TEntry",
            fieldbackground=surface_light,
            foreground=text,
            bordercolor=border,
            lightcolor=border,
            darkcolor=border,
            insertcolor=accent,
            font=FONTS["body"],
            padding=8,
        )
        style.map(
            "TEntry",
            bordercolor=[("focus", accent)],
            lightcolor=[("focus", accent)],
            darkcolor=[("focus", accent)],
        )

        # Checkbutton styles
        style.configure(
            "TCheckbutton",
            background=bg,
            foreground=text,
            font=FONTS["body"],
            focuscolor=accent,
        )
        style.map(
            "TCheckbutton",
            background=[("active", bg)],
            foreground=[("active", text)],
        )

        # Scale (slider) styles
        style.configure(
            "TScale",
            background=bg,
            troughcolor=surface_light,
            bordercolor=border,
            lightcolor=accent,
            darkcolor=accent,
        )

        # Labelframe styles
        style.configure(
            "TLabelframe",
            background=surface,
            foreground=text,
            bordercolor=border,
            borderwidth=1,
            font=FONTS["subheading"],
        )
        style.configure(
            "TLabelframe.Label",
            background=surface,
            foreground=accent,
            font=FONTS["subheading"],
        )

        # Notebook (sidebar) styles
        style.configure(
            "TNotebook",
            background=surface,
            borderwidth=0,
        )
        style.configure(
            "TNotebook.Tab",
            background=surface_light,
            foreground=text_secondary,
            font=FONTS["nav"],
            padding=(16, 10),
            borderwidth=0,
        )
        style.map(
            "TNotebook.Tab",
            background=[("selected", accent), ("active", border)],
            foreground=[("selected", bg), ("active", text)],
        )

        # Scrollbar
        style.configure(
            "TScrollbar",
            background=surface_light,
            troughcolor=bg,
            bordercolor=border,
            arrowcolor=text_secondary,
        )

    @classmethod
    def get_color(cls, key: str) -> str:
        """Return a color value by key."""
        return COLORS.get(key, COLORS["text"])

    @classmethod
    def get_font(cls, key: str) -> tuple:
        """Return a font tuple by key."""
        return FONTS.get(key, FONTS["body"])
