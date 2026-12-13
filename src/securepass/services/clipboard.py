"""Clipboard service for SecurePass.

Provides copy-to-clipboard functionality with best-effort clearing.
Never logs clipboard contents. Clearing is best-effort because OS
clipboard managers may retain copies.

Each clipboard operation creates a temporary, hidden Tkinter root to
avoid persistent window state and thread-safety issues with Tkinter's
single-threaded apartment model on Windows.
"""

from __future__ import annotations

import tkinter as tk
from typing import Optional


class ClipboardService:
    """Service for secure clipboard operations."""

    def __init__(self) -> None:
        """Initialize the clipboard service."""

    def _temp_root(self) -> Optional[tk.Tk]:
        """Create a temporary hidden Tkinter root for clipboard access.

        Returns None if Tkinter cannot be initialized.
        """
        try:
            root = tk.Tk()
            root.withdraw()
            return root
        except (tk.TclError, Exception):
            return None

    def copy(self, text: str) -> bool:
        """Copy text to the system clipboard.

        Args:
            text: The text to copy.

        Returns:
            True if successful, False otherwise.
        """
        root = self._temp_root()
        if root is None:
            return False
        try:
            root.clipboard_clear()
            root.clipboard_append(text)
            return True
        except (tk.TclError, Exception):
            return False
        finally:
            try:
                root.destroy()
            except (tk.TclError, Exception):  # noqa: S110 - cleanup must not fail
                pass

    def clear(self) -> bool:
        """Clear the system clipboard.

        Returns:
            True if successful, False otherwise.
        """
        root = self._temp_root()
        if root is None:
            return False
        try:
            root.clipboard_clear()
            return True
        except (tk.TclError, Exception):
            return False
        finally:
            try:
                root.destroy()
            except (tk.TclError, Exception):  # noqa: S110 - cleanup must not fail
                pass

    def copy_with_auto_clear(
        self, text: str, delay_seconds: float = 30.0
    ) -> bool:
        """Copy text to clipboard.

        Clearing after a delay is best-effort and is handled by the UI
        layer using the main thread's event loop (root.after) to avoid
        cross-thread Tkinter access violations on Windows.

        Args:
            text: The text to copy.
            delay_seconds: Seconds before clearing (UI-layer hint).

        Returns:
            True if the copy was initiated successfully.
        """
        return self.copy(text)

    def cancel_all_timers(self) -> None:
        """Cancel all pending clipboard clear timers (no-op)."""

    def destroy(self) -> None:
        """Clean up resources."""
