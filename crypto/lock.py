from __future__ import annotations

from ..utils import prompt_password
from .encoding import compress, decompress, flatten, normalize
from .messages import decrypt_message, encrypt_message

PASSWORD: str | None = None


def _ensure_password(confirm: bool) -> None:
    global PASSWORD
    if PASSWORD is None:
        PASSWORD = prompt_password(confirm=confirm)


def lock(input_str: str) -> str:
    _ensure_password(confirm=True)
    encrypted = encrypt_message(input_str, PASSWORD)
    return normalize(compress(encrypted))


def unlock(input_str: str) -> str:
    _ensure_password(confirm=False)
    decompressed = decompress(input_str)
    return flatten(decrypt_message(decompressed, PASSWORD))
