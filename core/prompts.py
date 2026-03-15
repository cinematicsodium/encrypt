from __future__ import annotations

from getpass import getpass

from ..constants import PASSWORD_MAX_ATTEMPTS
from .exceptions import PasswordError


def prompt_password(
    *, confirm: bool = True, max_attempts: int = PASSWORD_MAX_ATTEMPTS
) -> str:
    for i in range(max_attempts):
        password = getpass("Enter encryption key/password: ")

        if not password:
            print(f"Attempt {i + 1}/{max_attempts}: Password cannot be empty.")
            continue

        if confirm and getpass("Confirm password: ") != password:
            print(f"Attempt {i + 1}/{max_attempts}: Passwords do not match.")
            continue

        return password

    raise PasswordError(
        f"Failed to provide a valid password after {max_attempts} attempts."
    )
