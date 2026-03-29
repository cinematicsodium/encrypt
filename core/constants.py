from __future__ import annotations

import logging
from pathlib import Path

PROJECT_ROOT = Path().resolve()
SOURCE_FILE = PROJECT_ROOT / "files/file.txt"
if not SOURCE_FILE.exists():
    SOURCE_FILE = PROJECT_ROOT / "files/zfile.txt"
DEST_FOLDER = PROJECT_ROOT / "output"
STORAGE_FOLDER = Path("encrypt") / "storage"
VAULT_FILE = STORAGE_FOLDER / "_vault.txt"
DATA_FILE = STORAGE_FOLDER / "data.json"
LOG_FILE = "app.log"
LOG_RETENTION_LINES = 10_000
LEVEL = logging.INFO
FORMATTER = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")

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

__all__ = [
    "CLI_APP_HELP",
    "COMPRESSION_LEVEL",
    "DEFAULT_IGNORED_DIR_NAMES",
    "DECRYPTED_FILE_SUFFIX",
    "DEST_FOLDER",
    "ENCRYPTED_FILE_SUFFIX",
    "FORMATTER",
    "KDF_ITERATIONS",
    "KDF_KEY_LENGTH",
    "LEVEL",
    "LOG_FILE",
    "LOG_RETENTION_LINES",
    "MAX_FILE_SIZE_BYTES",
    "NORMALIZE_LINE_WIDTH",
    "PASSWORD_MAX_ATTEMPTS",
    "PROJECT_ROOT",
    "SALT_SIZE_BYTES",
    "SOURCE_FILE",
]
