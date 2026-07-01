import json
import logging
from dataclasses import dataclass, field
from pathlib import Path

import pyperclip  # type: ignore[import-untyped]

from .lock import decrypt_text, encrypt_text

DATA_FILE = Path("encrypt") / "storage/data.json"

log = logging.getLogger(__name__)


@dataclass
class PasswordRegistry:
    data: dict[str, str] = field(
        default_factory=lambda: json.loads(DATA_FILE.read_text(encoding="utf-8"))
    )

    def get(self, key: str, raw: bool = False, clipboard: bool = False) -> str | None:
        key = key.lower()
        encrypted = self.data.get(key)

        if encrypted is None:
            return f"No password found for key {key!r}"

        if raw:
            output = encrypted
        else:
            try:
                decrypted = decrypt_text(encrypted)
                output = decrypted
            except Exception as e:
                err_msg = f"Failed to decrypt password for key {key!r}: {e}"
                if clipboard:
                    log.error(err_msg)
                    return None
                else:
                    output = err_msg
        return output if not clipboard else self.update_clipboard(key, output)

    def update_clipboard(self, key: str, val: str):
        pyperclip.copy(val)
        log.info(f"Password for {key!r} added to clipboard.")

    def add(self, key: str, val: str) -> str | None:
        key = key.lower()

        if key in self.data:
            return f"Password already exists for key {key!r}"

        try:
            encrypted = encrypt_text(val)
            self.data[key] = encrypted
            self.save()
            log.info(f"Password added successfully for key {key!r}")
            return None
        except Exception:
            return f"Failed to add password for key {key!r}"

    def update(self, key: str, val: str) -> str | None:
        key = key.lower()

        if key not in self.data:
            return f"Update failed: key not found {key!r}"

        try:
            encrypted = encrypt_text(val)
            self.data[key] = encrypted
            self.save()
            log.info(f"Password updated successfully for key {key!r}")
            return None
        except Exception:
            return f"Failed to update password for key {key!r}"

    def save(self) -> str | None:
        try:
            DATA_FILE.write_text(
                json.dumps(self.data, ensure_ascii=False, indent=4, sort_keys=True),
                encoding="utf-8",
            )
            log.info("Password data saved successfully")
            return None
        except Exception:
            return f"Failed to save password data to {DATA_FILE}"


passwords = PasswordRegistry()
