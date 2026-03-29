from pathlib import Path

from .types import FileData


def format_path_str(path: Path | str) -> str:
    path_str = str(path).replace("\\", "/")
    path_str = path_str.split("Python/", 1)[-1]
    return path_str


def generate_file_data(file_path: Path | str, file_content: str) -> FileData:
    return FileData(
        file_path=format_path_str(file_path),
        file_content=file_content,
    )
