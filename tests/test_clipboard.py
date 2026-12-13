"""Tests for the clipboard service."""

from __future__ import annotations

import tkinter as tk
from unittest.mock import MagicMock, patch

from securepass.services.clipboard import ClipboardService


class TestClipboardService:
    def test_copy_and_clear(self):
        svc = ClipboardService()
        mock_root = MagicMock()
        with patch.object(tk, "Tk", return_value=mock_root):
            assert svc.copy("test-secret") is True
            mock_root.clipboard_clear.assert_called()
            mock_root.clipboard_append.assert_called_with("test-secret")
            assert svc.clear() is True

    def test_copy_with_auto_clear(self):
        svc = ClipboardService()
        mock_root = MagicMock()
        with patch.object(tk, "Tk", return_value=mock_root):
            assert svc.copy_with_auto_clear("temp", delay_seconds=0.1) is True

    def test_copy_failure_handled(self):
        svc = ClipboardService()
        mock_root = MagicMock()
        mock_root.clipboard_clear.side_effect = Exception("clipboard error")
        with patch.object(tk, "Tk", return_value=mock_root):
            assert svc.copy("text") is False

    def test_clear_failure_handled(self):
        svc = ClipboardService()
        mock_root = MagicMock()
        mock_root.clipboard_clear.side_effect = Exception("clipboard error")
        with patch.object(tk, "Tk", return_value=mock_root):
            assert svc.clear() is False

    def test_destroy(self):
        svc = ClipboardService()
        svc.destroy()  # should not raise
