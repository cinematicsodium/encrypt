from __future__ import annotations

from pathlib import Path

from logger import log

from ..types import FileData
from .paths import generate_unique_path


def get_file_data(file_path: Path | str) -> FileData | None:
    try:
        file_path = Path(file_path).resolve()

        if not file_path.exists() or not file_path.is_file():
            return None

        name = file_path.name
        if "__" in name and "init" not in name:
            return None

        try:
            content = file_path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            log.warning(f"Skipping non-utf8 file: {file_path}")
            return None

        return FileData(file_path=str(file_path), file_content=content)
    except Exception as exc:
        log.error(f"Error processing file '{file_path}': {exc}")
        return None


def save_file_data(filedata: FileData, *, dry_run: bool = False) -> Path | None:
    try:
        path = generate_unique_path(filedata["file_path"])
        if not dry_run:
            path.write_text(filedata["file_content"], encoding="utf-8")
        log.info(f"File written: {path}{' (dry-run)' if dry_run else ''}")
        return path
    except Exception as exc:
        log.error(f"Error writing file '{filedata['file_path']}': {exc}")
        return None
