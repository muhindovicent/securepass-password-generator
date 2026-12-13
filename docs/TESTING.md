# SecurePass Testing

## Testing Strategy

Tests cover all core security modules with a focus on:

- **Password generation**: Defaults, lengths, category combinations, exclusions, invalid configurations
- **Passphrases**: Word count, separators, capitalization, numbers, wordlist loading
- **Analyzer**: Empty input, weak passwords, repeated/sequential patterns, entropy, classification
- **Settings**: Save/load, corruption, reset, no-secrets guarantee
- **Clipboard**: Copy, clear, error handling (mocked Tkinter)

## Test Files

| File | Coverage |
|------|----------|
| `tests/test_validators.py` | Input validation functions |
| `tests/test_policies.py` | Password policy configuration |
| `tests/test_entropy.py` | Entropy calculations |
| `tests/test_generator.py` | Password generator |
| `tests/test_passphrase.py` | Passphrase generator |
| `tests/test_analyzer.py` | Password strength analyzer |
| `tests/test_settings.py` | Settings service |
| `tests/test_clipboard.py` | Clipboard service (mocked) |

## How to Run Tests

```bash
# Run all tests
python -m pytest

# Run with coverage report
python -m pytest --cov=src/securepass --cov-report=term-missing

# Run with HTML coverage report
python -m pytest --cov=src/securepass --cov-report=html

# Run a specific test file
python -m pytest tests/test_generator.py

# Run tests matching a keyword
python -m pytest -k "generator"
```

## Coverage Target

Core security modules aim for at least 90% test coverage where meaningful.
Overall project coverage target is 80%.

Current coverage: see `htmlcov/index.html` after running with `--cov-report=html`.

## CI Testing

GitHub Actions runs tests on every push and pull request against Python 3.12
and 3.13 on Ubuntu. The CI workflow:

1. Checks out the repository
2. Sets up Python
3. Installs dependencies (pytest, pytest-cov, ruff)
4. Runs `ruff check src tests`
5. Runs `python -m pytest` with coverage

GUI tests are not run in CI (headless environment). Core logic tests are
the primary CI gate.

## Writing Tests

- Use pytest fixtures from `tests/conftest.py`
- Mock Tkinter for clipboard tests (do not create real windows in tests)
- Never assert on actual generated password values (they're random)
- Test that `secrets` is used, not `random`
- Validate error handling with `pytest.raises(ValidationError)`
