"""Tests for input validators."""

from __future__ import annotations

import pytest

from securepass.core.validators import (
    ValidationError,
    validate_categories_selected,
    validate_character_pool,
    validate_length,
    validate_no_duplicate_exclusions,
    validate_non_empty_string,
    validate_policy_consistency,
    validate_positive_integer,
)


class TestValidatePositiveInteger:
    def test_valid(self):
        assert validate_positive_integer(5, "count") == 5

    def test_minimum(self):
        assert validate_positive_integer(1, "count", minimum=1) == 1

    def test_below_minimum(self):
        with pytest.raises(ValidationError):
            validate_positive_integer(0, "count", minimum=1)

    def test_bool_rejected(self):
        with pytest.raises(ValidationError):
            validate_positive_integer(True, "count")


class TestValidateLength:
    def test_valid(self):
        assert validate_length(12, 8, 64) == 12

    def test_below_min(self):
        with pytest.raises(ValidationError):
            validate_length(4, 8, 64)

    def test_above_max(self):
        with pytest.raises(ValidationError):
            validate_length(100, 8, 64)


class TestValidateNonEmptyString:
    def test_valid(self):
        assert validate_non_empty_string("hello", "field") == "hello"

    def test_empty(self):
        with pytest.raises(ValidationError):
            validate_non_empty_string("", "field")

    def test_not_string(self):
        with pytest.raises(ValidationError):
            validate_non_empty_string(123, "field")


class TestValidateCharacterPool:
    def test_valid(self):
        assert validate_character_pool("abc", "pool") == "abc"

    def test_empty(self):
        with pytest.raises(ValidationError):
            validate_character_pool("", "pool")


class TestValidateNoDuplicateExclusions:
    def test_valid(self):
        result = validate_no_duplicate_exclusions("abc", "excl")
        assert result == "abc"

    def test_empty(self):
        """Empty exclusions are valid (no exclusions)."""
        result = validate_no_duplicate_exclusions("", "excl")
        assert result == ""


class TestValidateCategoriesSelected:
    def test_at_least_one(self):
        validate_categories_selected([True, False, False, False])

    def test_none(self):
        with pytest.raises(ValidationError):
            validate_categories_selected([False, False, False, False])


class TestValidatePolicyConsistency:
    def test_valid_default(self):
        validate_policy_consistency(12, 64, True, True, True, True, 4, "")

    def test_min_categories_exceeds_required(self):
        with pytest.raises(ValidationError):
            validate_policy_consistency(12, 64, True, False, False, False, 2, "")

    def test_min_above_max(self):
        with pytest.raises(ValidationError):
            validate_policy_consistency(64, 12, True, True, True, True, 1, "")

    def test_no_available_chars(self):
        with pytest.raises(ValidationError):
            validate_policy_consistency(12, 64, True, True, True, True, 1, "".join(
                __import__("string").ascii_letters
                + __import__("string").digits
                + __import__("string").punctuation
            ))
