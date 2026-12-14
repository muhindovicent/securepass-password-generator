# SecurePass Windows Installation Guide

## Supported Platform

SecurePass Desktop Beta 1 supports **Windows 10 and Windows 11** (64-bit).

## Download

Download `SecurePass-Windows-x64.zip` from the [Releases page](https://github.com/muhindovicent/securepass-password-generator/releases).

## Verify the Download (Recommended)

Before extracting, verify the SHA-256 checksum to ensure the file has not been tampered with:

1. Download `SecurePass-Windows-x64.zip.sha256` from the same Releases page.
2. Open PowerShell in the download folder.
3. Run:

```powershell
Get-FileHash -Path "SecurePass-Windows-x64.zip" -Algorithm SHA256
```

4. Compare the output with the contents of `SecurePass-Windows-x64.zip.sha256`. They must match exactly.

## Installation

1. **Download** `SecurePass-Windows-x64.zip` from the [Releases page](https://github.com/muhindovicent/securepass-password-generator/releases).
2. **Extract** the ZIP: Right-click the file and select "Extract All", or use your preferred archive tool.
3. **Launch**: Double-click `SecurePass.exe` inside the extracted folder.
4. **No Python required**: SecurePass includes its own Python runtime. You do not need to install Python separately.

## Application Signature

The SecurePass executable is **not code-signed**. Windows SmartScreen may show a warning when you first launch it:

> "Windows protected your PC" or "Windows SmartScreen prevented an unrecognized app from starting."

This is expected for unsigned executables from independent developers. To proceed:

1. Click "More info" on the SmartScreen dialog.
2. Click "Run anyway" if you trust the source.

**Do not ignore antivirus warnings indiscriminately.** Only proceed if you downloaded SecurePass from the official GitHub repository and verified the SHA-256 checksum matches.

## Uninstallation

SecurePass does not create system registry entries or install system services. To uninstall:

- Delete the extracted folder.
- Optional: Delete `C:\Users\<YourName>\.securepass\settings.json` to remove saved preferences.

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
