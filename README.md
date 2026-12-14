# SecurePass - Secure Password Generator & Security Analyzer

SecurePass is a production-quality desktop application for generating
cryptographically secure passwords and memorable passphrases, with local
password strength analysis. Generated passwords never leave your device.

## Project Objective

Build a professional, portable desktop password generator that uses
cryptographically secure randomness to generate strong passwords and
memorable passphrases. This is a software engineering portfolio project
with security as the primary requirement.

## Main Features

- **Cryptographically secure password generation** using Python's `secrets`
  module (never `random`)
- **Customizable password length** (configurable min/max)
- **Character category selection**: uppercase, lowercase, digits, symbols
- **Exclusion of ambiguous characters** (i, l, 1, L, o, 0, O)
- **Custom character exclusions**
- **Guaranteed category representation** - every selected category appears
- **Secure shuffling** - no predictable character placement
- **Passphrase generation** from a local wordlist (2,048 words)
- **Password strength analysis** with theoretical search-space upper-bound entropy and weakness detection
- **Password policy configuration** and validation
- **Clipboard copy** with delayed best-effort clearing (configurable delay)
- **No password storage** - no vault, no history, no persistence
- **Modern dark-themed Tkinter GUI** with sidebar navigation
- **Local settings persistence** (non-sensitive preferences only)

## Technology Stack

- Python 3.12+
- Python `secrets` module (cryptographic randomness)
- Python `string` module
- Tkinter (desktop GUI)
- pytest + pytest-cov (testing)
- Ruff (linting)
- PyInstaller (Windows executable packaging)

## Architecture Overview

```
src/securepass/
├── __init__.py          # Package metadata
├── main.py              # Application entry point
├── core/
│   ├── __init__.py
│   ├── generator.py     # Cryptographically secure password generation
│   ├── passphrase.py    # Memorable passphrase generation
│   ├── analyzer.py      # Password strength & entropy analysis
│   ├── entropy.py       # Entropy calculation functions
│   ├── policies.py      # Password policy configuration
│   └── validators.py    # Input validation
├── data/
│   ├── __init__.py
│   └── wordlist.txt     # Local passphrase wordlist (2,048 words)
├── services/
│   ├── __init__.py
│   ├── clipboard.py     # Secure clipboard operations
│   └── settings.py      # Non-sensitive preference persistence
└── ui/
    ├── __init__.py
    ├── app.py           # Main application container
    ├── theme.py         # Dark professional theme
    ├── components.py    # Reusable UI components
    ├── dashboard.py     # Dashboard view
    ├── generator_view.py# Password generator view
    ├── passphrase_view.py # Passphrase generator view
    ├── analyzer_view.py # Password analyzer view
    ├── settings_view.py # Settings view
    └── about_view.py    # About view
```

## Installation

```bash
# Clone the repository
git clone https://github.com/muhindovicent/securepass-password-generator.git
cd securepass-password-generator

# Install in editable mode (for development)
pip install -e .

# Install dev dependencies
pip install pytest pytest-cov ruff
```

## How to Run the Application

```bash
# Run directly
python -m securepass

# Or use the installed script
securepass
```

## How to Generate Passwords

1. Launch the application
2. Navigate to "Password Generator" from the sidebar
3. Adjust the password length slider
4. Select character categories (uppercase, lowercase, digits, symbols)
5. Optionally exclude ambiguous characters or custom characters
6. Click "Generate Password"
7. Click "Copy" to copy to clipboard (best-effort clearing after delay)

## How to Generate Passphrases

1. Navigate to "Passphrase Generator" from the sidebar
2. Select the number of words (3-6)
3. Choose a separator (-, space, _, ., etc.)
4. Optionally enable capitalization or numeric additions
5. Click "Generate Passphrase"
6. Click "Copy" to copy to clipboard

## How to Analyze Passwords

1. Navigate to "Password Analyzer" from the sidebar
2. Enter a password in the input field
3. Click "Analyze" (analysis is manual - never automatic while typing)
4. View strength classification, entropy estimate, and weakness observations
5. Click "Clear Input" to remove the password

## Testing

```bash
# Run all tests
python -m pytest

# Run with coverage
python -m pytest --cov=src/securepass --cov-report=term-missing

# Run specific test file
python -m pytest tests/test_generator.py
```

## Security Principles

- Generated passwords remain on your device only
- No passwords are stored, logged, or transmitted
- Cryptographically secure randomness via `secrets` and `secrets.SystemRandom`
- Never uses Python's `random` module for security-sensitive operations
- Local entropy analysis only - no external API calls
- No password vault or synchronization service
- Best-effort delayed clipboard clearing after copy (not guaranteed;
  clipboard managers may retain copies)

## Privacy Statement

SecurePass does not collect, store, or transmit any user data.
Generated passwords and analyzed values exist only in application memory
and are never written to disk, logs, or network connections.

## Known Limitations

- Entropy estimates are theoretical search-space bounds, not guarantees
  of actual guessing resistance. Generated passwords use a constrained
  calculation (inclusion-exclusion) that accounts for forced
  character-category inclusion; analyzed passwords use an unconstrained
  upper-bound calculation.
- Passphrase capitalization is deterministic (`.capitalize()`) and does
  NOT add entropy. Only random word selection and optional random digits
  contribute to passphrase entropy.
- Clipboard clearing is best-effort; clipboard managers and other
  applications may retain copied content even after SecurePass clears
  the clipboard.
- Tkinter GUI requires a display (headless CI runs core tests only)
- Wordlist is 2,048 words; larger wordlists provide higher passphrase entropy
- Character-class analysis cannot establish whether a user-created
  password was generated randomly

## Future Improvements

- Larger, audited wordlist (e.g., full BIP39 English wordlist)
- Password strength history (local, opt-in)
- Additional export formats
- Command-line interface mode

## Feedback

Help make SecurePass better! Report bugs, suggest features, or share your experience:

- [Bug Report](https://github.com/muhindovicent/securepass-password-generator/issues/new?template=bug_report.md)
- [Feature Request](https://github.com/muhindovicent/securepass-password-generator/issues/new?template=feature_request.md)
- [General Feedback](https://github.com/muhindovicent/securepass-password-generator/issues/new?template=general_feedback.md)

**Do not include passwords, generated secrets, or screenshots containing secrets in issues.**

## License

MIT License

## Author and Repository

Vincent Muhindovic
https://github.com/muhindovicent/securepass-password-generator
