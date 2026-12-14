"""Tests for the clipboard service.

These tests verify clipboard service behavior using behavior-accurate
mocks rather than real Tkinter roots, ensuring cross-platform
reliability (Linux headless CI and Windows both pass).

No test creates a real ``tk.Tk()`` root. Standalone-root ownership is
tested by patching ``tk.Tk`` to return a mock (success) or raise
``TclError`` (headless failure).

Ownership semantics:
- ``ClipboardService(root=mock)``: injected root, ``_owns_root=False``.
  Destroying the service does NOT destroy the root.
- ``ClipboardService()``: standalone service, ``_owns_root=True`` only
  when ``tk.Tk()`` construction succeeds.
"""

from __future__ import annotations

import tkinter as tk
from typing import Optional
from unittest.mock import MagicMock, patch

from securepass.services.clipboard import ClipboardService


class TestClipboardService:
    """Unit tests using injected mock roots via constructor."""

    def test_copy_and_clear(self):
        mock_root = MagicMock()
        svc = ClipboardService(root=mock_root)
        assert svc.copy("test-secret") is True
        mock_root.clipboard_clear.assert_called()
        mock_root.clipboard_append.assert_called_with("test-secret")
        assert svc.clear() is True

    def test_copy_with_auto_clear_schedules(self):
        mock_root = MagicMock()
        svc = ClipboardService(root=mock_root)
        assert svc.copy_with_auto_clear("temp", delay_seconds=0.1) is True
        mock_root.after.assert_called_once()
        # Verify delay in milliseconds
        args, _ = mock_root.after.call_args
        assert args[0] == 100  # 0.1 seconds = 100 ms
        assert callable(args[1])

    def test_copy_with_auto_clear_cancels_previous(self):
        mock_root = MagicMock()
        svc = ClipboardService(root=mock_root)
        svc.copy_with_auto_clear("first", delay_seconds=10.0)
        first_after_id = mock_root.after.return_value
        svc.copy_with_auto_clear("second", delay_seconds=5.0)
        # previous after_cancel should have been called
        mock_root.after_cancel.assert_called_with(first_after_id)

    def test_copy_failure_handled(self):
        mock_root = MagicMock()
        svc = ClipboardService(root=mock_root)
        mock_root.clipboard_clear.side_effect = Exception("clipboard error")
        assert svc.copy("text") is False

    def test_clear_failure_handled(self):
        mock_root = MagicMock()
        svc = ClipboardService(root=mock_root)
        mock_root.clipboard_clear.side_effect = Exception("clipboard error")
        assert svc.clear() is False

    def test_destroy_injected_root_not_destroyed(self):
        """Inject a mock root via constructor; destroy cancels timer but
        does not destroy the injected root."""
        mock_root = MagicMock()
        svc = ClipboardService(root=mock_root)
        assert svc._owns_root is False
        assert svc.copy_with_auto_clear("temp", delay_seconds=0.1) is True
        assert svc._pending_after_id is not None
        svc.destroy()
        mock_root.after_cancel.assert_called()
        mock_root.destroy.assert_not_called()

    def test_standalone_tk_success_owns_root(self):
        """When tk.Tk() construction succeeds, standalone service owns root."""
        mock_root = MagicMock()
        with patch("securepass.services.clipboard.tk.Tk", return_value=mock_root):
            svc = ClipboardService()
            assert svc._owns_root is True
            assert svc._root is mock_root
            svc.destroy()
            mock_root.destroy.assert_called()

    def test_standalone_tk_failure_no_root(self):
        """When tk.Tk() construction fails (headless), standalone service
        has no root and does not own one."""
        with patch(
            "securepass.services.clipboard.tk.Tk",
            side_effect=tk.TclError("no display"),
        ):
            svc = ClipboardService()
            assert svc._owns_root is False
            assert svc._root is None
            assert svc.copy("text") is False
            assert svc.clear() is False
            assert svc.copy_with_auto_clear("text") is False
            svc.destroy()  # should not raise

    def test_unavailable_when_no_root(self):
        """When Tkinter is unavailable (headless), service has no root."""
        with patch(
            "securepass.services.clipboard.tk.Tk",
            side_effect=tk.TclError("no display"),
        ):
            svc = ClipboardService()
            assert svc._root is None
            assert svc._owns_root is False
            assert svc.copy("text") is False
            assert svc.clear() is False
            assert svc.copy_with_auto_clear("text") is False
            svc.destroy()  # should not raise

    def test_repeated_copy_cancels_pending_clear(self):
        mock_root = MagicMock()
        svc = ClipboardService(root=mock_root)
        svc.copy_with_auto_clear("first", delay_seconds=30.0)
        first_id = mock_root.after.return_value
        svc.copy("second")
        mock_root.after_cancel.assert_called_with(first_id)
        assert svc._pending_after_id is None

    def test_cancel_all_timers(self):
        mock_root = MagicMock()
        svc = ClipboardService(root=mock_root)
        svc.copy_with_auto_clear("temp", delay_seconds=0.1)
        assert svc._pending_after_id is not None
        svc.cancel_all_timers()
        mock_root.after_cancel.assert_called()
        assert svc._pending_after_id is None


