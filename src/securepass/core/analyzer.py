"""Password strength analyzer for SecurePass.

Evaluates passwords against common weakness patterns and estimates
theoretical search-space entropy. All analysis is local; passwords are
never transmitted or logged.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from securepass.core.entropy import (
    DIGITS,
    LOWERCASE,
    SYMBOLS,
    UPPERCASE,
    calculate_password_entropy,
)


@dataclass(frozen=True)
class AnalysisResult:
    """Result of a password strength analysis.

    Attributes:
        password: The analyzed password (kept in memory only, never logged).
        length: Password length in characters.
        entropy_bits: Estimated theoretical entropy in bits.
        character_pool_size: Size of the character pool present.
        has_uppercase: Whether uppercase letters are present.
        has_lowercase: Whether lowercase letters are present.
        has_digits: Whether digits are present.
        has_symbols: Whether symbols are present.
        category_count: Number of character categories present.
        strength: Strength classification string.
        weaknesses: List of observed weakness descriptions.
        score: Numeric score from 0 to 100.
        assumptions: Human-readable description of entropy assumptions.
    """

    password: str
    length: int
    entropy_bits: float
    character_pool_size: int
    has_uppercase: bool
    has_lowercase: bool
    has_digits: bool
    has_symbols: bool
    category_count: int
    strength: str
    weaknesses: list[str] = field(default_factory=list)
    score: float = 0.0
    assumptions: str = ""

    def to_dict(self) -> dict:
        """Return a dictionary representation without exposing the password."""
        return {
            "length": self.length,
            "entropy_bits": self.entropy_bits,
            "character_pool_size": self.character_pool_size,
            "has_uppercase": self.has_uppercase,
            "has_lowercase": self.has_lowercase,
            "has_digits": self.has_digits,
            "has_symbols": self.has_symbols,
            "category_count": self.category_count,
            "strength": self.strength,
            "weaknesses": self.weaknesses,
            "score": self.score,
            "assumptions": self.assumptions,
        }


class PasswordAnalyzer:
    """Service for analyzing password strength locally."""

    # Common weak passwords (small local dictionary)
    COMMON_PASSWORDS = frozenset({
        "password", "123456", "123456789", "12345678", "12345", "1234567",
        "1234567890", "qwerty", "abc123", "password1", "admin", "root",
        "letmein", "welcome", "monkey", "dragon", "master", "login",
        "password123", "111111", "000000", "123123", "admin123",
        "password!", "Password1", "P@ssw0rd", "iloveyou", "football",
        "baseball", "superman", "batman", "trustno1", "sunshine",
    })

    # Sequential character patterns (forward and backward)
    SEQUENCES = (
        "abcdefghijklmnopqrstuvwxyz",
        "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
        "0123456789",
        "9876543210",
        "zyxwvutsrqponmlkjihgfedcba",
        "ZYXWVUTSRQPONMLKJIHGFEDCBA",
    )

    def __init__(self) -> None:
        """Initialize the analyzer."""
        self._common_passwords = self.COMMON_PASSWORDS

    def analyze(self, password: str) -> AnalysisResult:
        """Analyze a password and return a strength result.

        Args:
            password: The password to analyze.

        Returns:
            AnalysisResult with entropy, weaknesses, and classification.
        """
        length = len(password)
        weaknesses: list[str] = []

        # Character category detection
        has_uppercase = any(c in UPPERCASE for c in password)
        has_lowercase = any(c in LOWERCASE for c in password)
        has_digits = any(c in DIGITS for c in password)
        has_symbols = any(c in SYMBOLS for c in password)
        category_count = sum([has_uppercase, has_lowercase, has_digits, has_symbols])

        # Character pool: union of categories present
        pool_chars: set[str] = set()
        if has_uppercase:
            pool_chars.update(UPPERCASE)
        if has_lowercase:
            pool_chars.update(LOWERCASE)
        if has_digits:
            pool_chars.update(DIGITS)
        if has_symbols:
            pool_chars.update(SYMBOLS)
        character_pool_size = len(pool_chars) if pool_chars else 1

        # Entropy calculation
        if length > 0 and character_pool_size > 0:
            entropy_result = calculate_password_entropy(
                length=length,
                character_pool_size=character_pool_size,
            )
            entropy_bits = entropy_result.bits
            assumptions = entropy_result.assumptions
        else:
            entropy_bits = 0.0
            assumptions = "Empty password; no entropy."

        # Weakness detection
        weaknesses.extend(
            self._detect_weaknesses(
                password,
                length,
                has_uppercase,
                has_lowercase,
                has_digits,
                has_symbols,
            )
        )

        # Common password check
        if password.lower() in self._common_passwords:
            weaknesses.append("Password appears in a common weak-password list")
            entropy_bits = min(entropy_bits, 10.0)  # cap entropy for known weak passwords

        # Length-based weaknesses
        if length < 8:
            weaknesses.append("Password is shorter than 8 characters")
        if length < 12:
            weaknesses.append("Password is shorter than recommended 12 characters")

        # Category diversity
        if category_count < 2:
            weaknesses.append("Password uses fewer than 2 character categories")

        # Score calculation (0-100)
        score = self._calculate_score(
            length, entropy_bits, category_count, weaknesses, has_symbols
        )

        # Strength classification
        strength = self._classify(score, entropy_bits)

        return AnalysisResult(
            password=password,
            length=length,
            entropy_bits=entropy_bits,
            character_pool_size=character_pool_size,
            has_uppercase=has_uppercase,
            has_lowercase=has_lowercase,
            has_digits=has_digits,
            has_symbols=has_symbols,
            category_count=category_count,
            strength=strength,
            weaknesses=weaknesses,
            score=score,
            assumptions=assumptions,
        )

    def _detect_weaknesses(
        self,
        password: str,
        length: int,
        has_uppercase: bool,
        has_lowercase: bool,
        has_digits: bool,
        has_symbols: bool,
    ) -> list[str]:
        """Detect pattern-based weaknesses in a password."""
        weaknesses: list[str] = []

        # Repeated characters (3+ identical in a row)
        for i in range(len(password) - 2):
            if password[i] == password[i + 1] == password[i + 2]:
                weaknesses.append(f"Repeated character sequence: {password[i] * 3}")
                break

        # Sequential characters (3+ in a row from known sequences)
        for seq in self.SEQUENCES:
            for i in range(len(password) - 2):
                window = password[i : i + 3]
                if window in seq:
                    weaknesses.append(f"Sequential characters: {window}")
                    break
            if weaknesses and "Sequential characters" in weaknesses[-1]:
                break

        # All same case
        if has_uppercase and not has_lowercase and length > 1:
            if all(c in UPPERCASE or c in DIGITS or c in SYMBOLS for c in password):
                weaknesses.append("No lowercase letters used")
        if has_lowercase and not has_uppercase and length > 1:
            if all(c in LOWERCASE or c in DIGITS or c in SYMBOLS for c in password):
                weaknesses.append("No uppercase letters used")

        # Only digits
        if has_digits and not has_uppercase and not has_lowercase and not has_symbols:
            weaknesses.append("Password contains only digits")

        # Only letters
        if (has_uppercase or has_lowercase) and not has_digits and not has_symbols:
            weaknesses.append("Password contains only letters")

        return weaknesses

    def _calculate_score(
        self,
        length: int,
        entropy_bits: float,
        category_count: int,
        weaknesses: list[str],
        has_symbols: bool,
    ) -> float:
        """Calculate a 0-100 strength score."""
        score = 0.0

        # Length component (0-30)
        if length >= 16:
            score += 30
        elif length >= 12:
            score += 24
        elif length >= 10:
            score += 18
        elif length >= 8:
            score += 12
        elif length >= 6:
            score += 6
        else:
            score += length * 1.5

        # Entropy component (0-30)
        if entropy_bits >= 128:
            score += 30
        elif entropy_bits >= 80:
            score += 24
        elif entropy_bits >= 60:
            score += 18
        elif entropy_bits >= 40:
            score += 12
        elif entropy_bits >= 28:
            score += 8
        else:
            score += entropy_bits * 0.3

        # Category diversity (0-25)
        score += category_count * 6.25
        if has_symbols:
            score += 5  # bonus for symbols

        # Weakness penalties
        score -= len(weaknesses) * 6

        return max(0.0, min(100.0, score))

    def _classify(self, score: float, entropy_bits: float) -> str:
        """Classify strength based on score and entropy."""
        if score >= 80 and entropy_bits >= 60:
            return "Very Strong"
        if score >= 60 and entropy_bits >= 40:
            return "Strong"
        if score >= 40 and entropy_bits >= 28:
            return "Moderate"
        if score >= 20:
            return "Weak"
        return "Very Weak"

    def is_common_password(self, password: str) -> bool:
        """Check if a password is in the common weak-password list."""
        return password.lower() in self._common_passwords
