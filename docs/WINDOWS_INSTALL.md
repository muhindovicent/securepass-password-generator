# SecurePass Windows Installation Guide

## Supported Platform

SecurePass Desktop Beta 1 supports **Windows 10 and Windows 11** (64-bit).

## Download Options

### Option 1: ZIP Bundle (Recommended)

Download the ZIP file containing the onedir bundle:

1. Download `SecurePass-Windows.zip` from the [Releases page](https://github.com/muhindovicent/securepass-password-generator/releases).
2. Extract the ZIP to a folder of your choice (e.g., `C:\Program Files\SecurePass` or `C:\Users\<YourName>\SecurePass`).
3. Double-click `SecurePass.exe` to launch the application.

The ZIP contains:
- `SecurePass.exe` — The main application executable
- All required DLLs and Python runtime files
- `securepass/data/wordlist.txt` — The bundled passphrase wordlist

### Option 2: Single EXE

Alternatively, download `SecurePass.exe` directly. This is a standalone executable that includes all dependencies. Double-click to launch.

**Note**: The single EXE extracts files to a temporary directory on each launch, which may result in slightly slower startup compared to the ZIP bundle.

## Installation Steps

1. **Download** the package from the [Releases page](https://github.com/muhindovicent/securepass-password-generator/releases).
2. **Extract** (ZIP only): Right-click the ZIP and select "Extract All".
3. **Launch**: Double-click `SecurePass.exe`.
4. **No Python required**: SecurePass includes its own Python runtime. You do not need to install Python separately.

## Uninstallation

SecurePass does not create system registry entries or install system services. To uninstall:

- **ZIP bundle**: Delete the extracted folder.
- **Single EXE**: Delete the executable file.
- **Settings**: Optional — delete `C:\Users\<YourName>\.securepass\settings.json` to remove saved preferences.

## First Launch

When you launch SecurePass for the first time:

1. The application opens to the **Dashboard** screen.
2. Navigate using the sidebar: Password Generator, Passphrase Generator, Password Analyzer, Settings, About SecurePass.
3. No setup is required — default settings are ready to use.

## System Requirements

- Windows 10 or Windows 11 (64-bit)
- Approximately 50 MB of free disk space
- No administrator privileges required
- No internet connection required (SecurePass works entirely offline)
