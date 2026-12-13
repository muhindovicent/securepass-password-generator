"""Dashboard view for SecurePass."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from securepass.ui.theme import FONTS


class DashboardView(ttk.Frame):
    """Dashboard showing welcome info, quick actions, and security overview."""

    def __init__(
        self,
        parent: tk.Widget,
        on_generate_password=None,
        on_analyze=None,
        **kwargs,
    ) -> None:
        super().__init__(parent, style="TFrame", **kwargs)
        self._on_generate_password = on_generate_password
        self._on_analyze = on_analyze

        self._build_ui()

    def _build_ui(self) -> None:
        self.configure(padding=30)

        # Welcome section
        ttk.Label(
            self,
            text="Welcome to SecurePass",
            style="Heading.TLabel",
        ).pack(anchor="w", pady=(0, 8))

        ttk.Label(
            self,
            text="Generate, analyze, and manage secure passwords locally. "
            "Nothing is stored, transmitted, or logged.",
            style="Body.TLabel",
        ).pack(anchor="w", pady=(0, 24))

        # Quick actions
        ttk.Label(
            self,
            text="Quick Actions",
            style="Subheading.TLabel",
        ).pack(anchor="w", pady=(0, 12))

        actions = ttk.Frame(self, style="TFrame")
        actions.pack(fill="x", pady=(0, 24))

        btn_gen = ttk.Button(
            actions,
            text="Generate Password",
            style="TButton",
            command=self._on_generate,
            width=24,
        )
        btn_gen.pack(side="left", padx=(0, 12))

        btn_phrase = ttk.Button(
            actions,
            text="Generate Passphrase",
            style="TButton",
            command=lambda: self._navigate("passphrase"),
            width=24,
        )
        btn_phrase.pack(side="left", padx=(0, 12))

        btn_analyze = ttk.Button(
            actions,
            text="Analyze Password",
            style="TButton",
            command=self._on_analyze,
            width=24,
        )
        btn_analyze.pack(side="left")

        # Privacy statement
        privacy_card = ttk.Frame(self, style="Card.TFrame")
        privacy_card.pack(fill="x", pady=(0, 24))
        privacy_card.configure(padding=20)

        ttk.Label(
            privacy_card,
            text="Privacy Statement",
            style="Subheading.TLabel",
        ).pack(anchor="w", pady=(0, 8))

        privacy_text = (
            "SecurePass runs entirely on your device. Generated passwords "
            "are never saved to disk, never transmitted over the network, "
            "and never written to logs. Passwords exist only in application "
            "memory until you clear them or close the application."
        )
        ttk.Label(
            privacy_card,
            text=privacy_text,
            style="Body.TLabel",
            wraplength=700,
            justify="left",
        ).pack(anchor="w")

        # Security features overview
        ttk.Label(
            self,
            text="Security Features",
            style="Subheading.TLabel",
        ).pack(anchor="w", pady=(24, 12))

        features = [
            ("Cryptographically Secure", "Uses Python's `secrets` module, never `random`."),
            ("Local Entropy Analysis", "Theoretical strength estimates computed on-device."),
            ("Clipboard Clearing", "Best-effort automatic clipboard clearing after copy."),
            ("No Password Storage", "No vault, no history, no persistence of secrets."),
        ]

        for title, desc in features:
            row = ttk.Frame(self, style="TFrame")
            row.pack(fill="x", pady=4)
            ttk.Label(
                row,
                text="\u25CF",
                style="Accent.TLabel",
                font=FONTS["body_small"],
            ).pack(side="left", padx=(0, 8))
            ttk.Label(
                row,
                text=title,
                style="Body.TLabel",
                font=FONTS["body"],
            ).pack(side="left")
            ttk.Label(
                row,
                text="- " + desc,
                style="BodySmall.TLabel",
            ).pack(side="left", padx=(4, 0))

    def _on_generate(self) -> None:
        if self._on_generate_password:
            self._on_generate_password()

    def _navigate(self, screen: str) -> None:
        # The app handles navigation via the main controller
        if hasattr(self, "_navigate_callback") and self._navigate_callback:
            self._navigate_callback(screen)

    def set_navigate_callback(self, callback) -> None:
        self._navigate_callback = callback
