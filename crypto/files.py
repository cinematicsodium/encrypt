from __future__ import annotations

from pathlib import Path

from cryptography.fernet import Fernet, InvalidToken

from ..logger import log
from .keys import SALT_SIZE_BYTES, CryptoError, derive_key

MAX_FILE_SIZE_BYTES: int = 512 * 1024 * 1024


def _validate_file_paths(source: Path, destination: Path) -> None:
    if not source.is_file():
        raise FileNotFoundError(f"File not found: {source}")
    if source.resolve() == destination.resolve():
        raise ValueError("Input and output paths must differ to prevent data loss")


def encrypt_file(input_path: str, output_path: str, password: str) -> None:
    source = Path(input_path)
    destination = Path(output_path)
    _validate_file_paths(source, destination)

    file_size = source.stat().st_size
    if file_size > MAX_FILE_SIZE_BYTES:
        limit_mib = MAX_FILE_SIZE_BYTES / 1024**2
        log.error(
            f"Refusing to encrypt oversized file '{source}': {file_size / 1024**2:.1f} MiB exceeds {limit_mib:.0f} MiB limit"
        )
        raise CryptoError(
            f"File is {file_size / 1024**2:.1f} MiB - exceeds the {limit_mib:.0f} MiB in-memory limit"
        )

    plaintext = source.read_bytes()
    key, salt = derive_key(password)
    token = Fernet(key).encrypt(plaintext)
    destination.write_bytes(salt + token)


def decrypt_file(input_path: str, output_path: str, password: str) -> None:
    source = Path(input_path)
    destination = Path(output_path)
    _validate_file_paths(source, destination)

    data = source.read_bytes()
    if len(data) <= SALT_SIZE_BYTES:
        log.error(f"Encrypted file '{source}' is too small to contain a salt and payload")
        raise CryptoError("File is too small to be a valid encrypted file")

    salt = data[:SALT_SIZE_BYTES]
    token = data[SALT_SIZE_BYTES:]

    key, _ = derive_key(password, salt)
    try:
        plaintext = Fernet(key).decrypt(token)
    except InvalidToken as exc:
        log.warning(
            f"Failed to decrypt file '{source}': incorrect password or corrupted file"
        )
        raise CryptoError(
            "Decryption failed: incorrect password or corrupted file"
        ) from exc

    destination.write_bytes(plaintext)
