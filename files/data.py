from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from ..core.logging import log
from ..core.types import FileData
from .paths import UniquePathGenerator


@dataclass(slots=True)
class FileDataRepository:
    path_generator: UniquePathGenerator = field(default_factory=UniquePathGenerator)

    def get(self, file_path: Path | str) -> FileData | None:
        try:
            resolved_path = Path(file_path).resolve()

            if not resolved_path.exists() or not resolved_path.is_file():
                return None

            if self._should_skip(resolved_path):
                return None

            try:
                content = resolved_path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                log.warning(f"Skipping non-utf8 file: {resolved_path}")
                return None

            return FileData(
                file_path=self.format_path_str(resolved_path),
                file_content=content,
            )
        except Exception as exc:
            log.error(f"Error processing file '{file_path}': {exc}")
            return None

    def format_path_str(self, path: Path) -> str:
        path = str(path).replace("\\", "/")
        path = path.split("Python/", 1)[-1]
        return path

    def save(self, filedata: FileData, *, dry_run: bool = False) -> Path | None:
        try:
            path = self.path_generator.generate(self.format_path_str(filedata["file_path"]))
            if not dry_run:
                path.write_text(filedata["file_content"], encoding="utf-8")
            log.info(f"File written: {path}{' (dry-run)' if dry_run else ''}")
            return path
        except Exception as exc:
            log.error(f"Error writing file '{filedata['file_path']}': {exc}")
            return None

    @staticmethod
    def _should_skip(file_path: Path) -> bool:
        name = file_path.name
        return "__" in name and "init" not in name


def get_file_data(file_path: Path | str) -> FileData | None:
    return FileDataRepository().get(file_path)


def save_file_data(filedata: FileData, *, dry_run: bool = False) -> Path | None:
    return FileDataRepository().save(filedata, dry_run=dry_run)
