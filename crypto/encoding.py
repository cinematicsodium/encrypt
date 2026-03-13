from __future__ import annotations

import base64
import zlib


def normalize(input_str: str) -> str:
    lines: list[str] = []
    current_idx = 0

    if not input_str:
        return ""

    while current_idx < len(input_str):
        next_idx = min(current_idx + 100, len(input_str))
        lines.append(input_str[current_idx:next_idx])
        current_idx = next_idx

    return "\n".join(lines)


def flatten(formatted: str) -> str:
    return "".join(formatted.splitlines())


def compress(input_string: str) -> str:
    data = input_string.encode("utf-8")
    compressed_data = zlib.compress(data, level=9)
    return base64.b64encode(compressed_data).decode("utf-8")


def decompress(compressed_string: str) -> str:
    compressed_data = base64.b64decode(compressed_string)
    decompressed_data = zlib.decompress(compressed_data)
    return decompressed_data.decode("utf-8")
