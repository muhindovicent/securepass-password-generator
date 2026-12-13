"""Tests for entropy calculations."""

from __future__ import annotations

import math

import pytest

from securepass.core.entropy import (
    calculate_passphrase_entropy,
    calculate_password_entropy,
    calculate_password_entropy_constrained,
    category_pool_sizes_for_policy,
    pool_chars_for_policy,
    pool_size_for_policy,
)


class TestCalculatePasswordEntropy:
    def test_basic(self):
        result = calculate_password_entropy(length=8, character_pool_size=26)
        assert result.bits == 8 * math.log2(26)
        assert result.search_space_size == 26 ** 8
        assert result.length == 8
        assert result.character_pool_size == 26

    def test_classification_very_weak(self):
        result = calculate_password_entropy(length=4, character_pool_size=10)
        assert result.classification == "Very Weak"

    def test_classification_very_strong(self):
        result = calculate_password_entropy(length=20, character_pool_size=94)
        assert result.classification == "Very Strong"

    def test_invalid_length(self):
        with pytest.raises(ValueError):
            calculate_password_entropy(length=0, character_pool_size=26)

    def test_invalid_pool(self):
        with pytest.raises(ValueError):
            calculate_password_entropy(length=8, character_pool_size=0)

    def test_assumptions_documented(self):
        result = calculate_password_entropy(length=8, character_pool_size=26)
        assert "uniform random" in result.assumptions.lower()


class TestCalculatePassphraseEntropy:
    def test_basic(self):
        result = calculate_passphrase_entropy(
            word_count=4, wordlist_size=2048, capitalization_options=1
        )
        expected = 4 * math.log2(2048)
        assert result.bits == expected
        assert result.search_space_size == 2048 ** 4

    def test_with_multipliers(self):
        result = calculate_passphrase_entropy(
            word_count=3, wordlist_size=1000,
            separator_options=5, capitalization_options=2, number_options=10,
        )
        expected = math.log2(1000 ** 3 * 5 * 2 * 10)
        assert result.bits == expected

    def test_invalid_word_count(self):
        with pytest.raises(ValueError):
            calculate_passphrase_entropy(word_count=0, wordlist_size=100)


class TestPoolFunctions:
    def test_all_categories(self):
        size = pool_size_for_policy(True, True, True, True)
        assert size > 60  # 26+26+10+32 minus ambiguous

    def test_digits_only(self):
        size = pool_size_for_policy(False, False, True, False, exclude_ambiguous=False)
        assert size == 10

    def test_no_categories(self):
        size = pool_size_for_policy(False, False, False, False)
        assert size == 0

    def test_exclude_ambiguous(self):
        size_all = pool_size_for_policy(True, True, True, True, exclude_ambiguous=True)
        size_keep = pool_size_for_policy(True, True, True, True, exclude_ambiguous=False)
        assert size_all < size_keep

    def test_pool_chars_return_string(self):
        chars = pool_chars_for_policy(False, False, True, False, exclude_ambiguous=False)
        assert chars == "0123456789"

    def test_excluded_characters(self):
        size = pool_size_for_policy(True, True, True, True, excluded_characters="aA1!")
        size_full = pool_size_for_policy(True, True, True, True, excluded_characters="")
        assert size < size_full


class TestCalculatePasswordEntropyConstrained:
    def test_no_categories_reduces_to_unconstrained(self):
        result = calculate_password_entropy_constrained(
            length=4, total_pool_size=26, category_pool_sizes=[]
        )
        assert result.search_space_size == 26 ** 4
        assert result.bits == 4 * math.log2(26)
        assert result.constrained is True

    def test_single_category_constraint(self):
        # length=2, pool=10, one category of size 5
        # count = 10^2 - (10-5)^2 = 100 - 25 = 75
        result = calculate_password_entropy_constrained(
            length=2, total_pool_size=10, category_pool_sizes=[5]
        )
        assert result.search_space_size == 75
        assert abs(result.bits - math.log2(75)) < 1e-10
        assert result.constrained is True

    def test_two_category_constraint(self):
        # length=2, pool=10, categories of size 3 and 4
        # count = 10^2 - (10-3)^2 - (10-4)^2 + (10-3-4)^2
        # = 100 - 49 - 36 + 9 = 24
        result = calculate_password_entropy_constrained(
            length=2, total_pool_size=10, category_pool_sizes=[3, 4]
        )
        assert result.search_space_size == 24
        assert abs(result.bits - math.log2(24)) < 1e-10

    def test_constrained_less_than_unconstrained(self):
        constrained = calculate_password_entropy_constrained(
            length=8, total_pool_size=94,
            category_pool_sizes=[26, 26, 10, 32],
        )
        unconstrained = calculate_password_entropy(
            length=8, character_pool_size=94,
        )
        assert constrained.bits < unconstrained.bits
        assert constrained.search_space_size < unconstrained.search_space_size

    def test_invalid_length(self):
        with pytest.raises(ValueError):
            calculate_password_entropy_constrained(
                length=0, total_pool_size=26, category_pool_sizes=[10]
            )

    def test_invalid_pool(self):
        with pytest.raises(ValueError):
            calculate_password_entropy_constrained(
                length=8, total_pool_size=0, category_pool_sizes=[10]
            )

    def test_assumptions_documented(self):
        result = calculate_password_entropy_constrained(
            length=8, total_pool_size=94, category_pool_sizes=[26, 26, 10, 32]
        )
        assert "inclusion-exclusion" in result.assumptions.lower()


class TestCategoryPoolSizes:
    def test_all_categories(self):
        sizes = category_pool_sizes_for_policy(True, True, True, True)
        assert len(sizes) == 4
        assert all(s > 0 for s in sizes)

    def test_digits_only(self):
        sizes = category_pool_sizes_for_policy(
            False, False, True, False, exclude_ambiguous=False
        )
        assert sizes == [10]

    def test_no_categories(self):
        sizes = category_pool_sizes_for_policy(False, False, False, False)
        assert sizes == []

    def test_exclude_ambiguous_reduces_sizes(self):
        sizes_keep = category_pool_sizes_for_policy(
            True, True, True, True, exclude_ambiguous=False
        )
        sizes_exclude = category_pool_sizes_for_policy(
            True, True, True, True, exclude_ambiguous=True
        )
        assert all(e <= k for e, k in zip(sizes_exclude, sizes_keep, strict=False))
        assert any(e < k for e, k in zip(sizes_exclude, sizes_keep, strict=False))

    def test_excluded_characters(self):
        sizes_full = category_pool_sizes_for_policy(
            True, True, True, True, excluded_characters=""
        )
        sizes_excl = category_pool_sizes_for_policy(
            True, True, True, True, excluded_characters="aA1!"
        )
        assert all(e <= f for e, f in zip(sizes_excl, sizes_full, strict=False))
        assert any(e < f for e, f in zip(sizes_excl, sizes_full, strict=False))

