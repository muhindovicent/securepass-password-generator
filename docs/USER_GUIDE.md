# SecurePass User Guide

## Overview

SecurePass is a desktop application for generating secure passwords and
memorable passphrases. All operations are local - nothing is stored,
transmitted, or logged.

## Getting Started

### Launch

```bash
python -m securepass
```

### Interface

The application has a sidebar with six sections:

1. **Dashboard** - Welcome, quick actions, privacy statement
2. **Password Generator** - Generate custom passwords
3. **Passphrase Generator** - Generate memorable word-based passphrases
4. **Password Analyzer** - Analyze password strength
5. **Settings** - Configure preferences
6. **About SecurePass** - Version, technologies, security principles

## Generating a Password

1. Click **Password Generator** in the sidebar
2. Set the password length using the slider or input box
3. Select character categories: Uppercase, Lowercase, Numbers, Symbols
4. Optionally check **Exclude ambiguous characters** (removes i, l, 1, L, o, 0, O)
5. Optionally enter custom characters to exclude
6. Click **Generate Password**
7. The password appears in the output field with strength and entropy indicators
8. Click **Copy** to copy to the clipboard
9. Click **Clear** to remove the password from the display

## Generating a Passphrase

1. Click **Passphrase Generator** in the sidebar
2. Select the number of words (3, 4, 5, or 6)
3. Choose a separator: hyphen, space, underscore, dot, plus, or none
4. Optionally check **Capitalize first letter of each word**
5. Optionally check **Add a random digit to each word**
6. Click **Generate Passphrase**
7. Click **Copy** to copy to the clipboard
8. Click **Clear** to remove the passphrase

## Analyzing a Password

1. Click **Password Analyzer** in the sidebar
2. Type or paste a password into the input field
3. Click **Analyze** (analysis is manual - never automatic while typing)
4. View results:
   - **Strength classification**: Very Weak, Weak, Moderate, Strong, Very Strong
   - **Estimated entropy**: Theoretical search-space bound in bits
   - **Character composition**: Which categories are present
   - **Weakness observations**: Detected issues (repeated chars, sequences, etc.)
5. Toggle **Show password** to reveal/hide the input
6. Click **Clear Input** to remove the password

> **Note**: Analysis is local only. Your password is never transmitted or logged.

## Settings

1. Click **Settings** in the sidebar
2. Configure default generation preferences
3. Set clipboard auto-clear delay (0 = disabled, best-effort only)
4. Select theme (dark/light)
5. Click **Save Settings**
6. Click **Reset to Defaults** to restore factory settings

> Settings persist non-sensitive preferences only. Passwords are never saved.

## About

Click **About SecurePass** for version information, technologies used,
security principles, and the GitHub repository link.

## Security Best Practices

- Use 16+ characters for important accounts
- Include multiple character categories
- Avoid dictionary words and common patterns in passwords
- Use passphrases for memorable master passwords
- Clear the clipboard after copying sensitive passwords
- Understand that clipboard clearing is best-effort

## Limitations

- Entropy estimates are theoretical, not guarantees of actual security
- Clipboard clearing may not work with all clipboard managers
- No password vault or history feature (by design)
