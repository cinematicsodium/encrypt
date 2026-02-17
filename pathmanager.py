from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable, Iterator, Optional, TypeAlias, TypedDict

from encrypt import vault
from logger import log

SOURCE_FILE = Path("file.txt")
DEST_FOLDER = Path("output")
PROJECT_ROOT = Path(__file__).resolve().parents[1]

PathStr: TypeAlias = str
FilePath: TypeAlias = Path
DirPath: TypeAlias = Path
AnyPath: TypeAlias = Optional[PathStr | FilePath | DirPath]


class FileData(TypedDict):
    file_path: str
    file_content: str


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
    except Exception as e:
        log.error(f"Error processing path '{pathstr}': {e}")
        raise


def save_file_data(filedata: FileData, *, dry_run: bool = False) -> Path | None:
    try:
        path = generate_unique_path(filedata["file_path"])
        if not dry_run:
            path.write_text(filedata["file_content"], encoding="utf-8")
        log.info(f"File written: {path}{' (dry-run)' if dry_run else ''}")
        return path
    except Exception as e:
        log.error(f"Error writing file '{filedata['file_path']}': {e}")
        return None


def _normalize_paths(path: AnyPath) -> list[Path]:
    if isinstance(path, (str, Path)):
        return [Path(path)]
    return [Path(p) for p in path]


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


def get_file_data(file_path: Path | str) -> FileData | None:
    try:
        file_path = Path(file_path).resolve()

        if not file_path.exists():
            return None

        if not file_path.is_file():
            return None

        name = file_path.name

        if "__" in name and "init" not in name:
            return None

        try:
            content = file_path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            log.warning(f"Skipping non-utf8 file: {file_path}")
            return None

        return FileData(
            file_path=str(file_path),
            file_content=content,
        )
    except Exception as e:
        log.error(f"Error processing file '{file_path}': {e}")
        return None


def extract_and_encrypt_file_data(path: AnyPath | list[AnyPath]) -> str:
    paths = _normalize_paths(path)
    data: list[FileData] = []
    for candidate in _iter_candidate_files(paths):
        file_data = get_file_data(candidate)
        if file_data is not None:
            data.append(file_data)

    if not data:
        log.warning("No files found to encrypt.")

    return encrypt_data(data)


def encrypt_data(data: dict | list) -> str:
    data_str = json.dumps(data, indent=2, ensure_ascii=False, sort_keys=True)
    encrypted = vault.lock(data_str)
    return encrypted


def decrypt_file_data(
    encrypted_str: str | None = None,
    *,
    encrypted_path: Path | str | None = None,
) -> list[FileData]:
    try:
        if encrypted_str is None:
            if encrypted_path is not None:
                path = Path(encrypted_path)
            else:
                path = fetch_source_file_path()
            encrypted_str = path.read_text(encoding="utf-8")
        data_str = vault.unlock(encrypted_str)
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
    except Exception as e:
        log.error(f"Error reading data: {e}")
        return []


def main() -> None:
    log.info("Starting file processing...")
    data = decrypt_file_data()
    written = 0
    for filedata in data:
        if save_file_data(filedata) is not None:
            written += 1
    log.info(f"File processing completed. Files written: {written}")


if __name__ == "__main__":
    main()
