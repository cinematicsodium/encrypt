from __future__ import annotations

import base64
import os

from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

SALT_SIZE_BYTES: int = 16
KDF_ITERATIONS: int = 480_000
KDF_KEY_LENGTH: int = 32


class CryptoError(Exception):
    """Raised when a cryptographic operation fails."""


def derive_key(password: str, salt: bytes | None = None) -> tuple[bytes, bytes]:
    if not password:
        raise ValueError("Password cannot be empty")

    if salt is None:
        salt = os.urandom(SALT_SIZE_BYTES)

    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=KDF_KEY_LENGTH,
        salt=salt,
        iterations=KDF_ITERATIONS,
    )
    key = base64.urlsafe_b64encode(kdf.derive(password.encode("utf-8")))
    return key, salt


def generate_random_key() -> str:
    return Fernet.generate_key().decode("ascii")
