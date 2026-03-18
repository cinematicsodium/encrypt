from __future__ import annotations

import logging
from pathlib import Path

SOURCE_FILE = Path("file.txt")
DEST_FOLDER = Path("output")
PROJECT_ROOT = Path(__file__).resolve().parents[1]

LOG_FILE = "app.log"
LOG_RETENTION_LINES = 10_000
LEVEL = logging.INFO
FORMATTER = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")

SALT_SIZE_BYTES = 16
KDF_ITERATIONS = 480_000
KDF_KEY_LENGTH = 32
MAX_FILE_SIZE_BYTES = 1_000_000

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
