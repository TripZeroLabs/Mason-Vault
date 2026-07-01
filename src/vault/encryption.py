import base64
import os
from pathlib import Path

from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC


class PasswordEncryptionManager:
    """
    Handles encryption using a key derived from the user's master password.

    The encryption key is not stored on disk. Instead, Mason Vault stores a
    random salt and derives the Fernet key from the master password each time
    the vault is unlocked.
    """

    ITERATIONS = 390_000

    def __init__(self, password: str, salt: bytes):
        if not password:
            raise ValueError("Master password is required.")

        self.password = password
        self.salt = salt
        self.key = self._derive_key(password, salt)
        self.cipher = Fernet(self.key)

    @staticmethod
    def generate_salt() -> bytes:
        return os.urandom(16)

    @classmethod
    def load_or_create_salt(cls, salt_path: Path) -> bytes:
        salt_path.parent.mkdir(parents=True, exist_ok=True)
        if salt_path.exists():
            return salt_path.read_bytes()

        salt = cls.generate_salt()
        salt_path.write_bytes(salt)
        return salt

    @classmethod
    def _derive_key(cls, password: str, salt: bytes) -> bytes:
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=cls.ITERATIONS,
        )
        key = kdf.derive(password.encode("utf-8"))
        return base64.urlsafe_b64encode(key)

    def encrypt(self, data: str) -> bytes:
        return self.cipher.encrypt(data.encode("utf-8"))

    def decrypt(self, encrypted_data: bytes) -> str:
        try:
            return self.cipher.decrypt(encrypted_data).decode("utf-8")
        except InvalidToken as exc:
            raise ValueError("Invalid master password or corrupted vault data.") from exc
