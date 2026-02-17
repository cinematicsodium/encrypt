from .cli import prompt_password
from .crypto import encrypt_message, decrypt_message
from .string import compress, decompress

PASSWORD: str | None = None

def normalize(input_str: str):
    lines: list[str] = []
    current_idx = 0
    while current_idx < len(input_str):
        lines.append(input_str[current_idx : current_idx + 100])
        current_idx += 100
    return "\n".join(lines)


def flatten(formatted: str):
    return "".join(formatted.splitlines())


def _ensure_password(confirm: bool):
    global PASSWORD
    if PASSWORD is None:
        PASSWORD = prompt_password(confirm=confirm)


def lock(input_str: str):
    _ensure_password(confirm=True)
    encrypted = encrypt_message(input_str, PASSWORD)
    return normalize(compress(encrypted))


def unlock(input_str: str):
    _ensure_password(confirm=False)
    decompressed = decompress(input_str)
    return flatten(decrypt_message(decompressed, PASSWORD))


if __name__ == "__main__":
    original = "Lorem ipsum dolor sit amet, consectetur adipiscing elit."
    secured = lock(original)
    restored = unlock(secured)
    print(f"{original[:80]=}")
    print(f"{secured[:80]=}")
    print(f"{restored[:80]=}")
    print(f"{(original==restored)=}")
