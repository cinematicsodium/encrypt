"""Authenticated encryption implementation."""

from __future__ import annotations

import base64
import binascii
import os
import secrets
import tempfile
from pathlib import Path

from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.primitives.kdf.argon2 import Argon2id
from rich.prompt import Prompt

_MAGIC = b"ENC\x01"
_SALT_SIZE = 16
_KEY_SIZE = 32
_KDF_ITERATIONS = 3
_KDF_LANES = 4
_KDF_MEMORY_KIB = 64 * 1024


class DecryptError(ValueError):
    """Encrypted data could not be authenticated or decoded."""


def get_password() -> str:
    """Prompt for a non-empty password.

    Returns
    -------
    str
        Non-empty password.

    Raises
    ------
    ValueError
        If the password is empty.
    """
    password = Prompt.ask("Enter password", password=True)
    if not password:
        raise ValueError("password cannot be empty")
    return password


def confirm_password() -> str:
    """Prompt for a non-empty password and confirmation.

    Returns
    -------
    str
        Non-empty password.

    Raises
    ------
    ValueError
        If the password is empty or does not match the confirmation.
    """
    password = Prompt.ask("Enter password", password=True)
    if not password:
        raise ValueError("password cannot be empty")
    confirm = Prompt.ask("Confirm password", password=True)
    if password != confirm:
        raise ValueError("passwords do not match")
    return password


def _key(password: str, salt: bytes) -> bytes:
    """Derive a URL-safe Fernet key with Argon2id.

    Parameters
    ----------
    password : str
        Non-empty password, encoded as UTF-8 for derivation.
    salt : bytes
        Salt used when deriving the key.

    Returns
    -------
    bytes
        Base64-encoded 32-byte key.

    Raises
    ------
    TypeError
        If the password is not a string.
    ValueError
        If the password is empty.
    """
    if not isinstance(password, str):
        raise TypeError("password must be a string")
    if not password:
        raise ValueError("password cannot be empty")

    raw = Argon2id(
        salt=salt,
        length=_KEY_SIZE,
        iterations=_KDF_ITERATIONS,
        lanes=_KDF_LANES,
        memory_cost=_KDF_MEMORY_KIB,
    ).derive(password.encode())
    return base64.urlsafe_b64encode(raw)


def _encrypt(data: bytes, password: str) -> bytes:
    """Encrypt bytes in a versioned envelope with a fresh random salt.

    Parameters
    ----------
    data : bytes
        Plaintext bytes to encrypt.
    password : str
        Non-empty encryption password.

    Returns
    -------
    bytes
        Format marker, salt, and authenticated Fernet token.
    """
    salt = secrets.token_bytes(_SALT_SIZE)
    return _MAGIC + salt + Fernet(_key(password, salt)).encrypt(data)


def _decrypt(payload: bytes, password: str) -> bytes:
    """Validate and decrypt a versioned encryption envelope.

    Parameters
    ----------
    payload : bytes
        Format marker, salt, and canonical URL-safe Fernet token.
    password : str
        Non-empty decryption password.

    Returns
    -------
    bytes
        Authenticated plaintext.

    Raises
    ------
    DecryptError
        If the envelope is invalid or authentication fails.
    """
    if len(payload) <= len(_MAGIC) + _SALT_SIZE or not payload.startswith(_MAGIC):
        raise DecryptError("wrong password or invalid encrypted data")

    start = len(_MAGIC)
    salt = payload[start : start + _SALT_SIZE]
    token = payload[start + _SALT_SIZE :]
    try:
        decoded = base64.b64decode(token, altchars=b"-_", validate=True)
        if base64.urlsafe_b64encode(decoded) != token:
            raise binascii.Error
        return Fernet(_key(password, salt)).decrypt(token)
    except (binascii.Error, InvalidToken) as exc:
        raise DecryptError("wrong password or invalid encrypted data") from exc


def encrypt_text(text: str, password: str | None = None) -> str:
    """Encrypt UTF-8 text with a password.

    Parameters
    ----------
    text : str
        Text to encrypt.
    password : str | None
        Non-empty encryption password.

    Returns
    -------
    str
        URL-safe encrypted token.

    Raises
    ------
    TypeError
        If ``text`` or ``password`` is not a string.
    ValueError
        If ``password`` is empty.
    """
    password = password if password is not None else confirm_password()
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    payload = _encrypt(text.encode(), password)
    return base64.urlsafe_b64encode(payload).decode("ascii")


