from __future__ import annotations

import logging
from dataclasses import dataclass, field

from .data import FileDataRepository
from .pipeline import decrypt_file_data

log = logging.getLogger(__name__)


@dataclass(slots=True)
class PathManagerApplication:
    repository: FileDataRepository = field(default_factory=FileDataRepository)

    def run(self) -> int:
        log.info("Starting file processing...")
        data = decrypt_file_data()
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
