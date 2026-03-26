from .encoding import compress, decompress, flatten, normalize
from .files import decrypt_file, encrypt_file
from .keys import (
    PasswordError,
    derive_key,
    generate_random_key,
)
from .lock import LockService, PasswordCache, default_lock_service, lock, unlock
from .messages import (
    DecryptionError,
    EncodingError,
    EncryptionError,
    decrypt_message,
    encrypt_message,
)

__all__ = [
    "DecryptionError",
    "EncodingError",
    "EncryptionError",
    "LockService",
    "PasswordCache",
    "PasswordError",
    "compress",
    "default_lock_service",
    "decompress",
    "decrypt_file",
    "decrypt_message",
    "derive_key",
    "encrypt_file",
    "encrypt_message",
    "flatten",
    "generate_random_key",
    "lock",
    "normalize",
    "unlock",
]
