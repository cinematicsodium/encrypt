from __future__ import annotations

import logging
from pathlib import Path

from ..types import FileData
from ..utils import format_path_str, generate_file_data
from .paths import generate_unique_path

log = logging.getLogger(__name__)


def get_file_data(file_path: Path | str, base_dir_name: str) -> FileData | None:
    try:
        resolved_path = Path(file_path).resolve()
        if not resolved_path.is_file():
            return None
        if "__" in resolved_path.name and "init" not in resolved_path.name:
            return None
        try:
            content = resolved_path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            log.warning(f"Skipping non-utf8 file: {resolved_path}")
            return None
        return generate_file_data(resolved_path, content, base_dir_name)
    except Exception as exc:
        log.error(f"Error processing file '{file_path}': {exc}")
        return None


def save_file_data(filedata: FileData, *, dry_run: bool = False) -> Path | None:
    try:
        path = generate_unique_path(format_path_str(filedata["file_path"]))
        if not dry_run:
            path.write_text(filedata["file_content"], encoding="utf-8")
        log.info(f"File written: {path}{' (dry-run)' if dry_run else ''}")
        return path
    except Exception as exc:
        log.error(f"Error writing file '{filedata['file_path']}': {exc}")
        return None
