from .cli import prompt_password
from .crypto import decrypt_message, encrypt_message
from .string import compress, decompress

PASSWORD: str | None = None


def normalize(input_str: str) -> str:
    lines: list[str] = []
    current_idx = 0

    if not input_str:
        return ""

    while current_idx < len(input_str):
        next_idx = min(current_idx + 100, len(input_str))
        line = input_str[current_idx:next_idx]
        lines.append(line)
        current_idx = next_idx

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
