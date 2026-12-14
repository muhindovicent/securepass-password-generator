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

Entropy values are **theoretical search-space upper bounds**, not exact
Shannon entropy and not measurements of actual guessing resistance. They
do not account for pattern attacks, dictionary attacks, credential
stuffing, or human password selection behavior.

### Generated Passwords vs User-Created Passwords

Entropy is presented differently depending on the source of the password:

- **Generated passwords** (Password Generator screen): The entropy value
  is a search-space upper bound computed via inclusion-exclusion over the
  valid strings satisfying the selected character-category policy. It
  counts valid output strings but does **not** establish that the
  generation algorithm produces every valid string uniformly, because the
  algorithm forces category inclusion then fills remaining positions and
  shuffles — producing a non-uniform distribution. This value is an upper
  bound on Shannon entropy, not exact entropy, and not proof of actual
  strength.

- **Analyzed passwords** (Password Analyzer screen): The entropy value is
  an unconstrained upper bound (``length * log2(pool_size)``) based on
  the character classes present in the user-entered string. This is a
  heuristic analysis of character diversity only. It cannot establish
  whether a user-created password was generated randomly or chosen
  predictably. Character variety alone does not make a password strong.

### Why These Are Upper Bounds, Not Exact Entropy

The generator does not produce a uniform distribution over all valid
password strings:

1. It forces at least one character from each required category.
2. It fills remaining positions uniformly from the full pool.
3. It shuffles the result.

Because the probability of each valid string depends on how many ways it
could be decomposed into "required characters" plus "filler characters,"
the output distribution is non-uniform. Therefore ``log2(valid_string_count)``
is **not** the true Shannon entropy of the output distribution.

Both calculations below are theoretical search-space upper bounds, not
exact entropy, and not proof of actual security.

### Password Entropy Formulas

**1. Theoretical upper bound (unconstrained — analyzer):**
```
entropy_bits = length * log2(character_pool_size)
search_space_size = character_pool_size ^ length
```
Assumes uniform random selection from the pool with independent selection at
each position. This is an upper bound because it does not account for the
generator's forced character-category inclusion.

**2. Category-constraint bound (used for generated passwords):**
The generator guarantees at least one character from each required category
before filling remaining positions and shuffling. The number of valid strings
is computed via the inclusion-exclusion principle:

```
count = sum_{S subseteq Categories} (-1)^|S| *
        (total_pool_size - sum_{c in S} |pool_c|)^length
entropy_bits = log2(count)
```

This counts valid output strings but does not establish uniformity. It is a
theoretical search-space upper bound, not exact Shannon entropy.

### Passphrase Entropy Formula

```
entropy_bits = log2(wordlist_size ^ word_count * number_options)
```

Assumptions:
- Each word is independently and uniformly selected from the wordlist
- Wordlist size is 2,048 words (see `data/wordlist.txt`)
- Each word may have an independently selected random digit (10 options per
  word when enabled)
- Capitalization is **deterministic** (`.capitalize()`) and does NOT add
  entropy
- Separator is user-selected and does NOT add entropy

### Limitations

- Theoretical entropy ≠ actual security against targeted attacks
- Does not account for leaked databases, credential stuffing, or social engineering
- Character variety alone does not make a password strong
- Passphrase security depends on wordlist quality and size

## Clipboard Security

- Passwords are copied to clipboard only on explicit user action (click "Copy")
- Passwords are never copied automatically
- Delayed clearing is scheduled via Tkinter's event loop (`root.after`) after
  a user-configurable delay (default 30 seconds)
- Clearing is **best-effort and not guaranteed**: OS clipboard managers,
  clipboard history tools, and other applications may retain copied content
  even after SecurePass clears the clipboard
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
