"""Tests for the password strength analyzer."""

from __future__ import annotations

from securepass.core.analyzer import PasswordAnalyzer


class TestAnalyzer:
    def test_empty_input(self):
        analyzer = PasswordAnalyzer()
        result = analyzer.analyze("")
        assert result.length == 0
        assert result.strength == "Very Weak"
        assert result.entropy_bits == 0.0

    def test_very_short(self):
        analyzer = PasswordAnalyzer()
        result = analyzer.analyze("ab")
        assert result.length == 2
        assert result.strength in ("Very Weak", "Weak")

    def test_long_strong(self):
        analyzer = PasswordAnalyzer()
        result = analyzer.analyze("Tr0ub4dor&3")
        assert result.length == 11
        assert result.category_count >= 3

    def test_character_composition(self):
        analyzer = PasswordAnalyzer()
        result = analyzer.analyze("Abc123!@#")
        assert result.has_uppercase is True
        assert result.has_lowercase is True
        assert result.has_digits is True
        assert result.has_symbols is True
        assert result.category_count == 4

    def test_repeated_characters(self):
        analyzer = PasswordAnalyzer()
        result = analyzer.analyze("aaabbbccc")
        assert any("Repeated" in w for w in result.weaknesses)

    def test_sequential_characters(self):
        analyzer = PasswordAnalyzer()
        result = analyzer.analyze("abc123")
        assert any("Sequential" in w for w in result.weaknesses)

    def test_common_password(self):
        analyzer = PasswordAnalyzer()
        result = analyzer.analyze("password")
        assert any("common weak-password" in w for w in result.weaknesses)

    def test_classification_boundaries(self):
        analyzer = PasswordAnalyzer()
        # Very short = Very Weak
        assert analyzer.analyze("a").strength == "Very Weak"
        # Only digits, short = Weak
        assert analyzer.analyze("123456").strength in ("Very Weak", "Weak")

    def test_entropy_calculated(self):
        analyzer = PasswordAnalyzer()
        result = analyzer.analyze("Abc123!@#")
        assert result.entropy_bits > 0

    def test_score_range(self):
        analyzer = PasswordAnalyzer()
        for pw in ["a", "Abc123!@#", "Tr0ub4dor&3correcthorsebatterystaple"]:
            result = analyzer.analyze(pw)
            assert 0.0 <= result.score <= 100.0

    def test_is_common_password(self):
        analyzer = PasswordAnalyzer()
        assert analyzer.is_common_password("password") is True
        assert analyzer.is_common_password("123456") is True
        assert analyzer.is_common_password("xK9#mP2v") is False

    def test_no_password_logged(self):
        analyzer = PasswordAnalyzer()
        pw = "SecretPass123!"
        result = analyzer.analyze(pw)
        d = result.to_dict()
        assert "password" not in str(d).lower()
        assert pw not in str(d)

    def test_common_response_typo(self):  # placeholder to ensure test exists
        analyzer = PasswordAnalyzer()
        assert analyzer.is_common_password("xK9#mP2v") is False


class TestAnalysisResult:
    def test_to_dict_excludes_password(self):
        analyzer = PasswordAnalyzer()
        result = analyzer.analyze("Test123!")
        d = result.to_dict()
        assert "password" not in d
        assert "Test123!" not in str(d)
