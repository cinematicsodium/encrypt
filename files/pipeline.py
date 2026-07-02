from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Iterable

from encrypt.core.exceptions import DataFormatError, EncryptError, FileOperationError
from encrypt.crypto.lock import decrypt_text, encrypt_text
from encrypt.types import AnyPath, FileData, PathStr
from encrypt.utils import generate_file_data
from encrypt.files.data import get_file_data
from encrypt.files.paths import (
    _iter_candidate_files,
    _normalize_paths,
    fetch_source_file_path,
)

log = logging.getLogger(__name__)

PYTHON_ROOT_NAME = "Python"


def encrypt_data(data: dict | list) -> str:
    return encrypt_text(json.dumps(data, indent=2, ensure_ascii=False, sort_keys=True))


def decrypt_file_data(
    encrypted_str: str | None = None,
    *,
    encrypted_path: PathStr | None = None,
    output_path: PathStr | None = None,
    base_dir_name: str = "Python",
) -> list[FileData]:
    try:
        payload = load_encrypted_data(encrypted_str, encrypted_path)

        data_str = decrypt_text(payload)
        raw = extract_json_list(data_str)

        data: list[FileData] = []
        skipped_items = 0

        for item in raw:
            file_data = extract_file_data(item, base_dir_name)
            if file_data is not None:
                data.append(file_data)
                continue
            skipped_items += 1

        if skipped_items:
            log.warning(
                f"Skipped {skipped_items} malformed item{'s' if skipped_items != 1 else ''}"
            )

        save_decrypted_data(output_path, data)

        return data
    except EncryptError as exc:
        log.error(f"Failed to decrypt file data: {exc}")
        return []


def save_decrypted_data(output_path: PathStr | None, data: list[FileData]):
    if output_path is not None:
        output = Path(output_path)
        output_data = json.dumps(data, indent=2, ensure_ascii=False, sort_keys=True)
        try:
            output.write_text(output_data, encoding="utf-8")
        except OSError as exc:
            raise FileOperationError(
                "Cannot write decrypted output", context=str(output)
            ) from exc


def extract_file_data(item: dict, base_dir_name: str) -> FileData | None:
    try:
        file_path = item.get("file_path")
        file_content = item.get("file_content")
        return generate_file_data(file_path, file_content, base_dir_name)
    except (TypeError, ValueError) as exc:
        return None


def extract_json_list(data_str: str) -> list:
    try:
        raw = json.loads(data_str)
    except json.JSONDecodeError as exc:
        raise DataFormatError("Decrypted content is not valid JSON") from exc

    if not isinstance(raw, list):
        raise DataFormatError(f"Expected a JSON list, got {type(raw).__name__}")
    return raw


def load_encrypted_data(
    encrypted_str: str | None, encrypted_path: PathStr | None
) -> str:
    payload = encrypted_str
    if payload is None:
        path = (
            Path(encrypted_path)
            if encrypted_path is not None
            else fetch_source_file_path()
        )
        try:
            payload = path.read_text(encoding="utf-8")
        except OSError as exc:
            raise FileOperationError(
                "Cannot read encrypted file", context=str(path)
            ) from exc

    return payload


def _resolve_output_path(source: Path, root: Path | None, base: str | None) -> Path:
    if base and base in source.parts:
        source = Path(*source.parts[source.parts.index(base) + 1 :])
        if not source.parts:
            raise ValueError(f"Path ends at base directory {base!r}.")

    if root is None:
        return source.resolve()

    relative = Path(*source.parts[1:]) if source.is_absolute() else source
    destination = (root / relative).resolve()
    if not destination.is_relative_to(root):
        raise ValueError(f"Decrypted path escapes output directory: {source}")
    return destination


def decrypt_files_and_save(
    *,
    encrypted_str: str | None = None,
    encrypted_path: PathStr | None = None,
    output_dir: PathStr | None = None,
    base_dir_name: str = PYTHON_ROOT_NAME,
    dry_run: bool = False,
) -> list[Path]:
    if (encrypted_str is None) == (encrypted_path is None):
        raise ValueError("Provide exactly one of encrypted_str or encrypted_path.")

    data = decrypt_file_data(encrypted_str, encrypted_path=encrypted_path)
    if not data:
        raise ValueError("No data found in the decrypted content.")

    root = Path(output_dir).expanduser().resolve() if output_dir else None
    base = base_dir_name.strip() if base_dir_name else None
    paths: list[Path] = []

    for item in data:
        destination = _resolve_output_path(
            Path(item["file_path"]).expanduser(), root, base
        )

        if not dry_run:
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_text(item["file_content"], encoding="utf-8")
        paths.append(destination)

    return paths


def encrypt_files_and_save(
    path: AnyPath | Iterable[AnyPath],
    output_path: PathStr | None = None,
    base_dir_name: str = PYTHON_ROOT_NAME,
) -> str:
    try:
        data = [
            file_data
            for candidate in _iter_candidate_files(_normalize_paths(path))
            if (file_data := get_file_data(candidate, base_dir_name)) is not None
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
