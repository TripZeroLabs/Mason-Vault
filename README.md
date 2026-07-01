# Mason Vault

![Mason Vault](assets/images/mason-vault-brand-icon.png)

**Mason Vault** is a secure offline password manager built with Python, CustomTkinter, and password-derived local encryption.

Built by **TripZero Labs**.

## Features

- Master password setup and unlock screen
- Local encrypted vault storage
- Save, edit, search, copy, and delete logins
- Strong password generator
- Password length slider and character options
- Password strength meter
- Clipboard auto-clear
- Auto-lock timer
- TripZero Labs branded splash screen
- Settings and About dialogs

## Quick Start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

## Security Notes

Mason Vault stores encrypted data locally in the `data/` folder. The vault key is derived from your master password, and no reusable `vault.key` file is stored.

Do not commit the `data/` folder to GitHub.

## Project Structure

```text
Mason-Vault/
├── assets/
├── src/
│   ├── ui/
│   ├── utils/
│   └── vault/
├── tests/
├── main.py
├── requirements.txt
└── README.md
```

## Roadmap

- Persistent settings storage
- Import/export encrypted backup
- Category management
- Favorite entries
- Windows executable
- Linux AppImage

## License

MIT License.
