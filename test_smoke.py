import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
os.chdir(ROOT.parent)
sys.path.insert(0, str(ROOT.parent))

from encrypt import decrypt_message, encrypt_message  # noqa: E402


def test_message_round_trip() -> None:
    encrypted = encrypt_message("hello", "test-password")
    assert decrypt_message(encrypted, "test-password") == "hello"


if __name__ == "__main__":
    test_message_round_trip()
