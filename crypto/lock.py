from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable

from ..utils import prompt_password
from .encoding import compress, decompress, flatten, normalize
from .messages import decrypt_message, encrypt_message

PasswordPrompt = Callable[..., str]


@dataclass(slots=True)
class PasswordCache:
    prompt: PasswordPrompt = prompt_password
    _password: str | None = field(init=False, default=None, repr=False)

    def get(self, *, confirm: bool) -> str:
        if self._password is None:
            self._password = self.prompt(confirm=confirm)
        return self._password

    def clear(self) -> None:
        self._password = None


@dataclass(slots=True)
class LockService:
    password_cache: PasswordCache = field(default_factory=PasswordCache)

    def lock(self, input_str: str) -> str:
        password = self.password_cache.get(confirm=True)
        encrypted = encrypt_message(input_str, password)
        return normalize(compress(encrypted))

    def unlock(self, input_str: str) -> str:
        password = self.password_cache.get(confirm=False)
        decompressed = decompress(input_str)
        return flatten(decrypt_message(decompressed, password))

    def clear_password(self) -> None:
        self.password_cache.clear()


default_lock_service = LockService()


def lock(input_str: str) -> str:
    return default_lock_service.lock(input_str)


def unlock(input_str: str) -> str:
    return default_lock_service.unlock(input_str)


__all__ = ["LockService", "PasswordCache", "default_lock_service", "lock", "unlock"]
