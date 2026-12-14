"""Entropy and strength estimation for SecurePass.

All entropy values are *theoretical search-space* estimates. They are NOT
measurements of actual guessing resistance for human-chosen passwords.

See docs/SECURITY.md for the documented assumptions and limitations.
"""

from __future__ import annotations

import math
import string
from dataclasses import dataclass
from typing import Iterable


@dataclass(frozen=True)
class EntropyResult:
    """Result of an entropy calculation.

    All values are *theoretical search-space bounds*, not exact Shannon
    entropy. The generation algorithm does not produce a uniform
    distribution over all valid strings (it forces at least one
    character from each required category, then fills remaining
    positions and shuffles), so ``log2(valid_string_count)`` is not
    the true Shannon entropy of the output distribution.

    Attributes:
        bits: Estimated entropy in bits (log2 of search space size).
        search_space_size: Total number of possible passwords in the
            theoretical search space.
        character_pool_size: Size of the character pool used.
        length: Password length.
        assumptions: Human-readable description of assumptions.
        bound_type: Type of theoretical bound. One of "unconstrained"
            (assumes uniform independent selection) or
            "category_constraint_bound" (counts strings satisfying
            forced category inclusion via inclusion-exclusion).
    """

    bits: float
    search_space_size: int
    character_pool_size: int
    length: int
    assumptions: str
    bound_type: str = "unconstrained"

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
    pool with independent selection at each position. It does NOT account
    for the generator's forced character-category inclusion, nor for
    pattern-based attacks, dictionary attacks, or human password selection
    behavior. This value is an upper-bound estimate, not an exact count
    of the generator's possible outputs.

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
            "Does not account for forced category inclusion, pattern, "
            "dictionary, or human-selection attacks."
        )

    return EntropyResult(
        bits=bits,
        search_space_size=search_space_size,
        character_pool_size=character_pool_size,
        length=length,
        assumptions=assumptions,
        bound_type="unconstrained",
    )


def calculate_password_entropy_bound(
    length: int,
    total_pool_size: int,
    category_pool_sizes: Iterable[int],
    assumptions: str | None = None,
) -> EntropyResult:
    """Calculate a theoretical search-space bound for constrained generation.

    The generator guarantees at least one character from each required
    character category before filling remaining positions and shuffling.
    This constraint reduces the search space compared to unconstrained
    uniform selection.

    Uses the inclusion-exclusion principle to compute the number of
    strings of length *length* over an alphabet of size *total_pool_size*
    that contain at least one character from each category:

        count = sum_{S subseteq Categories} (-1)^|S| *
                (total_pool_size - sum_{c in S} |pool_c|)^length

    This is a *theoretical search-space bound*, not exact Shannon
    entropy. It counts valid output strings but does not establish that
    the generation algorithm produces every valid string uniformly. The
    actual generation algorithm selects required characters per category,
    fills remaining positions uniformly from the pool, then shuffles —
    producing a non-uniform distribution over valid strings.

    Args:
        length: Password length in characters.
        total_pool_size: Size of the full character pool.
        category_pool_sizes: Sizes of the character pools for each
            required category.
        assumptions: Optional description of assumptions.

    Returns:
        EntropyResult with bound bits, search space size, and
        bound_type="category_constraint_bound".

    Raises:
        ValueError: If length < 1 or total_pool_size < 1.
    """
    if length < 1:
        raise ValueError("length must be >= 1")
    if total_pool_size < 1:
        raise ValueError("total_pool_size must be >= 1")

    sizes = list(category_pool_sizes)
    num_categories = len(sizes)

    # Inclusion-exclusion over all subsets of required categories
    count = 0
    for subset_mask in range(1 << num_categories):
        excluded_size = 0
        bits_in_subset = 0
        for i in range(num_categories):
            if subset_mask & (1 << i):
                excluded_size += sizes[i]
                bits_in_subset += 1
        available = total_pool_size - excluded_size
        term = available ** length
        if bits_in_subset % 2 == 0:
            count += term
        else:
            count -= term

    if count < 1:
        # Fallback: no valid strings (should not happen with valid input)
        count = 1

    bits = math.log2(count)

    if assumptions is None:
        cats_desc = ", ".join(str(s) for s in sizes)
        assumptions = (
            f"Theoretical count of length-{length} strings over a pool of "
            f"{total_pool_size} characters that contain at least one "
            f"character from each required category (pool sizes: "
            f"{cats_desc}). Computed via inclusion-exclusion. This is a "
            "search-space bound, not exact Shannon entropy: it accounts "
            "for forced category inclusion but not for the non-uniform "
            "distribution produced by the generation algorithm, nor for "
            "pattern, dictionary, or human-selection attacks."
        )

    return EntropyResult(
        bits=bits,
        search_space_size=count,
        character_pool_size=total_pool_size,
        length=length,
        assumptions=assumptions,
        bound_type="category_constraint_bound",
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


def category_pool_sizes_for_policy(
    require_uppercase: bool,
    require_lowercase: bool,
    require_digits: bool,
    require_symbols: bool,
    exclude_ambiguous: bool = True,
    excluded_characters: str = "",
) -> list[int]:
    """Return the effective character pool size for each required category.

    Computes the size of each required category's pool after applying the
    same ambiguous-character and custom-exclusion filtering as the main
    pool. Ambiguous characters are removed from the category they belong
    to (e.g. ``i`` and ``l`` from lowercase, ``L`` from uppercase,
    ``1`` and ``0`` from digits).

    Args:
        require_uppercase: Include uppercase letters.
        require_lowercase: Include lowercase letters.
        require_digits: Include digits.
        require_symbols: Include punctuation symbols.
        exclude_ambiguous: Remove ambiguous characters.
        excluded_characters: Additional characters to exclude.

    Returns:
        List of pool sizes, one per required category, in the order
        uppercase, lowercase, digits, symbols.
    """
    excluded = set(excluded_characters)
    if exclude_ambiguous:
        excluded |= set(AMBIGUOUS)

    sizes: list[int] = []
    if require_uppercase:
        sizes.append(len(set(UPPERCASE) - excluded))
    if require_lowercase:
        sizes.append(len(set(LOWERCASE) - excluded))
    if require_digits:
        sizes.append(len(set(DIGITS) - excluded))
    if require_symbols:
        sizes.append(len(set(SYMBOLS) - excluded))
    return sizes

