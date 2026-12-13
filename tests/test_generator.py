"""Tests for the cryptographically secure password generator."""

from __future__ import annotations

import string

import pytest

from securepass.core.generator import GeneratedPassword, PasswordGenerator
from securepass.core.policies import PasswordPolicy
from securepass.core.validators import ValidationError


class TestPasswordGeneratorInit:
    def test_default_policy(self):
        gen = PasswordGenerator()
        assert isinstance(gen.policy, PasswordPolicy)

    def test_custom_policy(self):
        policy = PasswordPolicy(min_length=8, max_length=32)
        gen = PasswordGenerator(policy=policy)
        assert gen.policy.min_length == 8


class TestGenerate:
    def test_default_generation(self):
        gen = PasswordGenerator()
        result = gen.generate()
        assert isinstance(result, GeneratedPassword)
        assert len(result.password) >= gen.policy.min_length
        assert len(result.password) <= gen.policy.max_length
        assert result.entropy_bits > 0
        assert result.length == len(result.password)

    def test_custom_length(self):
        gen = PasswordGenerator()
        result = gen.generate(length=20)
        assert len(result.password) == 20

    def test_all_character_categories_represented(self):
        gen = PasswordGenerator(policy=PasswordPolicy.strong())
        for _ in range(20):
            result = gen.generate(length=32)
            pw = result.password
            assert any(c.isupper() for c in pw)
            assert any(c.islower() for c in pw)
            assert any(c.isdigit() for c in pw)
            assert any(c in string.punctuation for c in pw)

    def test_ambiguous_excluded(self):
        gen = PasswordGenerator(
            policy=PasswordPolicy(exclude_ambiguous=True, excluded_characters="")
        )
        ambiguous = set("il1Lo0O")
        for _ in range(10):
            result = gen.generate(length=50)
            assert not (set(result.password) & ambiguous)

    def test_custom_exclusions(self):
        gen = PasswordGenerator(
            policy=PasswordPolicy(excluded_characters="abc!")
        )
        result = gen.generate(length=30)
        assert not any(c in result.password for c in "abc!")

    def test_invalid_length_below_min(self):
        gen = PasswordGenerator(policy=PasswordPolicy(min_length=16))
        with pytest.raises(ValidationError):
            gen.generate(length=8)

    def test_invalid_length_above_max(self):
        gen = PasswordGenerator(policy=PasswordPolicy(max_length=20))
        with pytest.raises(ValidationError):
            gen.generate(length=50)

    def test_no_categories_selected(self):
        """No categories selected should fail policy validation."""
        with pytest.raises(ValidationError):
            PasswordPolicy(
                require_uppercase=False,
                require_lowercase=False,
                require_digits=False,
                require_symbols=False,
                min_categories=1,
            )

    def test_length_too_small_for_categories(self):
        gen = PasswordGenerator(policy=PasswordPolicy(min_categories=4))
        with pytest.raises(ValidationError):
            gen.generate(length=2)

    def test_password_not_in_repr(self):
        gen = PasswordGenerator()
        result = gen.generate()
        # The password should not appear in repr or str of metadata
        assert result.password not in str(result.to_dict())

    def test_generate_multiple(self):
        gen = PasswordGenerator()
        results = gen.generate_multiple(5, length=16)
        assert len(results) == 5
        passwords = [r.password for r in results]
        assert len(set(passwords)) == 5  # all unique (virtually guaranteed)

    def test_generate_multiple_invalid_count(self):
        gen = PasswordGenerator()
        with pytest.raises(ValidationError):
            gen.generate_multiple(0)
        with pytest.raises(ValidationError):
            gen.generate_multiple(101)

    def test_uses_secrets_not_random(self):
        import securepass.core.generator as gen_module

        source = gen_module.__file__
        assert source is not None
        with open(source) as f:
            code = f.read()
        assert "import random" not in code
        assert "random." not in code


class TestValidatePasswordAgainstPolicy:
    def test_compliant(self):
        gen = PasswordGenerator(policy=PasswordPolicy.strong())
        result = gen.generate(length=20)
        violations = gen.validate_password_against_policy(result.password)
        assert violations == []

    def test_too_short(self):
        gen = PasswordGenerator(policy=PasswordPolicy(min_length=16))
        violations = gen.validate_password_against_policy("short")
        assert any("below minimum" in v for v in violations)

    def test_missing_uppercase(self):
        gen = PasswordGenerator(
            policy=PasswordPolicy(
                require_uppercase=True,
                require_lowercase=False,
                require_digits=False,
                require_symbols=False,
                min_categories=1,
            )
        )
        violations = gen.validate_password_against_policy("password123!")
        assert any("uppercase" in v for v in violations)
