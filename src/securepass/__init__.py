"""SecurePass - Cryptographically secure desktop password generator and security analyzer.

SecurePass generates strong passwords and memorable passphrases using
cryptographically secure randomness (the `secrets` module). It never stores,
transmits, or logs generated passwords.

Security notice:
    This application does not create a password vault, does not transmit
    passwords to external services, and does not log generated passwords.
    Estimated entropy values are theoretical search-space bounds, not
    guarantees of actual guessing resistance.
"""

__version__ = "1.0.0-beta.1"
__author__ = "Vincent Muhindovic"
__description__ = "Secure Password Generator & Security Analyzer"
