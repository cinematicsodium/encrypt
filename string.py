import base64
import zlib


def compress(input_string: str) -> str:
    data = input_string.encode("utf-8")
    compressed_data = zlib.compress(data, level=9)
    return base64.b64encode(compressed_data).decode("utf-8")


def decompress(compressed_string: str) -> str:
    compressed_data = base64.b64decode(compressed_string)
    decompressed_data = zlib.decompress(compressed_data)
    return decompressed_data.decode("utf-8")
