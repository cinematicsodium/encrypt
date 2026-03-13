from __future__ import annotations

import base64

from cryptography.fernet import Fernet, InvalidToken

from .keys import SALT_SIZE_BYTES, CryptoError, derive_key


def encrypt_message(message: str, password: str) -> str:
    if not message:
        raise ValueError("Message cannot be empty")

    key, salt = derive_key(password)
    token = Fernet(key).encrypt(message.encode("utf-8"))
    raw_token = base64.urlsafe_b64decode(token)
    return base64.urlsafe_b64encode(salt + raw_token).decode("ascii")


def decrypt_message(encrypted_data: str, password: str) -> str:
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
