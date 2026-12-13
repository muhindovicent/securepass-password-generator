"""Input validators for SecurePass.

All user-facing inputs are validated here before being consumed by the
generation or analysis engines. Validators raise :class:`ValueError`
with clear, actionable messages.
"""

from __future__ import annotations

from typing import Iterable


class ValidationError(ValueError):
    """Raised when an input fails validation."""


def validate_positive_integer(value: int, field_name: str, minimum: int = 1) -> int:
    """Validate that *value* is an integer >= *minimum*."""
    if not isinstance(value, int) or isinstance(value, bool):
        raise ValidationError(f"{field_name} must be an integer, got {type(value).__name__}")
    if value < minimum:
        raise ValidationError(f"{field_name} must be >= {minimum}, got {value}")
    return value


def validate_length(
    length: int,
    min_length: int,
    max_length: int,
    field_name: str = "length",
) -> int:
    """Validate that *length* is within [min_length, max_length]."""
    validate_positive_integer(length, field_name, minimum=1)
    if length < min_length:
        raise ValidationError(
            f"{field_name} ({length}) is below minimum ({min_length})"
        )
    if length > max_length:
        raise ValidationError(
            f"{field_name} ({length}) exceeds maximum ({max_length})"
        )
    return length


def validate_non_empty_string(value: str, field_name: str) -> str:
    """Validate that *value* is a non-empty string."""
    if not isinstance(value, str):
        raise ValidationError(f"{field_name} must be a string, got {type(value).__name__}")
    if not value:
        raise ValidationError(f"{field_name} must not be empty")
    return value


def validate_character_pool(pool: str, field_name: str = "character pool") -> str:
    """Validate that *pool* contains at least one unique character."""
    validate_non_empty_string(pool, field_name)
    unique_chars = set(pool)
    if not unique_chars:
        raise ValidationError(f"{field_name} must contain at least one character")
    return pool


def validate_no_duplicate_exclusions(
    exclusions: Iterable[str],
    field_name: str = "excluded characters",
) -> str:
    """Validate exclusions and return a deduplicated string.

    An empty exclusions string is valid (no exclusions).
    """
    exclusions_str = "".join(exclusions)
    if not exclusions_str:
        return ""
    validate_non_empty_string(exclusions_str, field_name)
    unique = "".join(dict.fromkeys(exclusions_str))
    return unique


def validate_categories_selected(categories: list[bool]) -> None:
    """Ensure at least one character category is selected."""
    if not any(categories):
        raise ValidationError("At least one character category must be selected")


def validate_policy_consistency(
    min_length: int,
    max_length: int,
    require_uppercase: bool,
    require_lowercase: bool,
    require_digits: bool,
    require_symbols: bool,
    min_categories: int,
    excluded_chars: str,
) -> None:
    """Validate that a password policy is internally consistent.

    Raises:
        ValidationError: If the policy cannot produce any valid password.
    """
    validate_length(min_length, 1, 1024, "min_length")
    validate_length(max_length, min_length, 1024, "max_length")
    if min_categories < 1 or min_categories > 4:
        raise ValidationError("min_categories must be between 1 and 4")

    required_count = sum(
        [require_uppercase, require_lowercase, require_digits, require_symbols]
    )
    if required_count < min_categories:
        raise ValidationError(
            f"min_categories ({min_categories}) exceeds required categories ({required_count})"
        )

    # Ensure enough available characters remain after exclusions
    import string as _string

    all_chars = _string.ascii_letters + _string.digits + _string.punctuation
    available = set(all_chars) - set(excluded_chars)
    if not available:
        raise ValidationError("Excluded characters leave no available characters")

    # If a category is required, ensure at least one char remains in it
    category_pools = {
        "uppercase": set(_string.ascii_uppercase),
        "lowercase": set(_string.ascii_lowercase),
        "digits": set(_string.digits),
        "symbols": set(_string.punctuation),
    }
    category_flags = [
        (require_uppercase, "uppercase"),
        (require_lowercase, "lowercase"),
        (require_digits, "digits"),
        (require_symbols, "symbols"),
    ]
    for required, name in category_flags:
        if required and not (category_pools[name] & available):
            raise ValidationError(
                f"Excluded characters remove all available {name} characters"
            )
