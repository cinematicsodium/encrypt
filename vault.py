from .cli import prompt_password
from .crypto import encrypt_message, decrypt_message
from .string import compress, decompress

password: str | None = None

def _ensure_password():
    global password
    if password is None:
        password = prompt_password()

def lock(input_str: str):
    _ensure_password()
    encrypted = encrypt_message(input_str, password)
    return compress(encrypted)

def unlock(input_str: str):
    _ensure_password()
    decompressed = decompress(input_str)
    return decrypt_message(decompressed, password)


if __name__ == "__main__":
    original = "Lorem ipsum dolor sit amet, consectetur adipiscing elit."
    secured = lock(original)
    restored = unlock(secured)
    print(f"{original[:80]=}")
    print(f"{secured[:80]=}")
    print(f"{restored[:80]=}")
    print(f"{(original==restored)=}")
