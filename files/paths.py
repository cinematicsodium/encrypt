from __future__ import annotations

from pathlib import Path
from typing import Iterable, Iterator

from logger import log

from ..config import DEST_FOLDER, PROJECT_ROOT, SOURCE_FILE
from ..types import AnyPath


def fetch_source_file_path() -> Path:
    source = SOURCE_FILE.resolve()
    parent_name = source.parent.name
    source_name = source.name
    default_str = f"{parent_name}/{source_name}" if parent_name != "." else source_name
    path_str = input(
        f"Enter the path to the encrypted file (default: {default_str}): "
    ).strip()
    path = Path(path_str) if path_str else SOURCE_FILE
    return path


def generate_unique_path(pathstr: str, *, dest_folder: Path = DEST_FOLDER) -> Path:
    try:
        original = Path(pathstr)
        try:
            rel = original.resolve().relative_to(PROJECT_ROOT.resolve())
        except Exception:
            parts = [p for p in original.parts if p not in {original.anchor, "/"}]
            rel = Path(*parts[-4:]) if parts else Path(original.name)

        rel = Path(str(rel).lstrip("/\\").replace("\\", "/"))
        path = dest_folder / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        n = 1
        while path.exists():
            path = path.with_name(f"{path.stem}_[{n:03}]{path.suffix}")
            n += 1
        return path
    except Exception as exc:
        log.error(f"Error processing path '{pathstr}': {exc}")
        raise


def _normalize_paths(path: AnyPath | Iterable[AnyPath]) -> list[Path]:
    if path is None:
        return []

    if isinstance(path, (str, Path)):
        return [Path(path)]

    normalized: list[Path] = []
    for p in path:
        if p is None:
            continue
        normalized.append(Path(p))
    return normalized


def _walk_dir(root: Path) -> Iterator[Path]:
    for child in root.iterdir():
        if child.is_dir():
            if child.name in {"__pycache__", ".git", DEST_FOLDER.name}:
                continue
            yield from _walk_dir(child)
            continue

        if child.is_file():
            if child.resolve() == SOURCE_FILE.resolve():
                continue
            yield child


def _iter_candidate_files(paths: Iterable[Path]) -> Iterator[Path]:
    for p in paths:
        try:
            resolved = p.expanduser().resolve()
        except Exception:
            resolved = p

        if not resolved.exists():
            log.warning(f"Path does not exist: {p}")
            continue

        if resolved.is_dir():
            yield from _walk_dir(resolved)
            continue

        if resolved.is_file():
            yield resolved
