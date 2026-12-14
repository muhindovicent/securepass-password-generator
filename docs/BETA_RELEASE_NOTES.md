# SecurePass Desktop Beta 1 — Release Notes (Draft)

**Version**: 1.0.0-beta.1  
**Status**: Draft — Not published  
**Target**: Windows 10 and Windows 11 (64-bit)

---

## Features Available

### Password Generator
- Cryptographically secure password generation using Python's `secrets` module
- Configurable length (8–64 characters)
- Character category selection: uppercase, lowercase, numbers, symbols
- Guaranteed representation of every selected category
- Secure shuffling (no predictable character placement)
- Exclusion of ambiguous characters (i, l, 1, L, o, 0, O)
- Custom character exclusions
- Copy to clipboard with best-effort delayed clearing

### Passphrase Generator
- Memorable word-based passphrase generation
- Configurable word count (3–6 words)
- Configurable separators
- Optional capitalization (deterministic — no entropy added)
- Optional random digit per word (adds entropy)
- Bundled wordlist (~2,048 English words)

### Password Analyzer
- Local, offline password strength analysis
- Strength classification: Very Weak, Weak, Moderate, Strong, Very Strong
- Theoretical search-space entropy estimate (upper bound, not exact entropy)
- Character composition analysis
- Weakness observations (repeated characters, sequences, common passwords)

### Password Policies
- Configurable default generation settings
- Minimum/maximum length enforcement
- Required character category enforcement
- Custom excluded characters

### Clipboard
- Manual copy-to-clipboard (never automatic)
- Configurable auto-clear delay (default: 30 seconds)
- Best-effort clipboard clearing

### Settings
- Non-sensitive preferences persisted locally
- No passwords or secrets ever stored

### User Interface
- Dark-themed Tkinter desktop application
- Sidebar navigation (Dashboard, Generator, Passphrase, Analyzer, Settings, About)
- Responsive layout

---

## Installation Instructions

### Download

Download `SecurePass-Windows-x64.zip` from the [Releases page](https://github.com/muhindovicent/securepass-password-generator/releases).

Verify the SHA-256 checksum against `SecurePass-Windows-x64.zip.sha256` before extracting.

### Install

1. Extract the ZIP to a folder of your choice.
2. Double-click `SecurePass.exe` to launch.
3. No Python installation required — the executable includes all dependencies.

### Uninstall

Delete the extracted folder. Optional: delete `C:\Users\<YourName>\.securepass\settings.json` to remove saved preferences.

---

## Supported Windows Version

SecurePass Desktop Beta 1 is built for **Windows 10 and Windows 11 (64-bit)**.

The application was built on the GitHub Actions `windows-latest` runner (Windows Server 2022) and PyInstaller produces executables compatible with Windows 10 and Windows 11 64-bit systems.

No administrator privileges are required.

---

## Known Limitations

1. **Entropy values are theoretical bounds**, not exact Shannon entropy or guarantees of actual security.
2. **Clipboard clearing is best-effort** — clipboard managers may retain copies.
3. **Unsigned executable** — may be flagged by antivirus software.
4. **No password vault** — SecurePass does not store or sync passwords.
5. **Windows only** — packaged for Windows 10/11 64-bit.
6. **No installer** — extract ZIP and run the EXE directly.

See `docs/KNOWN_LIMITATIONS.md` for the complete list.

---

## Feedback

Help us improve SecurePass! Report bugs, suggest features, or share your experience:

- [Bug Report](https://github.com/muhindovicent/securepass-password-generator/issues/new?template=bug_report.md)
- [Feature Request](https://github.com/muhindovicent/securepass-password-generator/issues/new?template=feature_request.md)
- [General Feedback](https://github.com/muhindovicent/securepass-password-generator/issues/new?template=general_feedback.md)

**Do not include passwords, generated secrets, or screenshots containing secrets in issues.**

---

## Privacy and Security

- All password generation and analysis happens **locally on your computer**
- No passwords are stored, transmitted, or logged
- No password vault or synchronization service
- Cryptographically secure randomness via Python's `secrets` module
- Best-effort clipboard clearing after copy

See `docs/PRIVACY.md` for the complete privacy statement.

---

**This is a beta release.** Do not use SecurePass for production-critical passwords without testing it first. Report any issues via GitHub Issues.
