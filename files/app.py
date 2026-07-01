from __future__ import annotations

import logging
from dataclasses import dataclass, field

from ..core.exceptions import EncryptError
from .data import FileDataRepository
from .pipeline import FileDataCipher

log = logging.getLogger(__name__)


@dataclass(slots=True)
class PathManagerApplication:
    cipher: FileDataCipher = field(default_factory=FileDataCipher)
    repository: FileDataRepository = field(default_factory=FileDataRepository)

    def run(self) -> int:
        log.info("Starting file processing...")
        try:
            data = self.cipher.decrypt_file_data()
        except EncryptError as exc:
            log.error(f"Failed to decrypt file data: {exc}")
            return 0
        written = 0
        for filedata in data:
            if self.repository.save(filedata) is not None:
                written += 1
        log.info(f"File processing completed. Files written: {written}")
        return written


default_application = PathManagerApplication()


def main() -> None:
    default_application.run()


if __name__ == "__main__":
    main()
