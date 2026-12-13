"""Tests for the clipboard service."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

from securepass.services.clipboard import ClipboardService


class TestClipboardService:
    def test_copy_and_clear(self):
        svc = ClipboardService()
        mock_root = MagicMock()
        with patch.object(svc, "_root", mock_root, create=True):
            assert svc.copy("test-secret") is True
            mock_root.clipboard_clear.assert_called()
            mock_root.clipboard_append.assert_called_with("test-secret")
            assert svc.clear() is True

    def test_copy_with_auto_clear_schedules(self):
        svc = ClipboardService()
        mock_root = MagicMock()
        svc._root = mock_root
        assert svc.copy_with_auto_clear("temp", delay_seconds=0.1) is True
        mock_root.after.assert_called_once()
        # Verify delay in milliseconds
        args, _ = mock_root.after.call_args
        assert args[0] == 100  # 0.1 seconds = 100 ms
        assert callable(args[1])

    def test_copy_with_auto_clear_cancels_previous(self):
        svc = ClipboardService()
        mock_root = MagicMock()
        svc._root = mock_root
        svc.copy_with_auto_clear("first", delay_seconds=10.0)
        first_after_id = mock_root.after.return_value
        svc.copy_with_auto_clear("second", delay_seconds=5.0)
        # previous after_cancel should have been called
        mock_root.after_cancel.assert_called_with(first_after_id)

    def test_copy_failure_handled(self):
        svc = ClipboardService()
        mock_root = MagicMock()
        svc._root = mock_root
        mock_root.clipboard_clear.side_effect = Exception("clipboard error")
        assert svc.copy("text") is False

    def test_clear_failure_handled(self):
        svc = ClipboardService()
        mock_root = MagicMock()
        svc._root = mock_root
        mock_root.clipboard_clear.side_effect = Exception("clipboard error")
        assert svc.clear() is False

    def test_destroy(self):
        svc = ClipboardService()
        svc.destroy()  # should not raise

    def test_destroy_with_pending_timer(self):
        svc = ClipboardService()
        mock_root = MagicMock()
        svc._root = mock_root
        svc.copy_with_auto_clear("temp", delay_seconds=0.1)
        assert svc._pending_after_id is not None
        svc.destroy()
        mock_root.after_cancel.assert_called()
        mock_root.destroy.assert_called()

    def test_unavailable_when_no_root(self):
        svc = ClipboardService()
        svc._root = None
        assert svc.copy("text") is False
        assert svc.clear() is False
        assert svc.copy_with_auto_clear("text") is False
        svc.destroy()  # should not raise

    def test_repeated_copy_cancels_pending_clear(self):
        svc = ClipboardService()
        mock_root = MagicMock()
        svc._root = mock_root
        svc.copy_with_auto_clear("first", delay_seconds=30.0)
        first_id = mock_root.after.return_value
        svc.copy("second")
        mock_root.after_cancel.assert_called_with(first_id)
        assert svc._pending_after_id is None

    def test_cancel_all_timers(self):
        svc = ClipboardService()
        mock_root = MagicMock()
        svc._root = mock_root
        svc.copy_with_auto_clear("temp", delay_seconds=0.1)
        assert svc._pending_after_id is not None
        svc.cancel_all_timers()
        mock_root.after_cancel.assert_called()
        assert svc._pending_after_id is None
