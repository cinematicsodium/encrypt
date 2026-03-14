from __future__ import annotations

from dataclasses import dataclass, field

from .files.data import FileDataRepository, get_file_data, save_file_data
from .files.paths import (
    PathCollector,
    SourcePathPrompt,
    UniquePathGenerator,
    _iter_candidate_files,
    _normalize_paths,
    _walk_dir,
    fetch_source_file_path,
    generate_unique_path,
)
from .files.pipeline import (
    FileDataCipher,
    decrypt_file_data,
    encrypt_data,
    extract_and_encrypt_file_data,
)
from .logger import log
from .types import AnyPath, DirPath, FileData, FilePath, PathStr

__all__ = [
    "AnyPath",
    "FileDataCipher",
    "FileDataRepository",
    "DirPath",
    "FileData",
    "FilePath",
    "PathCollector",
    "PathStr",
    "SourcePathPrompt",
    "UniquePathGenerator",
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


@dataclass(slots=True)
class PathManagerApplication:
    cipher: FileDataCipher = field(default_factory=FileDataCipher)
    repository: FileDataRepository = field(default_factory=FileDataRepository)

    def run(self) -> int:
        log.info("Starting file processing...")
        data = self.cipher.decrypt_file_data()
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
