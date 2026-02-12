"""
Core cryptographic operations for the encryption/decryption tool.

Uses Fernet (AES-128-CBC + HMAC-SHA256) with PBKDF2-HMAC-SHA256
key derivation.

Storage formats
---------------
Messages : URL-safe Base64 of (salt ‖ raw Fernet token bytes)
Files    : salt (raw 16 bytes) ‖ Fernet token (Base64, as emitted by Fernet)
"""

from __future__ import annotations

import base64
import os
from pathlib import Path

from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

# ── Configuration constants ──────────────────────────────────────────────────
SALT_SIZE_BYTES: int = 16
KDF_ITERATIONS: int = 480_000
KDF_KEY_LENGTH: int = 32  # 256 bits → Fernet splits into 128-bit AES + 128-bit HMAC
MAX_FILE_SIZE_BYTES: int = 512 * 1024 * 1024  # 512 MiB in-memory ceiling


# ── Exceptions ───────────────────────────────────────────────────────────────
class CryptoError(Exception):
    """Raised when a cryptographic operation fails (bad password, corruption, etc.)."""


# ── Key derivation ───────────────────────────────────────────────────────────
def derive_key(password: str, salt: bytes | None = None) -> tuple[bytes, bytes]:
    """Derive a Fernet-compatible key from *password* via PBKDF2-HMAC-SHA256.

    Args:
        password: User-supplied password (must not be empty).
        salt:     Existing salt for decryption, or ``None`` to generate a fresh one.

    Returns:
        ``(fernet_key, salt)`` — the key is URL-safe Base64-encoded.

    Raises:
        ValueError: If *password* is empty.
    """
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


# ── Message encryption / decryption ─────────────────────────────────────────
def encrypt_message(message: str, password: str) -> str:
    """Encrypt a text message and return a single URL-safe Base64 string.

    Layout before Base64 encoding: ``salt (16 B) ‖ raw Fernet token``.

    Raises:
        ValueError: If *message* or *password* is empty.
    """
    if not message:
        raise ValueError("Message cannot be empty")

    key, salt = derive_key(password)
    token = Fernet(key).encrypt(message.encode("utf-8"))
    raw_token = base64.urlsafe_b64decode(token)
    return base64.urlsafe_b64encode(salt + raw_token).decode("ascii")


def decrypt_message(encrypted_data: str, password: str) -> str:
    """Decrypt a Base64-encoded message produced by :func:`encrypt_message`.

    Raises:
        CryptoError: On invalid data, wrong password, or corruption.
    """
    try:
        decoded = base64.urlsafe_b64decode(encrypted_data.encode("ascii"))
    except Exception as exc:
        raise CryptoError("Encrypted data is not valid Base64") from exc

    if len(decoded) <= SALT_SIZE_BYTES:
        raise CryptoError("Encrypted data is too short to be valid")

    salt = decoded[:SALT_SIZE_BYTES]
    token = base64.urlsafe_b64encode(decoded[SALT_SIZE_BYTES:])

    key, _ = derive_key(password, salt)
    try:
        plaintext = Fernet(key).decrypt(token)
    except InvalidToken as exc:
        raise CryptoError(
            "Decryption failed: incorrect password or corrupted data"
        ) from exc

    return plaintext.decode("utf-8")


# ── File encryption / decryption ─────────────────────────────────────────────
def _validate_file_paths(source: Path, destination: Path) -> None:
    """Shared pre-flight checks for file encrypt/decrypt."""
    if not source.is_file():
        raise FileNotFoundError(f"File not found: {source}")
    if source.resolve() == destination.resolve():
        raise ValueError("Input and output paths must differ to prevent data loss")


def encrypt_file(input_path: str, output_path: str, password: str) -> None:
    """Encrypt a file.  Layout: ``salt (16 B) ‖ Fernet token (Base64)``.

    Raises:
        FileNotFoundError: If *input_path* does not exist.
        ValueError:        If paths are identical or *password* is empty.
        CryptoError:       If the file exceeds the in-memory size limit.
    """
    source = Path(input_path)
    destination = Path(output_path)
    _validate_file_paths(source, destination)

    file_size = source.stat().st_size
    if file_size > MAX_FILE_SIZE_BYTES:
        limit_mib = MAX_FILE_SIZE_BYTES / 1024**2
        raise CryptoError(
            f"File is {file_size / 1024**2:.1f} MiB — "
            f"exceeds the {limit_mib:.0f} MiB in-memory limit"
        )

    plaintext = source.read_bytes()
    key, salt = derive_key(password)
    token = Fernet(key).encrypt(plaintext)
    destination.write_bytes(salt + token)


def decrypt_file(input_path: str, output_path: str, password: str) -> None:
    """Decrypt a file produced by :func:`encrypt_file`.

    Raises:
        FileNotFoundError: If *input_path* does not exist.
        ValueError:        If paths are identical or *password* is empty.
        CryptoError:       On wrong password or corrupted data.
    """
    source = Path(input_path)
    destination = Path(output_path)
    _validate_file_paths(source, destination)

    data = source.read_bytes()
    if len(data) <= SALT_SIZE_BYTES:
        raise CryptoError("File is too small to be a valid encrypted file")

    salt = data[:SALT_SIZE_BYTES]
    token = data[SALT_SIZE_BYTES:]

    key, _ = derive_key(password, salt)
    try:
        plaintext = Fernet(key).decrypt(token)
    except InvalidToken as exc:
        raise CryptoError(
            "Decryption failed: incorrect password or corrupted file"
        ) from exc

    destination.write_bytes(plaintext)


# ── Utility ──────────────────────────────────────────────────────────────────
def generate_random_key() -> str:
    """Generate a random Fernet key (URL-safe Base64).

    Note: This key is *not* tied to the password-based workflow in this tool.
    """
    return Fernet.generate_key().decode("ascii")
