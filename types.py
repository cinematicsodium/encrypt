from __future__ import annotations

from pathlib import Path
from typing import Optional, TypeAlias, TypedDict

FilePath: TypeAlias = Path
FolderPath: TypeAlias = Path
PathStr: TypeAlias = Path | str
AnyPath: TypeAlias = Optional[PathStr | FilePath | FolderPath]


class FileData(TypedDict):
    file_path: str
    file_content: str
