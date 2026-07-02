from pathlib import Path

from .types import FileData


def format_path_str(path: Path | str, base_dir_name: str) -> str:
    path_str = str(path).replace("\\", "/")
    if base_dir_name:
        return path_str.split(base_dir_name, 1)[-1].lstrip("/\\")
    return path_str


def generate_file_data(
    file_path: Path | str, file_content: str, base_dir_name: str
) -> FileData:
    try:
        return FileData(
            file_path=format_path_str(file_path, base_dir_name),
            file_content=file_content,
        )
    except Exception as exc:
        raise ValueError(
            f"Invalid file data: file_path={file_path}, file_content={file_content}"
        ) from exc
