from __future__ import annotations

from .files.data import get_file_data, save_file_data
from .files.paths import (
    _iter_candidate_files,
    _normalize_paths,
    _walk_dir,
    fetch_source_file_path,
    generate_unique_path,
)
from .files.pipeline import (
    decrypt_file_data,
    encrypt_data,
    extract_and_encrypt_file_data,
)
from .logger import log
from .types import AnyPath, DirPath, FileData, FilePath, PathStr

__all__ = [
    "AnyPath",
    "DirPath",
    "FileData",
    "FilePath",
    "PathStr",
    "_iter_candidate_files",
    "_normalize_paths",
    "_walk_dir",
    "decrypt_file_data",
    "encrypt_data",
    "extract_and_encrypt_file_data",
    "fetch_source_file_path",
    "generate_unique_path",
    "get_file_data",
    "save_file_data",
]


def main() -> None:
    log.info("Starting file processing...")
    data = decrypt_file_data()
    written = 0
    for filedata in data:
        if save_file_data(filedata) is not None:
            written += 1
    log.info(f"File processing completed. Files written: {written}")


if __name__ == "__main__":
    main()
