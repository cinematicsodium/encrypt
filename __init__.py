"""Password-based authenticated encryption for text and files."""

from .cipher import (
    DecryptError,
    confirm_password,
    decrypt_file,
    decrypt_text,
    encrypt_file,
    encrypt_text,
    get_password,
)

__all__ = [
    "DecryptError",
    "confirm_password",
    "decrypt_file",
    "decrypt_text",
    "encrypt_file",
    "encrypt_text",
    "get_password",
]
