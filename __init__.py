"""Password-based authenticated encryption for text and files."""

from .cipher import (
    DecryptError,
    decrypt_file,
    decrypt_text,
    encrypt_file,
    encrypt_text,
)

__all__ = [
    "DecryptError",
    "decrypt_file",
    "decrypt_text",
    "encrypt_file",
    "encrypt_text",
]
