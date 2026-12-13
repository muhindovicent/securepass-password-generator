"""Password policy configuration for SecurePass.

Defines the rules that the generator must satisfy. Policies are immutable
dataclasses to prevent accidental mutation after validation.
"""

from __future__ import annotations

from dataclasses import dataclass

from securepass.core.validators import (
    validate_no_duplicate_exclusions,
    validate_policy_consistency,
)


@dataclass(frozen=True)
class PasswordPolicy:
    """Immutable password generation policy.

    Attributes:
        min_length: Minimum password length (inclusive).
        max_length: Maximum password length (inclusive).
        require_uppercase: Require at least one uppercase letter.
        require_lowercase: Require at least one lowercase letter.
        require_digits: Require at least one digit.
        require_symbols: Require at least one special character.
        min_categories: Minimum number of character categories represented.
        excluded_characters: Characters to exclude from the pool.
        exclude_ambiguous: Exclude ambiguous characters (i, l, 1, L, o, 0, O).
    """

    min_length: int = 12
    max_length: int = 64
    require_uppercase: bool = True
    require_lowercase: bool = True
    require_digits: bool = True
    require_symbols: bool = True
    min_categories: int = 4
    excluded_characters: str = ""
    exclude_ambiguous: bool = True

    def __post_init__(self) -> None:
        """Validate policy consistency after initialization."""
        excluded = validate_no_duplicate_exclusions(
            self.excluded_characters, "excluded_characters"
        )
        object.__setattr__(self, "excluded_characters", excluded)

        validate_policy_consistency(
            min_length=self.min_length,
            max_length=self.max_length,
            require_uppercase=self.require_uppercase,
            require_lowercase=self.require_lowercase,
            require_digits=self.require_digits,
            require_symbols=self.require_symbols,
            min_categories=self.min_categories,
            excluded_chars=self.excluded_characters,
        )

    @classmethod
    def default(cls) -> "PasswordPolicy":
        """Return the default SecurePass policy."""
        return cls()

    @classmethod
    def strong(cls) -> "PasswordPolicy":
        """Return a strong security policy (16+ chars, all categories)."""
        return cls(
            min_length=16,
            max_length=64,
            require_uppercase=True,
            require_lowercase=True,
            require_digits=True,
            require_symbols=True,
            min_categories=4,
            exclude_ambiguous=True,
        )

    @classmethod
    def pin(cls) -> "PasswordPolicy":
        """Return a numeric PIN policy (digits only)."""
        return cls(
            min_length=4,
            max_length=10,
            require_uppercase=False,
            require_lowercase=False,
            require_digits=True,
            require_symbols=False,
            min_categories=1,
            exclude_ambiguous=False,
        )

    @property
    def required_category_count(self) -> int:
        """Number of character categories that are required."""
        return sum(
            [
                self.require_uppercase,
                self.require_lowercase,
                self.require_digits,
                self.require_symbols,
            ]
        )
