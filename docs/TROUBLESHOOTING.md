# SecurePass Troubleshooting

## Application Won't Launch

### Symptom: Double-clicking SecurePass.exe does nothing

**Possible causes and solutions:**

1. **Antivirus blocking**: Unsigned executables may be blocked by antivirus software.
   - Check your antivirus quarantine logs.
   - Add an exclusion for the SecurePass folder.
   - Verify you downloaded from the official GitHub repository.

2. **Missing dependencies**: SecurePass bundles its own Python runtime, so this is unlikely. If the EXE is corrupted:
   - Re-download from the [Releases page](https://github.com/muhindovicent/securepass-password-generator/releases).
   - Verify the file size matches the expected size (~13 MB).

3. **Corrupted download**: The file may not have downloaded completely.
   - Delete and re-download the file.
   - Check the file size against the expected size on the Releases page.

## Password Not Copying to Clipboard

### Symptom: Clicking Copy does not copy the password

**Solutions:**

1. Make sure a password is actually generated and displayed in the output field.
2. Check if another application has exclusive access to the clipboard.
3. Try closing other clipboard managers and try again.
4. Restart SecurePass and try again.

## Clipboard Not Clearing After Copy

### Symptom: Password remains in clipboard after 30 seconds

**Explanation**: Clipboard clearing is best-effort. Clipboard managers (Windows Clipboard History, third-party tools) may retain copies.

**Solutions:**

1. Disable Windows Clipboard History (Settings > System > Clipboard).
2. Manually clear the clipboard after pasting sensitive passwords.
3. Adjust the clipboard clear delay in Settings (or set to 0 to disable).

## Settings Not Saving

### Symptom: Settings reset when you restart the application

**Possible causes:**

1. **Permissions**: SecurePass cannot write to `C:\Users\<YourName>\.securepass\settings.json`.
   - Check folder permissions.
   - Try running as administrator (not normally required).

2. **Antivirus blocking file writes**: Some antivirus programs block applications from writing to user directories.
   - Add an exclusion for SecurePass.

3. **Corrupted settings file**: If `settings.json` is corrupted:
   - Delete `C:\Users\<YourName>\.securepass\settings.json`.
   - Restart SecurePass — defaults will be restored.

## Application Crashes on Startup

**Solutions:**

1. Make sure you are running Windows 10 or 11 (64-bit).
2. Re-download the application from the [Releases page](https://github.com/muhindovicent/securepass-password-generator/releases).
3. If using the ZIP bundle, make sure all files were extracted (not just the EXE).
4. Check the Windows Event Viewer for crash details.

## Password Generator Not Producing Expected Results

### Symptom: Generated password doesn't include all selected categories

**Explanation**: Every selected category is guaranteed to appear at least once. If you don't see a category, check your selection in the sidebar.

### Symptom: Password is too short or too long

**Explanation**: Check the length slider. Minimum is 8, maximum is 64. Default is 16.

## Passphrase Issues

### Symptom: Passphrase words are not memorable

**Explanation**: The wordlist contains common English words, but random combinations may still be unusual. Try regenerating or adjusting the number of words.

### Symptom: Capitalization doesn't add entropy

**Explanation**: Capitalization is deterministic (`.capitalize()`), not random. It changes appearance but not security. Only random word selection and optional random digits add entropy.

## Getting Help

If you encounter an issue not covered here:

1. Check the [Known Limitations](KNOWN_LIMITATIONS.md) document.
2. Search existing [GitHub Issues](https://github.com/muhindovicent/securepass-password-generator/issues).
3. Create a new issue using the [Bug Report template](https://github.com/muhindovicent/securepass-password-generator/issues/new?template=bug_report.md).

**Do not include passwords, generated values, or screenshots containing secrets in your issue.**
