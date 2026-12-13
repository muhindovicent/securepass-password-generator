"""Tests for password policy configuration."""

from __future__ import annotations

import pytest

from securepass.core.policies import PasswordPolicy
from securepass.core.validators import ValidationError


class TestPasswordPolicy:
    def test_default(self):
        p = PasswordPolicy.default()
        assert p.min_length == 12
        assert p.max_length == 64
        assert p.require_uppercase is True
        assert p.require_lowercase is True
        assert p.require_digits is True
        assert p.require_symbols is True
        assert p.min_categories == 4
        assert p.exclude_ambiguous is True

    def test_strong(self):
        p = PasswordPolicy.strong()
        assert p.min_length == 16
        assert p.min_categories == 4

    def test_pin(self):
        p = PasswordPolicy.pin()
        assert p.require_uppercase is False
        assert p.require_digits is True
        assert p.require_symbols is False
        assert p.min_categories == 1

    def test_required_category_count(self):
        p = PasswordPolicy(
            require_uppercase=True,
            require_lowercase=False,
            require_digits=True,
            require_symbols=False,
            min_categories=2,
        )
        assert p.required_category_count == 2

    def test_invalid_min_length(self):
        with pytest.raises(ValidationError):
            PasswordPolicy(min_length=0)

    def test_min_above_max(self):
        with pytest.raises(ValidationError):
            PasswordPolicy(min_length=64, max_length=12)

    def test_min_categories_out_of_range(self):
        with pytest.raises(ValidationError):
            PasswordPolicy(min_categories=5)

    def test_duplicate_exclusions_deduped(self):
        p = PasswordPolicy(excluded_characters="aaa")
        assert p.excluded_characters == "a"

    def test_immutable(self):
        p = PasswordPolicy.default()
        with pytest.raises((AttributeError, Exception)):
            p.min_length = 20  # type: ignore[misc]
