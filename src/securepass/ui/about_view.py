"""About view for SecurePass."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from securepass import __description__, __version__


class AboutView(ttk.Frame):
    """About screen with project info and security principles."""

    def __init__(self, parent: tk.Widget, **kwargs) -> None:
        super().__init__(parent, style="TFrame", **kwargs)
        self._build_ui()

    def _build_ui(self) -> None:
        self.configure(padding=40)

        # App title
        ttk.Label(
            self,
            text="SecurePass",
            style="Heading.TLabel",
            font=("Segoe UI", 24, "bold"),
        ).pack(anchor="w", pady=(0, 4))

        ttk.Label(
            self,
            text=f"Version {__version__}",
            style="Body.TLabel",
        ).pack(anchor="w", pady=(0, 24))

        # Description
        ttk.Label(
            self,
            text=__description__,
            style="Body.TLabel",
            wraplength=700,
            justify="left",
        ).pack(anchor="w", pady=(0, 16))

        # Technologies
        ttk.Label(
            self,
            text="Technologies",
            style="Subheading.TLabel",
        ).pack(anchor="w", pady=(0, 8))

        techs = [
            "Python 3.12+",
            "Python `secrets` module (cryptographic randomness)",
            "Tkinter (desktop GUI)",
            "pytest (testing)",
            "Ruff (linting)",
        ]
        for tech in techs:
            ttk.Label(
                self,
                text=f"\u2022 {tech}",
                style="Body.TLabel",
            ).pack(anchor="w")

        ttk.Label(
            self,
            text="",
            style="Body.TLabel",
        ).pack(anchor="w", pady=12)

        # Security principles
        ttk.Label(
            self,
            text="Security & Privacy Principles",
            style="Subheading.TLabel",
        ).pack(anchor="w", pady=(0, 8))

        principles = [
            "Generated passwords never leave your device.",
            "No passwords are stored, logged, or transmitted.",
            "Cryptographically secure randomness via `secrets`.",
            "Local entropy analysis only.",
            "Best-effort clipboard clearing after copy.",
            "No password vault or synchronization.",
        ]
        for principle in principles:
            ttk.Label(
                self,
                text=f"\u2022 {principle}",
                style="Body.TLabel",
            ).pack(anchor="w")

        ttk.Label(
            self,
            text="",
            style="Body.TLabel",
        ).pack(anchor="w", pady=12)

        # Repository link
        link_frame = ttk.Frame(self, style="TFrame")
        link_frame.pack(anchor="w")

        ttk.Label(
            link_frame,
            text="GitHub: ",
            style="Body.TLabel",
        ).pack(side="left")
        link = ttk.Label(
            link_frame,
            text="github.com/muhindovicent/securepass-password-generator",
            style="Accent.TLabel",
            cursor="hand2",
        )
        link.pack(side="left")
        link.bind(
            "<Button-1>",
            lambda e: self._open_url(
                "https://github.com/muhindovicent/securepass-password-generator"
            ),
        )

    def _open_url(self, url: str) -> None:
        """Open a URL in the default browser."""
        import webbrowser

        webbrowser.open(url)
