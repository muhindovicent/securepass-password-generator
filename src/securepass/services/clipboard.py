"""Clipboard service for SecurePass.

Provides copy-to-clipboard functionality with real delayed clearing.
Clearing is scheduled through Tkinter's event loop (``root.after``) on
the main thread, avoiding cross-thread Tkinter access violations on
Windows.

The application's existing Tkinter root is injected into the service so
that there is a single root window shared by the UI and clipboard
operations. If no root is provided (e.g. headless test environments),
the service falls back to creating its own hidden root.

Clearing is best-effort: OS clipboard managers and other applications
may retain copied content even after SecurePass clears the clipboard.
Never logs clipboard contents.
"""

from __future__ import annotations

import tkinter as tk
from typing import Optional


class ClipboardService:
    """Service for secure clipboard operations with delayed clearing.

    Uses the application's Tkinter root window for clipboard access and
    delayed clearing via ``root.after()`` on the main thread's event
    loop. If no root is supplied, a hidden root is created for
    standalone use.
    """

    def __init__(self, root: Optional[tk.Tk] = None) -> None:
        """Initialize the clipboard service.

        Args:
            root: The application's existing Tkinter root window. If
                None, a hidden root is created for standalone use.
        """
        if root is not None:
            self._root = root
            self._owns_root = False
        else:
            try:
                self._root = tk.Tk()
                self._root.withdraw()
                self._owns_root = True
            except (tk.TclError, Exception):
                self._root = None
                self._owns_root = False
        self._pending_after_id: Optional[str] = None

    def _is_available(self) -> bool:
        """Return True if a Tkinter root is available for clipboard ops."""
        return self._root is not None

    def copy(self, text: str) -> bool:
        """Copy text to the system clipboard.

        Any previously scheduled delayed clear is cancelled first, so
        that a newer clipboard value is not accidentally cleared by an
        old timer.

        Args:
            text: The text to copy.

        Returns:
            True if the text was copied, False otherwise.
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

    def clear(self, expected_text: Optional[str] = None) -> bool:
        """Clear the system clipboard.

        If *expected_text* is provided, the clipboard is only cleared
        when its current contents match *expected_text*. This prevents
        SecurePass from clearing clipboard content that another
        application has placed there after SecurePass copied its value.

        Args:
            expected_text: If set, only clear when clipboard matches.

        Returns:
            True if the clipboard was cleared (or did not match and was
            left alone), False on error.
        """
        if not self._is_available():
            return False
        try:
            if expected_text is not None:
                try:
                    current = self._root.clipboard_get()
                except (tk.TclError, Exception):
                    # Clipboard empty or unreadable; nothing to clear.
                    self._pending_after_id = None
                    return True
                if current != expected_text:
                    # Another application replaced the clipboard; do not
                    # clear their content.
                    self._pending_after_id = None
                    return True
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
            # Only clear if the clipboard still contains our value.
            # If another application has replaced the clipboard, do not
            # clear their content.
            self.clear(expected_text=text)
            self._pending_after_id = None

        try:
            self._pending_after_id = self._root.after(delay_ms, _clear_after_delay)
        except (tk.TclError, Exception):
            # Scheduling failed, but the copy itself succeeded.
            # Return True so the caller knows the password was copied.
            self._pending_after_id = None
        return True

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

        Cancels any pending clear timer. If this service owns its root
        (created internally), the root is destroyed. If the root was
        injected from the application, it is not destroyed here because
        the application owns its lifetime.
        """
        self._cancel_scheduled_clear()
        if self._owns_root and self._root is not None:
            try:
                self._root.destroy()
            except (tk.TclError, Exception):  # noqa: S110 - cleanup must not fail
                pass
            self._root = None
