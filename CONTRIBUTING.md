# Contributing

Contributions are welcome. Any new filter or ranking factor must be reviewed for
fair-housing risk before it is added, and the review should be described in the
pull request.

## Setup

```bash
pip install -e ".[dev]"
```

## Before opening a pull request

```bash
ruff check src tests examples
ruff format --check src tests examples
pytest -q
```

## Guidelines

- A new `Preferences` field needs a written justification in the pull request.
- Do not add demographic data, neighbourhood composition, or proxies for
  protected characteristics to scoring.
- Add protected-term examples to `tests/test_core.py` when you extend the guard.
- Keep sample data fictional.
- Update `docs/ARCHITECTURE.md` when you change scoring or the guard.
