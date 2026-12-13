# SecurePass Security Review

## Threat Model

SecurePass is a local desktop application. The following threats are considered:

| Threat | Mitigation |
|--------|-----------|
| Password interception in memory | Passwords exist only in application memory; no logging, no persistence |
| Clipboard leakage | Best-effort clearing after copy; OS clipboard managers may retain copies (documented) |
| Predictable password generation | `secrets` module + `secrets.SystemRandom()` for shuffling; never `random` |
| Weak character placement | Secure shuffle ensures no predictable category positioning |
| Policy bypass | All generation parameters validated; policies enforce category requirements |
| Entropy overclaiming | Theoretical estimates clearly labeled; no "unbreakable" claims |
| Settings file tampering | Only non-sensitive preferences stored; no passwords or secrets |
| Wordlist compromise | Wordlist is bundled locally; no runtime downloads |

## Cryptographic Randomness

All security-sensitive randomness uses Python's `secrets` module:

- `secrets.choice()` for character and word selection
- `secrets.SystemRandom().shuffle()` for secure shuffling

The `random` module is **never** used for security-sensitive operations.
This is enforced by code review and linting rules.

## Entropy Calculations

Entropy values are **theoretical search-space bounds**, not measurements of
actual guessing resistance.

### Password Entropy Formula

```
entropy_bits = length * log2(character_pool_size)
search_space_size = character_pool_size ^ length
```

Assumptions:
- Uniform random selection from the character pool
- Independent selection at each position
- Does not account for pattern attacks, dictionary attacks, or human selection bias

### Passphrase Entropy Formula

```
entropy_bits = log2(wordlist_size ^ word_count * separator_options *
                     capitalization_options * number_options)
```

Assumptions:
- Each word is independently and uniformly selected from the wordlist
- Wordlist size is the number of words in `data/wordlist.txt`
- Multipliers for separators, capitalization, and numbers are independent choices

### Limitations

- Theoretical entropy ≠ actual security against targeted attacks
- Does not account for leaked databases, credential stuffing, or social engineering
- Character variety alone does not make a password strong
- Passphrase security depends on wordlist quality and size

## Clipboard Security

- Passwords are copied to clipboard only on explicit user action (click "Copy")
- Passwords are never copied automatically
- Best-effort clearing is attempted but is **not guaranteed** - OS clipboard
  managers and clipboard history tools may retain copies
- Clipboard contents are never logged

## Data Handling

| Data Type | Stored? | Logged? | Transmitted? |
|-----------|---------|---------|-------------|
| Generated passwords | No (memory only) | No | No |
| Analyzed passwords | No (memory only) | No | No |
| User preferences | Yes (local JSON) | No | No |
| Application settings | Yes (local JSON) | No | No |

Settings are stored at `~/.securepass/settings.json` and contain only
non-sensitive preferences (default length, theme, clipboard delay, etc.).

## Responsible Security Disclaimer

SecurePass is provided as-is without warranty. While it uses cryptographically
secure randomness, no password generator can guarantee absolute security.
Users should:

- Use appropriate password lengths for their threat model
- Not rely on entropy estimates as proof of security
- Understand that clipboard clearing is best-effort
- Keep their operating system and clipboard manager secure

This application does not create a password vault, does not synchronize
passwords, and does not transmit data to external services.
