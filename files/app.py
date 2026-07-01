from __future__ import annotations

import logging

from .data import save_file_data
from .pipeline import decrypt_file_data

log = logging.getLogger(__name__)


def main() -> None:
    log.info("Starting file processing...")
    written = sum(save_file_data(filedata) is not None for filedata in decrypt_file_data())
    log.info(f"File processing completed. Files written: {written}")


if __name__ == "__main__":
    main()
