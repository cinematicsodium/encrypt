from pathlib import Path


def format_path_str(path: Path | str) -> str:
    path_str = str(path).replace("\\", "/")
    path_str = path_str.split("Python/", 1)[-1]
    return path_str
