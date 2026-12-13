# SecurePass Architecture

This document explains the modules, responsibilities, and application flow
of SecurePass.

## Module Overview

### Core Layer (`src/securepass/core/`)

| Module | Responsibility |
|--------|---------------|
| `generator.py` | Cryptographically secure password generation using `secrets`. Guarantees category representation, secure shuffling, policy enforcement. |
| `passphrase.py` | Memorable passphrase generation from a local wordlist using `secrets.SystemRandom`. |
| `analyzer.py` | Password strength analysis: entropy, character composition, weakness detection, classification. |
| `entropy.py` | Theoretical entropy calculations for passwords and passphrases. Documented assumptions. |
| `policies.py` | Immutable `PasswordPolicy` dataclass with validation. Presets: default, strong, PIN. |
| `validators.py` | Input validation functions. Raises `ValidationError` with clear messages. |

### Data Layer (`src/securepass/data/`)

| Module | Responsibility |
|--------|---------------|
| `wordlist.txt` | Local passphrase wordlist (~1,500 English words). Never downloaded at runtime. |

### Services Layer (`src/securepass/services/`)

| Module | Responsibility |
|--------|---------------|
| `clipboard.py` | Copy-to-clipboard using temporary Tkinter roots. Best-effort clearing. No logging. |
| `settings.py` | Non-sensitive preference persistence (JSON). Never stores passwords or secrets. |

### UI Layer (`src/securepass/ui/`)

| Module | Responsibility |
|--------|---------------|
| `app.py` | Main application container. Wires services, core engines, and views. |
| `theme.py` | Dark professional ttk theme (navy/charcoal, blue/cyan accents). |
| `components.py` | Reusable widgets: PasswordDisplay, CategoryCheckboxes, LengthSlider, etc. |
| `dashboard.py` | Welcome screen with quick actions and privacy statement. |
| `generator_view.py` | Password generation screen with controls and strength display. |
| `passphrase_view.py` | Passphrase generation screen. |
| `analyzer_view.py` | Password strength analysis screen. |
| `settings_view.py` | Application preferences screen. |
| `about_view.py` | About screen with security principles and repository link. |

## Application Flow

1. **Startup**: `main.py` creates `SecurePassApp`, which initializes services
   (clipboard, settings) and core engines (generator, analyzer, passphrase).

2. **Navigation**: User clicks a sidebar item; `App._show_view()` displays the
   corresponding view and hides others.

3. **Password Generation**: User configures options in GeneratorView, clicks
   Generate. View builds a `PasswordPolicy`, calls `generator.generate()`,
   displays the result in `PasswordDisplay`, and optionally copies to clipboard.

4. **Passphrase Generation**: User configures options in PassphraseView, clicks
   Generate. View calls `passphrase_generator.generate()` and displays result.

5. **Password Analysis**: User enters a password in AnalyzerView, clicks Analyze.
   View calls `analyzer.analyze()` and displays strength, entropy, weaknesses.

6. **Settings**: User modifies preferences in SettingsView. Changes are saved
   via `SettingsService` to a local JSON file. No secrets are persisted.

7. **Shutdown**: `WM_DELETE_WINDOW` handler cancels timers, destroys clipboard
   service, and closes the Tkinter root.

## Data Flow (Security-Critical)

```
User Input -> Validators -> Policy -> Generator (secrets) -> Password (memory only)
                                                    -> Display (UI only)
                                                    -> Copy (clipboard, temp Tk root)
                                                    -> Clear (best-effort)

User Input -> Analyzer (local only) -> AnalysisResult (no password in dict)
                                        -> Display (UI only)
                                        -> Never logged, never transmitted
```

## Design Principles

- **Separation of concerns**: Core logic, services, and UI are strictly separated
- **No password persistence**: Generated passwords and analyzed values are never written to disk
- **No network**: No external API calls, no telemetry, no updates check
- **Cryptographic randomness only**: `secrets` module for all security-sensitive operations
- **Defensive validation**: All inputs validated before processing
- **Graceful degradation**: Clipboard failures, missing wordlists, and corrupted settings are handled without crashing
