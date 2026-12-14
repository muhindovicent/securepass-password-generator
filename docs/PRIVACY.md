# SecurePass Privacy and Security Statement

## Local-Only Processing

SecurePass runs entirely on your computer. No passwords, passphrases, or analyzed values are ever:

- ❌ Transmitted over the internet
- ❌ Sent to any external server or API
- ❌ Stored in a database or cloud service
- ❌ Written to log files
- ❌ Shared with third parties

## What We Do Not Do

SecurePass does not:

- Create a password vault or password manager
- Synchronize passwords across devices
- Collect usage analytics or telemetry
- Make hidden network connections
- Require user accounts or registration

## What We Do

- Generate passwords and passphrases using Python's `secrets` module (cryptographically secure randomness)
- Analyze password strength locally using heuristic scoring
- Save only non-sensitive preferences (default length, theme, clipboard delay) to `~/.securepass/settings.json`
- Attempt best-effort clipboard clearing after copy

## Cryptography

SecurePass uses Python's `secrets` module for all security-sensitive randomness:

- `secrets.choice()` for selecting characters and words
- `secrets.SystemRandom().shuffle()` for securely shuffling password characters

The `random` module is **never** used for security-sensitive operations.

## Entropy Estimates

Entropy values displayed by SecurePass are **theoretical search-space upper bounds**, not exact Shannon entropy and not guarantees of actual guessing resistance. They do not account for pattern attacks, dictionary attacks, credential stuffing, or human password selection behavior.

## Clipboard Handling

- Passwords are copied to the clipboard only when you click **Copy**.
- Passwords are never copied automatically.
- SecurePass attempts to clear the clipboard after a configurable delay (default: 30 seconds).
- Clearing is **best-effort**: clipboard managers and other applications may retain copies even after SecurePass clears the clipboard.

## No Password Storage

SecurePass does not store generated passwords or analyzed password values. They exist only in application memory while the application is running. When you close the application, they are gone.

## Responsible Disclaimer

SecurePass is provided as-is without warranty. While it uses cryptographically secure randomness, no password generator can guarantee absolute security. Users should:

- Use appropriate password lengths for their threat model
- Not rely on entropy estimates as proof of security
- Understand that clipboard clearing is best-effort
- Keep their operating system and clipboard manager secure
