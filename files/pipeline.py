from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Iterable

from ..crypto.lock import lock, unlock
from ..core.exceptions import DataFormatError, EncryptError, FileOperationError
from ..core.logging import log
from ..core.types import AnyPath, FileData
from .data import FileDataRepository
from .paths import PathCollector, SourcePathPrompt


@dataclass(slots=True)
class FileDataCipher:
    repository: FileDataRepository = field(default_factory=FileDataRepository)
    path_collector: PathCollector = field(default_factory=PathCollector)
    source_prompt: SourcePathPrompt = field(default_factory=SourcePathPrompt)
    encrypt_text: Callable[[str], str] = lock
    decrypt_text: Callable[[str], str] = unlock

    def encrypt_data(self, data: dict | list) -> str:
        data_str = json.dumps(data, indent=2, ensure_ascii=False, sort_keys=True)
        return self.encrypt_text(data_str)

    def decrypt_file_data(
        self,
        encrypted_str: str | None = None,
        *,
        encrypted_path: Path | str | None = None,
        output_path: Path | str | None = None,
    ) -> list[FileData]:
        payload = encrypted_str
        if payload is None:
            path = (
                Path(encrypted_path)
                if encrypted_path is not None
                else self.source_prompt.fetch()
            )
            try:
                payload = path.read_text(encoding="utf-8")
            except OSError as exc:
                raise FileOperationError(
                    "Cannot read encrypted file", context=str(path)
                ) from exc

        data_str = self.decrypt_text(payload)

        try:
            raw = json.loads(data_str)
        except json.JSONDecodeError as exc:
            raise DataFormatError("Decrypted content is not valid JSON") from exc

        if not isinstance(raw, list):
            raise DataFormatError(
                f"Expected a JSON list, got {type(raw).__name__}"
            )

        data: list[FileData] = []
        skipped_items = 0
        for item in raw:
            if not isinstance(item, dict):
                skipped_items += 1
                continue
            file_path = item.get("file_path")
            file_content = item.get("file_content")
            if isinstance(file_path, str) and isinstance(file_content, str):
                path = self.format_path_str(Path(file_path))
                data.append(
                    FileData(file_path=path, file_content=file_content)
                )
                continue
            skipped_items += 1

        if skipped_items:
            log.warning(
                f"Skipped {skipped_items} malformed item{'s' if skipped_items != 1 else ''}"
            )

        if output_path is not None:
            output = Path(output_path)
            output_data = json.dumps(
                data, indent=2, ensure_ascii=False, sort_keys=True
            )
            try:
                output.write_text(output_data, encoding="utf-8")
            except OSError as exc:
                raise FileOperationError(
                    "Cannot write decrypted output", context=str(output)
                ) from exc

        return data

    def format_path_str(self, path: Path) -> str:
        path = str(path).replace("\\", "/")
        path = path.split("Python/", 1)[-1]
        return path


    def extract_and_encrypt_file_data(
        self, path: AnyPath | Iterable[AnyPath], output_path: Path | str | None = None
    ) -> str:
        paths = self.path_collector.normalize(path)
        data: list[FileData] = []

        for candidate in self.path_collector.iter_candidate_files(paths):
            file_data = self.repository.get(candidate)
            if file_data is not None:
                data.append(file_data)

        if not data:
            log.warning("No files found to encrypt.")

        encrypted_data = self.encrypt_data(data)

        if output_path is not None:
            out = Path(output_path)
            try:
                out.write_text(encrypted_data, encoding="utf-8")
            except OSError as exc:
                raise FileOperationError(
                    "Cannot write encrypted output", context=str(out)
                ) from exc

        return encrypted_data


_default_file_data_cipher = FileDataCipher()


def encrypt_data(data: dict | list) -> str:
    return _default_file_data_cipher.encrypt_data(data)


def decrypt_file_data(
    encrypted_str: str | None = None,
    *,
    encrypted_path: Path | str | None = None,
    output_path: Path | str | None = None,
) -> list[FileData]:
    try:
        return _default_file_data_cipher.decrypt_file_data(
            encrypted_str,
            encrypted_path=encrypted_path,
            output_path=output_path,
        )
    except KeyboardInterrupt:
        print()
        log.warning("Decryption interrupted by user.")
        return []
    except EncryptError as exc:
        log.error(f"Failed to decrypt file data: {exc}")
        return []


def extract_and_encrypt_file_data(
    path: AnyPath | Iterable[AnyPath], output_path: Path | str | None = None
) -> str:
    try:
        return _default_file_data_cipher.extract_and_encrypt_file_data(
            path, output_path=output_path
        )
    except KeyboardInterrupt:
        print()
        log.warning("Encryption interrupted by user.")
        return ""
    except EncryptError as exc:
        log.error(f"Failed to encrypt file data: {exc}")
        return ""


__all__ = [
    "FileDataCipher",
    "decrypt_file_data",
    "encrypt_data",
    "extract_and_encrypt_file_data",
]
