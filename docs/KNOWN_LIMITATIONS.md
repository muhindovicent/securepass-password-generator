# SecurePass Known Limitations

## Entropy and Strength Estimates

1. **Theoretical bounds only**: Entropy values are theoretical search-space upper bounds, not exact Shannon entropy and not guarantees of actual security.
2. **Not randomness detection**: The analyzer cannot determine whether a password was generated randomly or chosen by a human. A password like "Password123!" may score well on character variety but is still predictable.
3. **No guarantee of unbreakability**: SecurePass never claims that any password is unbreakable.

## Clipboard Limitations

1. **Best-effort clearing**: Clipboard clearing after copy is best-effort. Clipboard managers, clipboard history tools, and other applications may retain copies even after SecurePass clears the clipboard.
2. **No automatic clearing**: Passwords are not copied automatically — you must click Copy explicitly.

## Platform Limitations

1. **Windows only**: The packaged executable is built and tested for Windows 10 and 11 (64-bit).
2. **Display required**: The Tkinter GUI requires a display. Headless operation is not supported.
3. **No silent install**: There is no installer wizard or silent installation option.

## Application Limitations

1. **No password vault**: SecurePass does not store, sync, or manage passwords across sessions.
2. **No password history**: Generated passwords are not saved. Once cleared or the application is closed, they are gone.
3. **No import/export**: There is no way to import or export passwords.
4. **Single user**: The application is designed for single-user local use.

## Wordlist Limitations

1. **Wordlist size**: The bundled wordlist contains approximately 2,048 words. Larger wordlists would provide higher passphrase entropy.
2. **Static wordlist**: The wordlist is bundled at build time and is not updated automatically.

## Antivirus Considerations

Unsigned executables may be flagged by antivirus software. SecurePass is not code-signed. If your antivirus blocks SecurePass.exe:

1. Verify you downloaded it from the official GitHub repository.
2. Add an exclusion for the SecurePass folder in your antivirus software.
3. Contact the maintainer if you believe this is a false positive.

## Future Improvements

- Larger, audited wordlist (e.g., full BIP39 English wordlist)
- Command-line interface mode
- Additional export formats
- Code signing for the Windows executable
