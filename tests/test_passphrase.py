"""Tests for the passphrase generator."""

from __future__ import annotations

import tempfile
from pathlib import Path

import pytest

from securepass.core.passphrase import GeneratedPassphrase, PassphraseGenerator
from securepass.core.validators import ValidationError


class TestPassphraseGeneratorInit:
    def test_default_wordlist(self):
        gen = PassphraseGenerator()
        assert gen.wordlist_size > 0

    def test_from_file(self):
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".txt", delete=False
        ) as f:
            f.write("apple\nbanana\ncherry\n")
            tmp = f.name
        try:
            gen = PassphraseGenerator.from_file(tmp)
            assert gen.wordlist_size == 3
        finally:
            Path(tmp).unlink()

    def test_from_file_missing(self):
        with pytest.raises(ValidationError):
            PassphraseGenerator.from_file("/nonexistent/wordlist.txt")

    def test_from_file_empty(self):
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".txt", delete=False
        ) as f:
            f.write("\n# comment\n\n")
            tmp = f.name
        try:
            with pytest.raises(ValidationError):
                PassphraseGenerator.from_file(tmp)
        finally:
            Path(tmp).unlink()


class TestGeneratePassphrase:
    def test_correct_word_count(self):
        gen = PassphraseGenerator()
        for count in [1, 3, 4, 6]:
            result = gen.generate(word_count=count)
            assert isinstance(result, GeneratedPassphrase)
            assert len(result.words) == count
            assert result.word_count == count

    def test_words_from_wordlist(self):
        gen = PassphraseGenerator()
        wordlist = set(gen._wordlist)
        result = gen.generate(word_count=5)
        for word in result.words:
            assert word in wordlist

    def test_separator(self):
        gen = PassphraseGenerator()
        result = gen.generate(word_count=3, separator="::")
        assert "::" in result.passphrase
        parts = result.passphrase.split("::")
        assert len(parts) == 3

    def test_empty_separator(self):
        gen = PassphraseGenerator()
        result = gen.generate(word_count=2, separator="")
        assert result.passphrase == "".join(result.words)

    def test_capitalization(self):
        gen = PassphraseGenerator()
        result = gen.generate(word_count=3, capitalize=True)
        for word in result.words:
            assert word[0].isupper()

    def test_add_numbers(self):
        gen = PassphraseGenerator()
        result = gen.generate(word_count=3, add_numbers=True)
        for word in result.words:
            assert word[-1].isdigit()

    def test_invalid_word_count(self):
        gen = PassphraseGenerator()
        with pytest.raises(ValidationError):
            gen.generate(word_count=0)
        with pytest.raises(ValidationError):
            gen.generate(word_count=21)

    def test_entropy_positive(self):
        gen = PassphraseGenerator()
        result = gen.generate(word_count=4)
        assert result.entropy_bits > 0

    def test_independence(self):
        gen = PassphraseGenerator()
        r1 = gen.generate(word_count=4)
        r2 = gen.generate(word_count=4)
        assert r1.passphrase != r2.passphrase  # virtually guaranteed

    def test_wordlist_not_empty(self):
        gen = PassphraseGenerator()
        assert gen.wordlist_size > 100
