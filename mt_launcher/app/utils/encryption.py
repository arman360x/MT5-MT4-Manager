"""Password encryption utilities using Fernet symmetric encryption"""

import os
import base64
from pathlib import Path
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC


class EncryptionManager:
    """Manages password encryption and decryption using Fernet"""

    def __init__(self, key_file: Path = None):
        self.key_file = key_file or self._get_default_key_path()
        self._fernet = None
        self._load_or_create_key()

    def _get_default_key_path(self) -> Path:
        """Get the default path for storing the encryption key"""
        app_data = Path(os.environ.get('APPDATA', Path.home()))
        key_dir = app_data / 'MTLauncher'
        key_dir.mkdir(parents=True, exist_ok=True)
        return key_dir / '.key'

    def _load_or_create_key(self):
        """Load existing key or create a new one"""
        if self.key_file.exists():
            with open(self.key_file, 'rb') as f:
                key = f.read()
        else:
            key = Fernet.generate_key()
            with open(self.key_file, 'wb') as f:
                f.write(key)
        self._fernet = Fernet(key)

    def encrypt(self, plaintext: str) -> str:
        """Encrypt a string and return base64-encoded ciphertext"""
        if not plaintext:
            return ""
        encrypted = self._fernet.encrypt(plaintext.encode('utf-8'))
        return base64.b64encode(encrypted).decode('utf-8')

    def decrypt(self, ciphertext: str) -> str:
        """Decrypt a base64-encoded ciphertext and return plaintext"""
        if not ciphertext:
            return ""
        try:
            encrypted = base64.b64decode(ciphertext.encode('utf-8'))
            decrypted = self._fernet.decrypt(encrypted)
            return decrypted.decode('utf-8')
        except Exception:
            return ""

    @staticmethod
    def derive_key_from_password(password: str, salt: bytes = None) -> tuple[bytes, bytes]:
        """Derive an encryption key from a master password"""
        if salt is None:
            salt = os.urandom(16)

        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=480000,
        )
        key = base64.urlsafe_b64encode(kdf.derive(password.encode()))
        return key, salt


# Global encryption manager instance
_encryption_manager = None


def get_encryption_manager() -> EncryptionManager:
    """Get or create the global encryption manager"""
    global _encryption_manager
    if _encryption_manager is None:
        _encryption_manager = EncryptionManager()
    return _encryption_manager


def encrypt_password(password: str) -> str:
    """Convenience function to encrypt a password"""
    return get_encryption_manager().encrypt(password)


def decrypt_password(encrypted: str) -> str:
    """Convenience function to decrypt a password"""
    return get_encryption_manager().decrypt(encrypted)
