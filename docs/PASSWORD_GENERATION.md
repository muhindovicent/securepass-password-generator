# SecurePass Password Generation Guide

## Overview

SecurePass generates cryptographically secure passwords using Python's `secrets` module — never the `random` module. This ensures passwords are unpredictable and suitable for security-sensitive use.

## Password Generator Screen

Navigate to **Password Generator** from the sidebar.

### Password Length

Use the slider or input box to set the desired length:

- **Minimum**: 8 characters
- **Maximum**: 64 characters
- **Default**: 16 characters (set in Settings)

**Recommendation**: Use 16+ characters for important accounts. Longer passwords are exponentially harder to crack.

### Character Categories

Select which categories to include:

| Category | Characters | Example |
|----------|-----------|---------|
| Uppercase | A–Z | `A`, `B`, `C` |
| Lowercase | a–z | `a`, `b`, `c` |
| Numbers | 0–9 | `0`, `1`, `2` |
| Symbols | ! @ # $ % ^ & * | `!`, `@`, `#` |

At least one category must be selected. Every selected category is guaranteed to appear at least once in the generated password.

### Exclude Ambiguous Characters

When checked, removes characters that are easily confused:

- `i`, `l`, `1` (lowercase L, number one)
- `L` (uppercase L)
- `o`, `O`, `0` (letter o, letter O, number zero)

This is useful when passwords will be read aloud or typed where font clarity is a concern.

### Custom Excluded Characters

Enter any additional characters you want to exclude from generated passwords.

### Guarantees

Every generated password guarantees:

1. **All selected categories appear at least once** — if you select uppercase, lowercase, numbers, and symbols, each will appear at least once.
2. **No predictable placement** — characters are securely shuffled, so required categories don't always appear at the start or end.
3. **Cryptographic randomness** — uses `secrets.choice()` and `secrets.SystemRandom()`, never `random.choice()` or `random.shuffle()`.

### Entropy Display

After generation, the screen shows:

> **Theoretical search-space upper bound: X.X bits (not a guarantee of actual password strength)**

This value estimates the size of the password search space. It is an upper bound, not a guarantee of actual security. Use it as a general guide, not a security guarantee.

## Passphrase Generator Screen

Navigate to **Passphrase Generator** from the sidebar.

### How Passphrases Work

Passphrases combine multiple random words into a memorable phrase. They are easier to remember than random character passwords while still providing strong security.

### Settings

- **Number of Words**: 3, 4, 5, or 6 words (default: 4)
- **Separator**: Character between words (hyphen, space, underscore, dot, plus, or none)
- **Capitalize first letter**: Makes the first letter of each word uppercase (deterministic — does not add entropy)
- **Add a random digit**: Appends a random digit (0–9) to each word (adds entropy)

### Wordlist

SecurePass includes a local wordlist of approximately 2,048 common English words. Words are selected independently and unpredictably using `secrets.SystemRandom()`. The wordlist is bundled with the application — nothing is downloaded at runtime.

### Entropy

Passphrase entropy is calculated based on:

- Wordlist size (~2,048 words)
- Number of words selected
- Optional random digits (10 options per word when enabled)

Capitalization and separator choices do not add entropy (they are deterministic or user-selected, not random).

## Best Practices

1. **Use 16+ characters** for passwords protecting important accounts.
2. **Use passphrases** when you need to remember a password (e.g., a master password).
3. **Don't reuse passwords** across different accounts.
4. **Copy to clipboard manually** — never let applications auto-copy passwords.
5. **Clear the clipboard** after pasting (SecurePass attempts this automatically after 30 seconds).

## What SecurePass Does NOT Do

- ❌ Does not store passwords
- ❌ Does not transmit passwords to any server
- ❌ Does not create a password vault
- ❌ Does not log passwords
- ❌ Does not claim passwords are "unbreakable"
