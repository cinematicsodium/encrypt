from __future__ import annotations

from pathlib import Path

import typer

from .core.constants import CLI_APP_HELP, DECRYPTED_FILE_SUFFIX, ENCRYPTED_FILE_SUFFIX
from .crypto import (
    decrypt_file,
    decrypt_message,
    encrypt_file,
    encrypt_message,
    generate_random_key,
)
from .core.exceptions import EncryptError
from .core.logging import log
from .core.prompts import prompt_password

app = typer.Typer(
    add_completion=False,
    no_args_is_help=True,
    help=CLI_APP_HELP,
)


def _default_decrypted_path(encrypted_path: str) -> str:
    """Derive a sensible output name by stripping the ``.enc`` suffix."""
    return (
        encrypted_path[: -len(ENCRYPTED_FILE_SUFFIX)]
        if encrypted_path.endswith(ENCRYPTED_FILE_SUFFIX)
        else encrypted_path + DECRYPTED_FILE_SUFFIX
    )


def _handle_error(exc: Exception, *, context: str) -> None:
    log.error(f"{context} failed: {exc}")
    typer.echo(f"Error: {exc}", err=True)
    raise typer.Exit(code=1)


@app.command("encrypt-message")
def encrypt_message_command(
    message: str = typer.Argument(..., help="Plaintext message to encrypt."),
    password: str | None = typer.Option(
        None,
        "--password",
        "-p",
        help="Encryption password (omit to be prompted securely).",
    ),
) -> None:
    """Encrypt a plaintext message."""
    try:
        resolved_password = password or prompt_password(confirm=True)
        encrypted = encrypt_message(message, resolved_password)
        typer.echo(encrypted)
    except EncryptError as exc:
        _handle_error(exc, context="encrypt-message")


@app.command("decrypt-message")
def decrypt_message_command(
    encrypted_data: str = typer.Argument(..., help="Encrypted message blob."),
    password: str | None = typer.Option(
        None,
        "--password",
        "-p",
        help="Decryption password (omit to be prompted securely).",
    ),
) -> None:
    """Decrypt an encrypted message blob."""
    try:
        resolved_password = password or prompt_password(confirm=False)
        decrypted = decrypt_message(encrypted_data, resolved_password)
        typer.echo(decrypted)
    except EncryptError as exc:
        _handle_error(exc, context="decrypt-message")


@app.command("encrypt-file")
def encrypt_file_command(
    input_path: Path = typer.Argument(..., exists=True, dir_okay=False, readable=True),
    output_path: Path | None = typer.Option(
        None,
        "--output",
        "-o",
        help="Output path for encrypted file (defaults to <input>.enc).",
    ),
    password: str | None = typer.Option(
        None,
        "--password",
        "-p",
        help="Encryption password (omit to be prompted securely).",
    ),
) -> None:
    """Encrypt a file to disk."""
    try:
        destination = output_path or Path(f"{input_path}{ENCRYPTED_FILE_SUFFIX}")
        resolved_password = password or prompt_password(confirm=True)
        encrypt_file(str(input_path), str(destination), resolved_password)
        typer.echo(str(destination))
    except (EncryptError, OSError) as exc:
        _handle_error(exc, context=f"encrypt-file '{input_path}'")


@app.command("decrypt-file")
def decrypt_file_command(
    input_path: Path = typer.Argument(..., exists=True, dir_okay=False, readable=True),
    output_path: Path | None = typer.Option(
        None,
        "--output",
        "-o",
        help="Output path for decrypted file (defaults to input without .enc).",
    ),
    password: str | None = typer.Option(
        None,
        "--password",
        "-p",
        help="Decryption password (omit to be prompted securely).",
    ),
) -> None:
    """Decrypt an encrypted file to disk."""
    try:
        destination = output_path or Path(_default_decrypted_path(str(input_path)))
        resolved_password = password or prompt_password(confirm=False)
        decrypt_file(str(input_path), str(destination), resolved_password)
        typer.echo(str(destination))
    except (EncryptError, OSError) as exc:
        _handle_error(exc, context=f"decrypt-file '{input_path}'")


@app.command("generate-key")
def generate_key_command() -> None:
    """Generate a standalone random Fernet key."""
    key = generate_random_key()
    typer.echo(key)


def main() -> None:
    """Run the Typer CLI app."""
    app()


if __name__ == "__main__":
    main()
