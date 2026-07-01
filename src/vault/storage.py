import json
from pathlib import Path

from .encryption import PasswordEncryptionManager
from .models import VaultEntry


class VaultStorage:
    """
    Handles reading and writing the encrypted Mason Vault data file.

    RC3 security change:
    - The vault encryption key is derived from the master password.
    - No reusable vault.key file is stored on disk.
    - A verifier file confirms whether the master password is correct.
    """

    VERIFY_TEXT = "MASON_VAULT_MASTER_PASSWORD_VERIFIED"

    def __init__(self, data_directory: Path, master_password: str):
        self.data_directory = data_directory
        self.data_directory.mkdir(parents=True, exist_ok=True)

        self.salt_file = self.data_directory / "vault.salt"
        self.verifier_file = self.data_directory / "master.verifier"
        self.vault_file = self.data_directory / "vault.dat"

        salt = PasswordEncryptionManager.load_or_create_salt(self.salt_file)
        self.encryption = PasswordEncryptionManager(master_password, salt)

    @classmethod
    def is_initialized(cls, data_directory: Path) -> bool:
        return (data_directory / "vault.salt").exists() and (data_directory / "master.verifier").exists()

    @classmethod
    def initialize_new_vault(cls, data_directory: Path, master_password: str) -> "VaultStorage":
        storage = cls(data_directory, master_password)
        storage.verifier_file.write_bytes(storage.encryption.encrypt(cls.VERIFY_TEXT))
        if not storage.vault_file.exists():
            storage.save_entries([])
        return storage

    @classmethod
    def unlock_existing_vault(cls, data_directory: Path, master_password: str) -> "VaultStorage":
        storage = cls(data_directory, master_password)
        storage.verify_master_password()
        return storage

    def verify_master_password(self) -> None:
        if not self.verifier_file.exists():
            raise ValueError("Vault is not initialized.")

        decrypted = self.encryption.decrypt(self.verifier_file.read_bytes())
        if decrypted != self.VERIFY_TEXT:
            raise ValueError("Invalid master password.")

    def load_entries(self) -> list[VaultEntry]:
        if not self.vault_file.exists():
            return []

        encrypted = self.vault_file.read_bytes()
        decrypted = self.encryption.decrypt(encrypted)

        if not decrypted.strip():
            return []

        raw_entries = json.loads(decrypted)
        return [VaultEntry.from_dict(entry) for entry in raw_entries]

    def save_entries(self, entries: list[VaultEntry]) -> None:
        raw_entries = [entry.to_dict() for entry in entries]
        json_data = json.dumps(raw_entries, indent=4)
        encrypted = self.encryption.encrypt(json_data)
        self.vault_file.write_bytes(encrypted)
