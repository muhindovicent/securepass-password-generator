"""Tests for entropy calculations."""

from __future__ import annotations

import math

import pytest

from securepass.core.entropy import (
    calculate_passphrase_entropy,
    calculate_password_entropy,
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
