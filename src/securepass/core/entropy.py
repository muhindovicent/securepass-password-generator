"""Entropy and strength estimation for SecurePass.

All entropy values are *theoretical search-space* estimates based on the
character set size and password length. They are NOT measurements of
actual guessing resistance for human-chosen passwords.

See docs/SECURITY.md for the documented assumptions and limitations.
"""

from __future__ import annotations

import math
import string
from dataclasses import dataclass


@dataclass(frozen=True)
class EntropyResult:
    """Result of an entropy calculation.

    Attributes:
        bits: Estimated entropy in bits (log2 of search space size).
        search_space_size: Total number of possible passwords.
        character_pool_size: Size of the character pool used.
        length: Password length.
        assumptions: Human-readable description of assumptions.
    """

    bits: float
    search_space_size: int
    character_pool_size: int
    length: int
    assumptions: str

    @property
    def classification(self) -> str:
        """Classify entropy strength (theoretical only)."""
        if self.bits < 28:
            return "Very Weak"
        if self.bits < 36:
            return "Weak"
        if self.bits < 60:
            return "Moderate"
        if self.bits < 128:
            return "Strong"
        return "Very Strong"


def calculate_password_entropy(
    length: int,
    character_pool_size: int,
    assumptions: str | None = None,
) -> EntropyResult:
    """Calculate theoretical search-space entropy for a password.

    Formula: entropy_bits = length * log2(character_pool_size)
    search_space_size = character_pool_size ** length

    This is a theoretical bound assuming uniform random selection from the
    pool. It does not account for pattern-based attacks, dictionary attacks,
    or human password selection behavior.

    Args:
        length: Password length in characters.
        character_pool_size: Size of the character pool.
        assumptions: Optional description of assumptions.

    Returns:
        EntropyResult with bits, search space size, and classification.
    """
    if length < 1:
        raise ValueError("length must be >= 1")
    if character_pool_size < 1:
        raise ValueError("character_pool_size must be >= 1")

    bits = length * math.log2(character_pool_size)
    search_space_size = character_pool_size ** length

    if assumptions is None:
        assumptions = (
            f"Assumes uniform random selection from a pool of "
            f"{character_pool_size} characters over {length} positions. "
            "Does not account for pattern, dictionary, or human-selection attacks."
        )

    return EntropyResult(
        bits=bits,
        search_space_size=search_space_size,
        character_pool_size=character_pool_size,
        length=length,
        assumptions=assumptions,
    )


def calculate_passphrase_entropy(
    word_count: int,
    wordlist_size: int,
    separator_options: int = 1,
    capitalization_options: int = 2,
    number_options: int = 1,
    assumptions: str | None = None,
) -> EntropyResult:
    """Calculate theoretical entropy for a passphrase.

    Formula: entropy_bits = log2(wordlist_size ** word_count *
        separator_options * capitalization_options * number_options)

    Args:
        word_count: Number of words in the passphrase.
        wordlist_size: Size of the wordlist.
        separator_options: Number of separator choices.
        capitalization_options: Number of capitalization choices.
        number_options: Number of numeric addition choices.
        assumptions: Optional description of assumptions.

    Returns:
        EntropyResult with bits and classification.
    """
    if word_count < 1:
        raise ValueError("word_count must be >= 1")
    if wordlist_size < 1:
        raise ValueError("wordlist_size must be >= 1")

    search_space_size = (
        wordlist_size ** word_count
        * separator_options
        * capitalization_options
        * number_options
    )
    bits = math.log2(search_space_size)
    length = word_count  # treated as "length" in word units

    if assumptions is None:
        assumptions = (
            f"Assumes {word_count} words independently selected from a "
            f"wordlist of {wordlist_size} words. Multipliers for separators, "
            "capitalization, and numbers are applied as independent choices."
        )

    return EntropyResult(
        bits=bits,
        search_space_size=search_space_size,
        character_pool_size=wordlist_size,
        length=length,
        assumptions=assumptions,
    )


# Common character pools
UPPERCASE = string.ascii_uppercase
LOWERCASE = string.ascii_lowercase
DIGITS = string.digits
SYMBOLS = string.punctuation
AMBIGUOUS = "il1Lo0O"


def pool_size_for_policy(
    require_uppercase: bool,
    require_lowercase: bool,
    require_digits: bool,
    require_symbols: bool,
    exclude_ambiguous: bool = True,
    excluded_characters: str = "",
) -> int:
    """Calculate the effective character pool size for a policy.

    Args:
        require_uppercase: Include uppercase letters.
        require_lowercase: Include lowercase letters.
        require_digits: Include digits.
        require_symbols: Include punctuation symbols.
        exclude_ambiguous: Remove ambiguous characters.
        excluded_characters: Additional characters to exclude.

    Returns:
        Size of the effective character pool.
    """
    pool_chars: set[str] = set()
    if require_uppercase:
        pool_chars.update(UPPERCASE)
    if require_lowercase:
        pool_chars.update(LOWERCASE)
    if require_digits:
        pool_chars.update(DIGITS)
    if require_symbols:
        pool_chars.update(SYMBOLS)

    if exclude_ambiguous:
        pool_chars -= set(AMBIGUOUS)
    if excluded_characters:
        pool_chars -= set(excluded_characters)

    return len(pool_chars)


def pool_chars_for_policy(
    require_uppercase: bool,
    require_lowercase: bool,
    require_digits: bool,
    require_symbols: bool,
    exclude_ambiguous: bool = True,
    excluded_characters: str = "",
) -> str:
    """Return the effective character pool as a string."""
    pool_chars: set[str] = set()
    if require_uppercase:
        pool_chars.update(UPPERCASE)
    if require_lowercase:
        pool_chars.update(LOWERCASE)
    if require_digits:
        pool_chars.update(DIGITS)
    if require_symbols:
        pool_chars.update(SYMBOLS)

    if exclude_ambiguous:
        pool_chars -= set(AMBIGUOUS)
    if excluded_characters:
        pool_chars -= set(excluded_characters)

    return "".join(sorted(pool_chars))
