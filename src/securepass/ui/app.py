"""Main application container for SecurePass.

Wires together the navigation sidebar, views, services, and core engines.
"""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from securepass.core.analyzer import PasswordAnalyzer
from securepass.core.generator import PasswordGenerator
from securepass.core.passphrase import PassphraseGenerator
from securepass.services.clipboard import ClipboardService
from securepass.services.settings import SettingsService
from securepass.ui.about_view import AboutView
from securepass.ui.analyzer_view import AnalyzerView
from securepass.ui.components import NavigationSidebar, ThemeManager
from securepass.ui.dashboard import DashboardView
from securepass.ui.generator_view import GeneratorView
from securepass.ui.passphrase_view import PassphraseView
from securepass.ui.settings_view import SettingsView
from securepass.ui.theme import COLORS


class SecurePassApp:
    """Main SecurePass application."""

    def __init__(self, root: tk.Tk) -> None:
        """Initialize the application.

        Args:
            root: The root Tkinter window.
        """
        self.root = root
        self.root.title("SecurePass - Secure Password Generator")
        self.root.geometry("1000x700")
        self.root.configure(bg=COLORS["background"])

        # Theme
        self.theme = ThemeManager(root)

        # Services - inject the application root so there is a single
        # Tkinter root shared by the UI and clipboard operations.
        self.clipboard = ClipboardService(root=root)
        self.settings_service = SettingsService()

        # Core engines
        self.generator = PasswordGenerator()
        self.analyzer = PasswordAnalyzer()
        self.passphrase_generator = PassphraseGenerator()

        # Current settings
        self._settings = self.settings_service.get_settings()

        # Build UI
        self._build_layout()

        # Show dashboard by default
        self._show_view("dashboard")

        # Cleanup on close
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    def _build_layout(self) -> None:
        """Build the main application layout."""
        # Container
        self.container = ttk.Frame(self.root, style="TFrame")
        self.container.pack(fill="both", expand=True)

        # Sidebar
        self.sidebar = NavigationSidebar(
            self.container,
            on_navigate=self._on_navigate,
        )
        self.sidebar.pack(side="left", fill="y")

        # Main content area
        self.content = ttk.Frame(self.container, style="TFrame")
        self.content.pack(side="right", fill="both", expand=True)

        # Create views (lazily shown/hidden)
        self._views: dict[str, ttk.Frame] = {}

        self._views["dashboard"] = DashboardView(
            self.content,
            on_generate_password=lambda: self._show_view("generator"),
        )
        self._views["dashboard"].set_navigate_callback(self._show_view)

        self._views["generator"] = GeneratorView(
            self.content,
            generator=self.generator,
            analyzer=self.analyzer,
            clipboard_service=self.clipboard,
            settings=self._settings,
        )

        self._views["passphrase"] = PassphraseView(
            self.content,
            passphrase_generator=self.passphrase_generator,
            clipboard_service=self.clipboard,
            settings=self._settings,
        )

        self._views["analyzer"] = AnalyzerView(
            self.content,
            analyzer=self.analyzer,
        )

        self._views["settings"] = SettingsView(
            self.content,
            settings_service=self.settings_service,
            on_settings_changed=self._on_settings_changed,
        )

        self._views["about"] = AboutView(self.content)

    def _on_navigate(self, screen: str) -> None:
        """Handle navigation from sidebar."""
        self._show_view(screen)

    def _show_view(self, screen: str) -> None:
        """Show the specified view and hide others."""
        for key, view in self._views.items():
            if key == screen:
                view.pack(fill="both", expand=True)
            else:
                view.pack_forget()

        self.sidebar.set_active(screen)

    def _on_settings_changed(self, settings) -> None:
        """Handle settings changes."""
        self._settings = settings

    def _on_close(self) -> None:
        """Handle application shutdown."""
        try:
            self.clipboard.cancel_all_timers()
            self.clipboard.destroy()
        except Exception:  # noqa: S110 - shutdown must not fail
            pass
        self.root.destroy()

    def run(self) -> None:
        """Start the Tkinter main loop."""
        self.root.mainloop()


def main() -> None:
    """Application entry point."""
    root = tk.Tk()
    app = SecurePassApp(root)
    app.run()
