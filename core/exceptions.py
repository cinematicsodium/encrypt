from __future__ import annotations


class EncryptError(Exception):
    """Base exception for the encrypt package."""

    def __init__(self, message: str = "", *, context: object | None = None) -> None:
        self.context = context
        if context is not None:
            message = f"{message} [{context}]" if message else str(context)
        super().__init__(message)


class CryptoError(EncryptError):
    """Cryptographic operation failed."""


class DecryptionError(CryptoError):
    """Decryption failed — wrong password or corrupted data."""


class EncryptionError(CryptoError):
    """Encryption operation failed."""


class KeyDerivationError(CryptoError):
    """Key derivation failed."""


class PasswordError(EncryptError):
    """Password validation failed."""


class FileValidationError(EncryptError):
    """File path or size validation failed."""


class EncodingError(EncryptError):
    """Encoding or compression operation failed."""


class DataFormatError(EncryptError):
    """Data structure or format is invalid."""


class FileOperationError(EncryptError):
    """File I/O operation failed."""
