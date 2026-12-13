"""Pytest configuration and shared fixtures for SecurePass tests."""

from __future__ import annotations

import tempfile
from pathlib import Path

import pytest

from securepass.core.policies import PasswordPolicy
from securepass.services.settings import SettingsService


@pytest.fixture
def default_policy() -> PasswordPolicy:
    """Return a default password policy for testing."""
    return PasswordPolicy()


@pytest.fixture
def strict_policy() -> PasswordPolicy:
    """Return a strict password policy requiring all character classes."""
    return PasswordPolicy(
        min_length=16,
        max_length=64,
        require_uppercase=True,
        require_lowercase=True,
        require_digits=True,
        require_symbols=True,
        min_categories=4,
    )


@pytest.fixture
def temp_settings_path() -> Path:
    """Provide a temporary settings file path."""
    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".json", delete=False
    ) as tmp:
        yield Path(tmp.name)
    Path(tmp.name).unlink(missing_ok=True)


@pytest.fixture
def settings_service(temp_settings_path: Path) -> SettingsService:
    """Return a SettingsService backed by a temporary file."""
    return SettingsService(settings_path=temp_settings_path)
