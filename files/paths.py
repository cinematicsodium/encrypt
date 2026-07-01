from __future__ import annotations

import logging
from pathlib import Path
from typing import Iterable, Iterator

from ..core.types import AnyPath

PROJECT_ROOT = Path().resolve()
SOURCE_FILE = PROJECT_ROOT / "files/file.txt"
if not SOURCE_FILE.exists():
    SOURCE_FILE = PROJECT_ROOT / "files/zfile.txt"
DEST_FOLDER = PROJECT_ROOT / "output"
DEFAULT_IGNORED_DIR_NAMES = ("__pycache__", ".git")

log = logging.getLogger(__name__)


def fetch_source_file_path() -> Path:
    source = SOURCE_FILE.resolve()
    parent_name = source.parent.name
    source_name = source.name
    default_str = f"{parent_name}/{source_name}" if parent_name != "." else source_name
    path_str = input(
        f"Enter the path to the encrypted file (default: {default_str}): "
    ).strip()
    return Path(path_str) if path_str else SOURCE_FILE


def generate_unique_path(pathstr: str, *, dest_folder: Path = DEST_FOLDER) -> Path:
    original = Path(pathstr)
    try:
        rel = original.resolve().relative_to(PROJECT_ROOT.resolve())
    except Exception:
        parts = [part for part in original.parts if part not in {original.anchor, "/"}]
        rel = Path(*parts[-4:]) if parts else Path(original.name)

    path = dest_folder / Path(str(rel).lstrip("/\\").replace("\\", "/"))
    path.parent.mkdir(parents=True, exist_ok=True)
    n = 1
    while path.exists():
        path = path.with_name(f"{path.stem}_[{n:03}]{path.suffix}")
        n += 1
    return path


def _normalize_paths(path: AnyPath | Iterable[AnyPath]) -> list[Path]:
    if path is None:
        return []
    if isinstance(path, (str, Path)):
        return [Path(path)]
    return [Path(value) for value in path if value is not None]


def _walk_dir(root: Path) -> Iterator[Path]:
    ignored_dirs = {*DEFAULT_IGNORED_DIR_NAMES, DEST_FOLDER.name}
    for child in root.iterdir():
        if child.is_dir():
            if child.name not in ignored_dirs:
                yield from _walk_dir(child)
        elif child.is_file() and child.resolve() != SOURCE_FILE.resolve():
            yield child


def _iter_candidate_files(paths: Iterable[Path]) -> Iterator[Path]:
    for path in paths:
        try:
            resolved = path.expanduser().resolve()
        except Exception:
            resolved = path

        if not resolved.exists():
            log.warning(f"Path does not exist: {path}")
        elif resolved.is_dir():
            yield from _walk_dir(resolved)
        elif resolved.is_file():
            yield resolved
