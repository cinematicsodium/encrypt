from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable

from logger import log

from ..crypto.lock import lock, unlock
from ..types import AnyPath, FileData
from .data import get_file_data
from .paths import _iter_candidate_files, _normalize_paths, fetch_source_file_path


def encrypt_data(data: dict | list) -> str:
    data_str = json.dumps(data, indent=2, ensure_ascii=False, sort_keys=True)
    return lock(data_str)


def decrypt_file_data(
    encrypted_str: str | None = None,
    *,
    encrypted_path: Path | str | None = None,
) -> list[FileData]:
    try:
        if encrypted_str is None:
            path = Path(encrypted_path) if encrypted_path is not None else fetch_source_file_path()
            encrypted_str = path.read_text(encoding="utf-8")

        data_str = unlock(encrypted_str)
        raw = json.loads(data_str)

        if not isinstance(raw, list):
            log.error("Decrypted JSON was not a list; expected list[FileData].")
            return []

        data: list[FileData] = []
        for item in raw:
            if not isinstance(item, dict):
                continue
            file_path = item.get("file_path")
            file_content = item.get("file_content")
            if isinstance(file_path, str) and isinstance(file_content, str):
                data.append(FileData(file_path=file_path, file_content=file_content))

        return data
    except Exception as exc:
        log.error(f"Error reading data: {exc}")
        return []


def extract_and_encrypt_file_data(path: AnyPath | Iterable[AnyPath]) -> str:
    paths = _normalize_paths(path)
    data: list[FileData] = []

    for candidate in _iter_candidate_files(paths):
        file_data = get_file_data(candidate)
        if file_data is not None:
            data.append(file_data)

    if not data:
        log.warning("No files found to encrypt.")

    return encrypt_data(data)
