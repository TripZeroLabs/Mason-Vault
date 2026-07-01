# Contributing

Thanks for your interest in Mason Vault.

## Development Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

## Guidelines

- Keep UI components modular.
- Avoid committing vault data or secrets.
- Keep security-related changes small and reviewable.
- Update `CHANGELOG.md` when adding features.