class TestClipboardServiceIntegration:
    """Integration-style tests using behavior-accurate mocks.

    These tests verify the clipboard service's scheduling, cancellation,
    and clipboard-content-checking logic without creating a real Tk root,
    which causes Windows clipboard access violations and Linux headless
    CI failures.
    """

    class _TkLikeMock:
        """A mock that mimics Tk root clipboard and after behavior."""

        def __init__(self) -> None:
            self._clipboard: Optional[str] = None
            self._after_callbacks: dict[str, tuple] = {}
            self._after_counter = 0
            self.destroyed = False

        def clipboard_clear(self) -> None:
            self._clipboard = None

        def clipboard_append(self, text: str) -> None:
            self._clipboard = text

        def clipboard_get(self) -> str:
            if self._clipboard is None:
                raise tk.TclError("clipboard is empty")
            return self._clipboard

        def after(self, delay_ms: int, func) -> str:
            self._after_counter += 1
            aid = f"after-{self._after_counter}"
            self._after_callbacks[aid] = (delay_ms, func)
            return aid

        def after_cancel(self, aid: str) -> None:
            self._after_callbacks.pop(aid, None)

        def destroy(self) -> None:
            self.destroyed = True
            self._after_callbacks.clear()

    def test_copy_and_clear_integration(self):
        svc = ClipboardService(root=self._TkLikeMock())
        root = svc._root
        assert svc.copy("secret-value") is True
        assert root._clipboard == "secret-value"
        assert svc.clear() is True
        assert root._clipboard is None

    def test_auto_clear_schedules_and_fires(self):
        root = self._TkLikeMock()
        svc = ClipboardService(root=root)
        assert svc.copy_with_auto_clear("temp", delay_seconds=0.1) is True
        assert svc._pending_after_id is not None
        assert len(root._after_callbacks) == 1

        # Fire the scheduled callback manually
        aid, (delay, func) = next(iter(root._after_callbacks.items()))
        func()
        assert svc._pending_after_id is None
        assert root._clipboard is None  # cleared

    def test_auto_clear_does_not_clear_another_apps_content(self):
        root = self._TkLikeMock()
        svc = ClipboardService(root=root)
        # Copy our value
        assert svc.copy_with_auto_clear("my-secret", delay_seconds=10.0) is True

        # Simulate another application replacing the clipboard
        root.clipboard_clear()
        root.clipboard_append("other-app-content")

        # Fire the scheduled callback
        aid, (delay, func) = next(iter(root._after_callbacks.items()))
        func()

        # The clipboard should still contain the other app's content
        assert root.clipboard_get() == "other-app-content"

    def test_scheduling_failure_after_successful_copy(self):
        root = self._TkLikeMock()
        svc = ClipboardService(root=root)
        # Make after() raise an exception
        original_after = root.after

        def failing_after(*args, **kwargs):
            root._after_callbacks.clear()
            raise Exception("after failed")

        root.after = failing_after
        # copy() should still succeed even if scheduling fails
        assert svc.copy_with_auto_clear("text", delay_seconds=30.0) is True
        # The copy itself succeeded (clipboard has our text)
        assert root._clipboard == "text"
        # But scheduling failed, so no pending timer
        assert svc._pending_after_id is None
        root.after = original_after

    def test_shutdown_cancels_pending_timer_injected_root(self):
        """Inject a root via constructor; destroy cancels the timer but
        does not destroy the injected root (application owns it)."""
        root = self._TkLikeMock()
        svc = ClipboardService(root=root)
        assert svc._owns_root is False
        assert svc.copy_with_auto_clear("temp", delay_seconds=60.0) is True
        assert svc._pending_after_id is not None
        svc.destroy()
        assert svc._pending_after_id is None
        assert not root.destroyed

    def test_injected_root_not_destroyed_by_service(self):
        root = self._TkLikeMock()
        svc = ClipboardService(root=root)
        assert svc._owns_root is False
        svc.destroy()
        assert not root.destroyed

    def test_clear_with_expected_text_matches(self):
        root = self._TkLikeMock()
        svc = ClipboardService(root=root)
        root.clipboard_clear()
        root.clipboard_append("expected-value")
        assert svc.clear(expected_text="expected-value") is True
        try:
            root.clipboard_get()
        except tk.TclError:
            pass  # Expected: clipboard is empty
        else:
            raise AssertionError("Clipboard should be empty after clear")

    def test_clear_with_expected_text_mismatch(self):
        root = self._TkLikeMock()
        svc = ClipboardService(root=root)
        root.clipboard_clear()
        root.clipboard_append("different-value")
        assert svc.clear(expected_text="expected-value") is True
        # Clipboard should still contain the different value
        assert root.clipboard_get() == "different-value"

    def test_repeated_copy_cancels_pending_clear_integration(self):
        root = self._TkLikeMock()
        svc = ClipboardService(root=root)
        svc.copy_with_auto_clear("first", delay_seconds=30.0)
        first_id = svc._pending_after_id
        svc.copy("second")
        assert first_id not in root._after_callbacks
        assert svc._pending_after_id is None
        assert root._clipboard == "second"
