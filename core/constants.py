from __future__ import annotations

from pathlib import Path

PROJECT_ROOT = Path().resolve()
SOURCE_FILE = PROJECT_ROOT / "files/file.txt"
if not SOURCE_FILE.exists():
    SOURCE_FILE = PROJECT_ROOT / "files/zfile.txt"
DEST_FOLDER = PROJECT_ROOT / "output"
STORAGE_FOLDER = Path("encrypt") / "storage"
DATA_FILE = STORAGE_FOLDER / "data.json"

SALT_SIZE_BYTES = 16
KDF_ITERATIONS = 480_000
KDF_KEY_LENGTH = 32
MAX_FILE_SIZE_BYTES = 1_000_000  # 1 MB

ENCRYPTED_FILE_SUFFIX = ".enc"
DECRYPTED_FILE_SUFFIX = ".decrypted"
DEFAULT_IGNORED_DIR_NAMES = ("__pycache__", ".git")
NORMALIZE_LINE_WIDTH = 100
COMPRESSION_LEVEL = 9
PASSWORD_MAX_ATTEMPTS = 3
CLI_APP_HELP = "Encrypt and decrypt messages/files using Fernet + PBKDF2."
