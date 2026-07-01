from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Iterable

from ..core.exceptions import DataFormatError, EncryptError, FileOperationError
from ..core.types import AnyPath, FileData
from ..core.utils import generate_file_data
from ..crypto.lock import decrypt_text, encrypt_text
from .data import get_file_data
from .paths import _iter_candidate_files, _normalize_paths, fetch_source_file_path

log = logging.getLogger(__name__)


def encrypt_data(data: dict | list) -> str:
    return encrypt_text(json.dumps(data, indent=2, ensure_ascii=False, sort_keys=True))


def decrypt_file_data(
    encrypted_str: str | None = None,
    *,
    encrypted_path: Path | str | None = None,
    output_path: Path | str | None = None,
) -> list[FileData]:
    try:
        payload = encrypted_str
        if payload is None:
            path = Path(encrypted_path) if encrypted_path is not None else fetch_source_file_path()
            try:
                payload = path.read_text(encoding="utf-8")
            except OSError as exc:
                raise FileOperationError(
                    "Cannot read encrypted file", context=str(path)
                ) from exc

        data_str = decrypt_text(payload)
        try:
            raw = json.loads(data_str)
        except json.JSONDecodeError as exc:
            raise DataFormatError("Decrypted content is not valid JSON") from exc

        if not isinstance(raw, list):
            raise DataFormatError(f"Expected a JSON list, got {type(raw).__name__}")

        data: list[FileData] = []
        skipped_items = 0
        for item in raw:
            if not isinstance(item, dict):
                skipped_items += 1
                continue
            file_path = item.get("file_path")
            file_content = item.get("file_content")
            if isinstance(file_path, str) and isinstance(file_content, str):
                data.append(generate_file_data(file_path, file_content))
                continue
            skipped_items += 1

        if skipped_items:
            log.warning(
                f"Skipped {skipped_items} malformed item{'s' if skipped_items != 1 else ''}"
            )

        if output_path is not None:
            output = Path(output_path)
            output_data = json.dumps(data, indent=2, ensure_ascii=False, sort_keys=True)
            try:
                output.write_text(output_data, encoding="utf-8")
            except OSError as exc:
                raise FileOperationError(
                    "Cannot write decrypted output", context=str(output)
                ) from exc

        return data
    except KeyboardInterrupt:
        log.warning("Decryption interrupted by user.")
        return []
    except EncryptError as exc:
        log.error(f"Failed to decrypt file data: {exc}")
        return []


def extract_and_encrypt_file_data(
    path: AnyPath | Iterable[AnyPath], output_path: Path | str | None = None
) -> str:
    try:
        data = [
            file_data
            for candidate in _iter_candidate_files(_normalize_paths(path))
            if (file_data := get_file_data(candidate)) is not None
        ]
        if not data:
            log.warning("No files found to encrypt.")

        encrypted_data = encrypt_data(data)
        if output_path is not None:
            out = Path(output_path)
            try:
                out.write_text(encrypted_data, encoding="utf-8")
            except OSError as exc:
                raise FileOperationError(
                    "Cannot write encrypted output", context=str(out)
                ) from exc
        return encrypted_data
    except KeyboardInterrupt:
        print()
        log.warning("Encryption interrupted by user.")
        return ""
    except EncryptError as exc:
        log.error(f"Failed to encrypt file data: {exc}")
        return ""