def decrypt_text(token: str, password: str | None = None) -> str:
    """Decrypt a URL-safe text token with a password.

    Parameters
    ----------
    token : str
        Token returned by :func:`encrypt_text`.
    password : str | None
        Non-empty decryption password.

    Returns
    -------
    str
        Decrypted UTF-8 text.

    Raises
    ------
    TypeError
        If ``token`` or ``password`` is not a string.
    ValueError
        If ``password`` is empty.
    DecryptError
        If the token is malformed, corrupted, or uses another password.
    """
    if not isinstance(token, str):
        raise TypeError("token must be a string")
    password = password if password is not None else get_password()
    try:
        payload = base64.b64decode(token.encode("ascii"), altchars=b"-_", validate=True)
        if base64.urlsafe_b64encode(payload).decode("ascii") != token:
            raise binascii.Error
        return _decrypt(payload, password).decode()
    except (binascii.Error, UnicodeEncodeError, UnicodeDecodeError) as exc:
        raise DecryptError("wrong password or invalid encrypted data") from exc


def _paths(
    source: Path | str, destination: Path | str | None, *, decrypting: bool
) -> tuple[Path, Path]:
    """Choose and validate distinct source and destination file paths.

    Parameters
    ----------
    source : pathlib.Path or str
        Existing input file; a leading tilde is expanded.
    destination : pathlib.Path or str or None
        Output path, or None to derive one from the source filename.
    decrypting : bool
        Remove a final ``.enc`` or append ``.decrypted`` for decryption;
        otherwise append ``.enc`` when no destination is supplied.

    Returns
    -------
    tuple of pathlib.Path
        Expanded source and destination paths.

    Raises
    ------
    FileNotFoundError
        If the source is not a file or the output directory is missing.
    FileExistsError
        If the destination exists.
    ValueError
        If both paths resolve to the same location.
    """
    source_path = Path(source).expanduser()
    if not source_path.is_file():
        raise FileNotFoundError(source_path)

    if destination is None:
        if decrypting and source_path.suffix == ".enc":
            destination_path = source_path.with_suffix("")
        else:
            suffix = ".decrypted" if decrypting else ".enc"
            destination_path = source_path.with_name(source_path.name + suffix)
    else:
        destination_path = Path(destination).expanduser()

    if source_path.resolve() == destination_path.resolve():
        raise ValueError("source and destination must differ")
    if destination_path.exists():
        raise FileExistsError(destination_path)
    if not destination_path.parent.is_dir():
        raise FileNotFoundError(destination_path.parent)
    return source_path, destination_path


def _write(destination: Path, data: bytes) -> None:
    """Publish flushed bytes through a hard link without overwriting a path.

    Parameters
    ----------
    destination : pathlib.Path
        New file path in an existing directory.
    data : bytes
        Bytes to write through a temporary file in the same directory.

    Returns
    -------
    None
        The destination is created and the temporary file is removed.

    Raises
    ------
    FileExistsError
        If the destination already exists when the hard link is created.
    OSError
        If writing, flushing, linking, or cleanup fails.
    """
    descriptor, name = tempfile.mkstemp(
        dir=destination.parent, prefix=f".{destination.name}.", suffix=".tmp"
    )
    temporary = Path(name)
    try:
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.link(temporary, destination)
    finally:
        temporary.unlink(missing_ok=True)


def encrypt_file(
    source: Path | str,
    destination: Path | str | None = None,
    *,
    password: str | None = None,
) -> Path:
    """Encrypt a file without replacing an existing path.

    Parameters
    ----------
    source : pathlib.Path or str
        File to encrypt.
    destination : pathlib.Path or str or None, default=None
        Output path. The default appends ``.enc`` to ``source``.
    password : str
        Non-empty encryption password.

    Returns
    -------
    pathlib.Path
        Path of the encrypted file.

    Raises
    ------
    FileNotFoundError
        If the source file or destination directory does not exist.
    FileExistsError
        If the destination already exists.
    ValueError
        If the password is empty or both paths identify the same file.
    """
    password = password if password is not None else confirm_password()
    source_path, destination_path = _paths(source, destination, decrypting=False)
    _write(destination_path, _encrypt(source_path.read_bytes(), password))
    return destination_path


def decrypt_file(
    source: Path | str,
    destination: Path | str | None = None,
    *,
    password: str,
) -> Path:
    """Decrypt a file without replacing an existing path.

    Parameters
    ----------
    source : pathlib.Path or str
        File created by :func:`encrypt_file`.
    destination : pathlib.Path or str or None, default=None
        Output path. The default removes ``.enc`` or appends ``.decrypted``.
    password : str
        Non-empty decryption password.

    Returns
    -------
    pathlib.Path
        Path of the decrypted file.

    Raises
    ------
    FileNotFoundError
        If the source file or destination directory does not exist.
    FileExistsError
        If the destination already exists.
    ValueError
        If the password is empty or both paths identify the same file.
    DecryptError
        If the file is malformed, corrupted, or uses another password.
    """
    password = password if password is not None else get_password()
    source_path, destination_path = _paths(source, destination, decrypting=True)
    _write(destination_path, _decrypt(source_path.read_bytes(), password))
    return destination_path
