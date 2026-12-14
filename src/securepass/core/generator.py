"""Cryptographically secure password generator for SecurePass.

Uses only the ``secrets`` module for security-sensitive randomness.
Never uses the ``random`` module for password generation.
"""

from __future__ import annotations

import secrets
import string
from dataclasses import dataclass

from securepass.core.entropy import (
    DIGITS,
    LOWERCASE,
    SYMBOLS,
    UPPERCASE,
    calculate_password_entropy_bound,
    category_pool_sizes_for_policy,
    pool_chars_for_policy,
    pool_size_for_policy,
)
from securepass.core.policies import PasswordPolicy
from securepass.core.validators import (
    ValidationError,
    validate_character_pool,
    validate_length,
    validate_positive_integer,
)

# Ambiguous characters that can be visually confused
DEFAULT_AMBIGUOUS = "il1Lo0O"


@dataclass(frozen=True)
class GeneratedPassword:
    """Result of a password generation operation.

    Attributes:
        password: The generated password string.
        entropy_bits: Estimated theoretical entropy in bits.
        length: Password length in characters.
        policy: The policy used to generate the password.
        timestamp: Generation timestamp (UTC ISO format).
    """

    password: str
    entropy_bits: float
    length: int
    policy: PasswordPolicy
    timestamp: str

    def to_dict(self) -> dict:
        """Return a dictionary representation (password excluded for safety)."""
        return {
            "entropy_bits": self.entropy_bits,
            "length": self.length,
            "policy": {
                "min_length": self.policy.min_length,
                "max_length": self.policy.max_length,
                "require_uppercase": self.policy.require_uppercase,
                "require_lowercase": self.policy.require_lowercase,
                "require_digits": self.policy.require_digits,
                "require_symbols": self.policy.require_symbols,
                "min_categories": self.policy.min_categories,
                "exclude_ambiguous": self.policy.exclude_ambiguous,
            },
            "timestamp": self.timestamp,
        }


