from __future__ import annotations

import base64
import zlib

from ..core.constants import COMPRESSION_LEVEL, NORMALIZE_LINE_WIDTH
from ..core.exceptions import EncodingError


def normalize(input_str: str) -> str:
    return "\n".join(input_str[i : i + NORMALIZE_LINE_WIDTH] for i in range(0, len(input_str), NORMALIZE_LINE_WIDTH))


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
