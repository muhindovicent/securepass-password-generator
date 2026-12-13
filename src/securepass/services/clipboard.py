"""Clipboard service for SecurePass.

Provides copy-to-clipboard functionality with real delayed clearing.
Clearing is scheduled through Tkinter's event loop (``root.after``) on
the main thread, avoiding cross-thread Tkinter access violations on
Windows.

Clearing is best-effort: OS clipboard managers and other applications
may retain copied content even after SecurePass clears the clipboard.
This limitation is documented in the user interface and security docs.
Never logs clipboard contents.
"""

from __future__ import annotations

import tkinter as tk
from typing import Optional


class ClipboardService:
    """Service for secure clipboard operations with delayed clearing.

    Maintains a single hidden Tkinter root window for the lifetime of
    the service so that delayed clearing can be scheduled via
    ``root.after()`` on the main thread's event loop.
    """

    def __init__(self) -> None:
        """Initialize the clipboard service.

        Creates a persistent hidden Tkinter root for clipboard access
        and delayed clearing. If Tkinter cannot be initialized
        (e.g. headless environments), all clipboard operations return
        ``False`` gracefully.
        """
        self._root: Optional[tk.Tk] = None
        self._pending_after_id: Optional[str] = None
        try:
            self._root = tk.Tk()
            self._root.withdraw()
        except (tk.TclError, Exception):
            self._root = None

    def _is_available(self) -> bool:
        """Return True if a Tkinter root is available for clipboard ops."""
        return self._root is not None

    def copy(self, text: str) -> bool:
        """Copy text to the system clipboard.

        Any previously scheduled delayed clear is cancelled first, so
        that a newer clipboard value is not accidentally cleared.

        Args:
            text: The text to copy.

        Returns:
            True if successful, False otherwise.
        """
        if not self._is_available():
            return False
        # Cancel any previously scheduled clear so a newer value is not
        # cleared by an old timer.
        self._cancel_scheduled_clear()
        try:
            self._root.clipboard_clear()
            self._root.clipboard_append(text)
            return True
        except (tk.TclError, Exception):
            return False

    def clear(self) -> bool:
        """Clear the system clipboard.

        Returns:
            True if successful, False otherwise.
        """
        if not self._is_available():
            return False
        try:
            self._root.clipboard_clear()
            self._pending_after_id = None
            return True
        except (tk.TclError, Exception):
            return False

    def copy_with_auto_clear(
        self, text: str, delay_seconds: float = 30.0
    ) -> bool:
        """Copy text to clipboard and schedule delayed clearing.

        The clear is scheduled via Tkinter's ``root.after()`` on the
        main thread's event loop. If a previous clear was pending, it
        is cancelled first so that only the most recent clipboard value
        is cleared.

        Clearing is best-effort: OS clipboard managers and other
        applications may retain copied content even after SecurePass
        clears the clipboard.

        Args:
            text: The text to copy.
            delay_seconds: Seconds before attempting to clear.

        Returns:
            True if the copy was initiated successfully.
        """
        if not self.copy(text):
            return False

        delay_ms = max(0, int(delay_seconds * 1000))

        def _clear_after_delay() -> None:
            self.clear()
            self._pending_after_id = None

        try:
            self._pending_after_id = self._root.after(delay_ms, _clear_after_delay)
            return True
        except (tk.TclError, Exception):
            self._pending_after_id = None
            return False

    def cancel_all_timers(self) -> None:
        """Cancel any pending clipboard clear timer."""
        self._cancel_scheduled_clear()

    def _cancel_scheduled_clear(self) -> None:
        """Cancel the pending after callback, if any."""
        if self._pending_after_id is not None and self._is_available():
            try:
                self._root.after_cancel(self._pending_after_id)
            except (tk.TclError, Exception):  # noqa: S110 - cleanup must not fail
                pass
            self._pending_after_id = None

    def destroy(self) -> None:
        """Clean up resources.

        Cancels any pending clear timer and destroys the Tkinter root.
        Safe to call multiple times.
        """
        self._cancel_scheduled_clear()
        if self._root is not None:
            try:
                self._root.destroy()
            except (tk.TclError, Exception):  # noqa: S110 - cleanup must not fail
                pass
            self._root = None
