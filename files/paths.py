from __future__ import annotations

import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Iterator

from ..core.constants import (
    DEFAULT_IGNORED_DIR_NAMES,
    DEST_FOLDER,
    PROJECT_ROOT,
    SOURCE_FILE,
)
from ..core.types import AnyPath

log = logging.getLogger(__name__)


@dataclass(slots=True)
class SourcePathPrompt:
    source_file: Path = SOURCE_FILE

    def fetch(self) -> Path:
        source = self.source_file.resolve()
        parent_name = source.parent.name
        source_name = source.name
        default_str = (
            f"{parent_name}/{source_name}" if parent_name != "." else source_name
        )
        path_str = input(
            f"Enter the path to the encrypted file (default: {default_str}): "
        ).strip()
        return Path(path_str) if path_str else self.source_file


@dataclass(slots=True)
class UniquePathGenerator:
    project_root: Path = PROJECT_ROOT
    dest_folder: Path = DEST_FOLDER

    def generate(self, pathstr: str) -> Path:
        try:
            original = Path(pathstr)
            rel = self._relative_path(original)
            path = self.dest_folder / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            n = 1
            while path.exists():
                path = path.with_name(f"{path.stem}_[{n:03}]{path.suffix}")
                n += 1
            return path
        except Exception as exc:
            log.error(f"Error processing path '{pathstr}': {exc}")
            raise

    def _relative_path(self, original: Path) -> Path:
        try:
            rel = original.resolve().relative_to(self.project_root.resolve())
        except Exception:
            parts = [p for p in original.parts if p not in {original.anchor, "/"}]
            rel = Path(*parts[-4:]) if parts else Path(original.name)

        return Path(str(rel).lstrip("/\\").replace("\\", "/"))


@dataclass(slots=True)
class PathCollector:
    source_file: Path = SOURCE_FILE
    output_dir_name: str = DEST_FOLDER.name
    ignored_dir_names: tuple[str, ...] = DEFAULT_IGNORED_DIR_NAMES

    def normalize(self, path: AnyPath | Iterable[AnyPath]) -> list[Path]:
        if path is None:
            return []

        if isinstance(path, (str, Path)):
            return [Path(path)]

        normalized: list[Path] = []
        for value in path:
            if value is None:
                continue
            normalized.append(Path(value))
        return normalized

    def walk_dir(self, root: Path) -> Iterator[Path]:
        ignored_dirs = {*self.ignored_dir_names, self.output_dir_name}
        for child in root.iterdir():
            if child.is_dir():
                if child.name in ignored_dirs:
                    continue
                yield from self.walk_dir(child)
                continue

            if child.is_file():
                if child.resolve() == self.source_file.resolve():
                    continue
                yield child

    def iter_candidate_files(self, paths: Iterable[Path]) -> Iterator[Path]:
        for path in paths:
            try:
                resolved = path.expanduser().resolve()
            except Exception:
                resolved = path

            if not resolved.exists():
                log.warning(f"Path does not exist: {path}")
                continue

            if resolved.is_dir():
                yield from self.walk_dir(resolved)
                continue

            if resolved.is_file():
                yield resolved


_default_source_prompt = SourcePathPrompt()
_default_path_generator = UniquePathGenerator()
_default_path_collector = PathCollector()


def fetch_source_file_path() -> Path:
    return _default_source_prompt.fetch()


def generate_unique_path(pathstr: str, *, dest_folder: Path = DEST_FOLDER) -> Path:
    if dest_folder == _default_path_generator.dest_folder:
        return _default_path_generator.generate(pathstr)

    return UniquePathGenerator(dest_folder=dest_folder).generate(pathstr)


def _normalize_paths(path: AnyPath | Iterable[AnyPath]) -> list[Path]:
    return _default_path_collector.normalize(path)


def _walk_dir(root: Path) -> Iterator[Path]:
    return _default_path_collector.walk_dir(root)


def _iter_candidate_files(paths: Iterable[Path]) -> Iterator[Path]:
    return _default_path_collector.iter_candidate_files(paths)


__all__ = [
    "PathCollector",
    "SourcePathPrompt",
    "UniquePathGenerator",
    "_iter_candidate_files",
    "_normalize_paths",
    "_walk_dir",
    "fetch_source_file_path",
    "generate_unique_path",
]
