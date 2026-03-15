from __future__ import annotations

from pathlib import Path
from typing import Optional, TypeAlias, TypedDict

PathStr: TypeAlias = str
FilePath: TypeAlias = Path
DirPath: TypeAlias = Path
AnyPath: TypeAlias = Optional[PathStr | FilePath | DirPath]


class FileData(TypedDict):
    file_path: str
    file_content: str
