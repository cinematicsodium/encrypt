from __future__ import annotations

import base64
import zlib

from ..core.constants import COMPRESSION_LEVEL, NORMALIZE_LINE_WIDTH
from ..core.exceptions import EncodingError


def normalize(input_str: str) -> str:
    lines: list[str] = []
    current_idx = 0

    if not input_str:
        return ""

    str_len = len(input_str)
    while current_idx < str_len:
        next_idx = min(current_idx + NORMALIZE_LINE_WIDTH, str_len)
        lines.append(input_str[current_idx:next_idx])
        current_idx = next_idx

    return "\n".join(lines)


def flatten(formatted: str) -> str:
    return "".join(formatted.splitlines())


def compress(input_string: str) -> str:
    try:
        data = input_string.encode("utf-8")
        compressed_data = zlib.compress(data, level=COMPRESSION_LEVEL)
        return base64.b64encode(compressed_data).decode("utf-8")
    except (zlib.error, UnicodeEncodeError) as exc:
        raise EncodingError("Compression failed") from exc


def decompress(compressed_string: str) -> str:
    try:
        compressed_data = base64.b64decode(compressed_string)
        decompressed_data = zlib.decompress(compressed_data)
        return decompressed_data.decode("utf-8")
    except (zlib.error, ValueError, UnicodeDecodeError) as exc:
        raise EncodingError("Decompression failed") from exc