class PasswordGenerator:
    """Service for generating cryptographically secure passwords.

    All randomness is sourced from ``secrets`` and ``secrets.SystemRandom``.
    The ``random`` module is never used for security-sensitive operations.
    """

    def __init__(self, policy: PasswordPolicy | None = None) -> None:
        """Initialize the generator with a policy.

        Args:
            policy: The password policy to use. Defaults to PasswordPolicy.default().
        """
        self._policy = policy or PasswordPolicy.default()
        self._rng = secrets.SystemRandom()

    @property
    def policy(self) -> PasswordPolicy:
        """Return the active password policy."""
        return self._policy

    @policy.setter
    def policy(self, value: PasswordPolicy) -> None:
        """Set the password policy."""
        self._policy = value

    def _build_character_pool(self) -> str:
        """Build the effective character pool from the active policy."""
        return pool_chars_for_policy(
            require_uppercase=self._policy.require_uppercase,
            require_lowercase=self._policy.require_lowercase,
            require_digits=self._policy.require_digits,
            require_symbols=self._policy.require_symbols,
            exclude_ambiguous=self._policy.exclude_ambiguous,
            excluded_characters=self._policy.excluded_characters,
        )

    def _select_required_characters(
        self, pool: str, required_chars: list[str]
    ) -> list[str]:
        """Select one character from each required category using secrets."""
        selected: list[str] = []
        category_pools = {
            "uppercase": UPPERCASE,
            "lowercase": LOWERCASE,
            "digits": DIGITS,
            "symbols": SYMBOLS,
        }
        category_flags = [
            (self._policy.require_uppercase, "uppercase"),
            (self._policy.require_lowercase, "lowercase"),
            (self._policy.require_digits, "digits"),
            (self._policy.require_symbols, "symbols"),
        ]
        excluded = set(self._policy.excluded_characters)
        if self._policy.exclude_ambiguous:
            excluded |= set(DEFAULT_AMBIGUOUS)

        for required, name in category_flags:
            if not required:
                continue
            # Filter category pool by exclusions
            available = "".join(c for c in category_pools[name] if c not in excluded)
            if not available:
                raise ValidationError(
                    f"No available characters for required category '{name}' "
                    "after applying exclusions"
                )
            selected.append(secrets.choice(available))

        return selected

    def generate(self, length: int | None = None) -> GeneratedPassword:
        """Generate a cryptographically secure password.

        Guarantees that every selected character category is represented
        at least once, then fills remaining positions from the pool and
        securely shuffles the result to avoid predictable placement.

        Args:
            length: Desired password length. Uses policy min_length if None.

        Returns:
            GeneratedPassword containing the password and metadata.

        Raises:
            ValidationError: If length is invalid or pool is empty.
        """
        if length is None:
            length = self._policy.min_length

        validate_length(
            length,
            min_length=self._policy.min_length,
            max_length=self._policy.max_length,
            field_name="length",
        )

        pool = self._build_character_pool()
        validate_character_pool(pool, "character pool")

        required_chars = self._select_required_characters(pool, [])
        required_count = len(required_chars)

        if length < required_count:
            raise ValidationError(
                f"Length ({length}) is too small to guarantee all "
                f"{required_count} required character categories"
            )

        # Fill remaining positions from the full pool
        remaining = length - required_count
        password_chars = list(required_chars)
        for _ in range(remaining):
            password_chars.append(secrets.choice(pool))

        # Securely shuffle to avoid predictable category placement
        self._rng.shuffle(password_chars)

        password = "".join(password_chars)

        # Calculate entropy using a theoretical search-space bound that
        # accounts for forced character-category inclusion. This is not
        # exact Shannon entropy: the generation algorithm does not produce
        # a uniform distribution over all valid strings.
        pool_size = pool_size_for_policy(
            require_uppercase=self._policy.require_uppercase,
            require_lowercase=self._policy.require_lowercase,
            require_digits=self._policy.require_digits,
            require_symbols=self._policy.require_symbols,
            exclude_ambiguous=self._policy.exclude_ambiguous,
            excluded_characters=self._policy.excluded_characters,
        )

        category_sizes = category_pool_sizes_for_policy(
            require_uppercase=self._policy.require_uppercase,
            require_lowercase=self._policy.require_lowercase,
            require_digits=self._policy.require_digits,
            require_symbols=self._policy.require_symbols,
            exclude_ambiguous=self._policy.exclude_ambiguous,
            excluded_characters=self._policy.excluded_characters,
        )

        from datetime import datetime, timezone

        entropy_result = calculate_password_entropy_bound(
            length=length,
            total_pool_size=pool_size,
            category_pool_sizes=category_sizes,
        )
        return GeneratedPassword(
            password=password,
            entropy_bits=entropy_result.bits,
            length=length,
            policy=self._policy,
            timestamp=datetime.now(timezone.utc).isoformat(),
        )

    def generate_multiple(self, count: int, length: int | None = None) -> list[GeneratedPassword]:
        """Generate multiple passwords.

        Args:
            count: Number of passwords to generate.
            length: Length for each password.

        Returns:
            List of GeneratedPassword instances.

        Raises:
            ValidationError: If count is invalid.
        """
        validate_positive_integer(count, "count", minimum=1)
        if count > 100:
            raise ValidationError("count must not exceed 100")
        return [self.generate(length=length) for _ in range(count)]

    def validate_password_against_policy(self, password: str) -> list[str]:
        """Check whether a password satisfies the active policy.

        Returns a list of violation messages (empty if compliant).
        """
        violations: list[str] = []

        if len(password) < self._policy.min_length:
            violations.append(
                f"Password length ({len(password)}) is below minimum ({self._policy.min_length})"
            )
        if len(password) > self._policy.max_length:
            violations.append(
                f"Password length ({len(password)}) exceeds maximum ({self._policy.max_length})"
            )

        if self._policy.require_uppercase and not any(c.isupper() for c in password):
            violations.append("Password must contain at least one uppercase letter")
        if self._policy.require_lowercase and not any(c.islower() for c in password):
            violations.append("Password must contain at least one lowercase letter")
        if self._policy.require_digits and not any(c.isdigit() for c in password):
            violations.append("Password must contain at least one digit")
        if self._policy.require_symbols and not any(
            c in string.punctuation for c in password
        ):
            violations.append("Password must contain at least one special character")

        if self._policy.excluded_characters:
            for c in self._policy.excluded_characters:
                if c in password:
                    violations.append(
                        f"Password contains excluded character: {c!r}"
                    )

        return violations
