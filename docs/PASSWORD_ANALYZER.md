# SecurePass Password Analyzer Explanation

## Overview

The Password Analyzer evaluates the strength of an existing password. It is a **local, offline tool** — nothing is sent over the internet, and nothing is logged.

## How to Use

1. Click **Password Analyzer** in the sidebar.
2. Type or paste a password into the input field.
3. Toggle **Show password** if you want to see what you typed.
4. Click **Analyze** (analysis is manual — nothing happens while you type).
5. Review the results.
6. Click **Clear Input** when finished.

## Results Explained

### Strength Classification

| Classification | Meaning |
|---------------|---------|
| **Very Weak** | Very short or uses only one character category |
| **Weak** | Short, limited character variety, or common pattern |
| **Moderate** | Reasonable length with some variety |
| **Strong** | Good length with multiple character categories |
| **Very Strong** | Long password with high character diversity |

The classification is based on a heuristic score combining length, entropy estimate, and category diversity. It is **not** a guarantee of actual security.

### Estimated Entropy

Displayed as "X.X bits (search-space upper bound)".

This is a theoretical estimate of how many possible passwords exist in the search space. It assumes each character was chosen uniformly at random from the detected character categories. **It is an upper bound, not exact entropy**, and does not account for:

- Pattern-based attacks
- Dictionary attacks
- Credential stuffing
- Human password selection behavior

### Character Composition

Shows whether the password contains:

- Uppercase letters (A–Z)
- Lowercase letters (a–z)
- Digits (0–9)
- Symbols (punctuation)

### Weakness Observations

The analyzer checks for common issues:

- Repeated characters (e.g., "aaa")
- Sequential characters (e.g., "abc", "123")
- Common weak passwords (e.g., "password", "123456")
- Passwords shorter than 8 or 12 characters
- Passwords using fewer than 2 character categories
- Passwords containing only digits or only letters

## Important Limitations

1. **Entropy ≠ security**: A high entropy estimate does not guarantee a password is secure against targeted attacks.
2. **Not randomness detection**: The analyzer cannot tell whether a password was generated randomly or chosen by a human. "Password123!" may score well on character variety but is still a weak, guessable password.
3. **No dictionary check for targeted words**: The analyzer checks against a small built-in list of common passwords, not against your personal information or leaked databases.
4. **Manual analysis only**: SecurePass does not analyze passwords while you type. You must click Analyze explicitly.

## Privacy

- Passwords analyzed in the Password Analyzer exist only in application memory.
- Nothing is written to disk, logs, or network connections.
- Click **Clear Input** to remove the password from memory.
- No password history is kept.
