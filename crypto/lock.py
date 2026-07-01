from __future__ import annotations

from ..core.prompts import prompt_password
from .encoding import compress, decompress, normalize
from .messages import decrypt_message, encrypt_message

_password: str | None = None


def _get_password(*, confirm: bool) -> str:
    global _password
    if _password is None:
        _password = prompt_password(confirm=confirm)
    return _password


def encrypt_text(input_str: str) -> str:
    return normalize(compress(encrypt_message(input_str, _get_password(confirm=True))))


def decrypt_text(input_str: str) -> str:
    return decrypt_message(decompress(input_str), _get_password(confirm=False))
