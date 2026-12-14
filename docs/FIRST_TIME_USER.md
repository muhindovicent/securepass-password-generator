# SecurePass First-Time User Guide

Welcome to SecurePass! This guide walks you through your first steps using the application.

## What Is SecurePass?

SecurePass is a desktop application for generating cryptographically secure passwords and memorable passphrases. Everything happens **locally on your computer** — no passwords are stored, transmitted, or logged.

## Opening the Application

Double-click `SecurePass.exe`. The application opens to the **Dashboard**, which shows:

- A welcome message
- Quick action buttons
- A privacy statement
- The application version

## Sidebar Navigation

Use the sidebar on the left to switch between screens:

| Screen | Purpose |
|--------|---------|
| **Dashboard** | Welcome screen with quick actions |
| **Password Generator** | Create random passwords |
| **Passphrase Generator** | Create memorable word-based passphrases |
| **Password Analyzer** | Check the strength of an existing password |
| **Settings** | Configure default preferences |
| **About SecurePass** | Version and project information |

## Generating Your First Password

1. Click **Password Generator** in the sidebar.
2. Adjust the **Password Length** slider (default: 16 characters).
3. Select which character categories to include:
   - Uppercase (A-Z)
   - Lowercase (a-z)
   - Numbers (0-9)
   - Special Characters (!@#$%^&*...)
4. Optionally check **Exclude ambiguous characters** to remove characters that look similar (i, l, 1, L, o, 0, O).
5. Click **Generate Password**.
6. The password appears in the output field.
7. Click **Copy** to copy it to your clipboard.

## Generating a Passphrase

Passphrases are easier to remember than random passwords.

1. Click **Passphrase Generator** in the sidebar.
2. Select the **Number of Words** (3–6).
3. Choose a **Separator** (hyphen, space, underscore, etc.).
4. Optionally enable **Capitalize first letter** or **Add a random digit**.
5. Click **Generate Passphrase**.
6. Click **Copy** to copy it to your clipboard.

## Analyzing a Password

1. Click **Password Analyzer** in the sidebar.
2. Type or paste a password into the input field.
3. Click **Analyze**.
4. View the results:
   - **Strength classification**: Very Weak, Weak, Moderate, Strong, Very Strong
   - **Estimated entropy**: Theoretical search-space estimate in bits
   - **Character composition**: Which categories are present
   - **Weakness observations**: Detected issues (repeated characters, sequences, etc.)
5. Click **Clear Input** when finished.

**Note**: Analysis is manual — SecurePass does not analyze passwords while you type. Nothing is logged or transmitted.

## Clipboard Copying

- Click **Copy** to copy a password or passphrase to your clipboard.
- By default, the clipboard is cleared after **30 seconds** (best-effort).
- Clipboard clearing is best-effort: clipboard managers may retain copies.
- Passwords are never copied automatically — you must click Copy explicitly.

## Settings

Click **Settings** to configure:

- Default password length and character categories
- Clipboard auto-clear delay (0 = disabled)
- Theme (dark or light)

Settings are saved locally and contain no passwords or secrets.

## Closing the Application

Click the **X** button or press Alt+F4 to close. SecurePass does not store any generated passwords — they exist only in memory while the application is running.

## Where Are Settings Stored?

Application preferences (non-sensitive only) are stored at:
```
C:\Users\<YourName>\.securepass\settings.json
```

No passwords, generated values, or analyzed passwords are ever saved.
