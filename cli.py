from __future__ import annotations

from pathlib import Path
import logging
import typer

from .core.exceptions import EncryptError
from .core.prompts import prompt_password
from .crypto import (
    decrypt_file,
    decrypt_message,
    encrypt_file,
    encrypt_message,
    generate_random_key,
    passwords,
)

CLI_APP_HELP = "Encrypt and decrypt messages/files using Fernet + PBKDF2."
ENCRYPTED_FILE_SUFFIX = ".enc"
DECRYPTED_FILE_SUFFIX = ".decrypted"

log = logging.getLogger(__name__)
app = typer.Typer(
    add_completion=False,
    no_args_is_help=True,
    help=CLI_APP_HELP,
)

passwords_app = typer.Typer(
    no_args_is_help=True,
    help="Manage stored passwords (add, retrieve, update).",
)
app.add_typer(passwords_app, name="passwords")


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


# ── message commands ─────────────────────────────────────────────────────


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


# ── file commands ────────────────────────────────────────────────────────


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


# ── key generation ───────────────────────────────────────────────────────


@app.command("generate-key")
def generate_key_command() -> None:
    """Generate a standalone random Fernet key."""
    key = generate_random_key()
    typer.echo(key)


# ── password registry commands ───────────────────────────────────────────


@passwords_app.command("get")
def passwords_get_command(
    key: str = typer.Argument(..., help="Lookup key for the stored password."),
    raw: bool = typer.Option(
        False,
        "--raw",
        "-r",
        help="Return the raw encrypted blob instead of decrypting.",
    ),
    clipboard: bool = typer.Option(
        False,
        "--clipboard",
        "-c",
        help="Adds the output value to the clipboard.",
    ),
) -> None:
    """Retrieve a stored password by key."""
    result = passwords.get(key, raw=raw, clipboard=clipboard)
    if result and not clipboard:
        typer.echo(result)

    if not result and not clipboard:
        typer.echo(f"Error: no password found for key {key!r}", err=True)
        raise typer.Exit(code=1)


@passwords_app.command("add")
def passwords_add_command(
    key: str = typer.Argument(..., help="Key under which to store the password."),
    value: str | None = typer.Option(
        None,
        "--value",
        "-v",
        help="Password value (omit to be prompted securely).",
    ),
) -> None:
    """Add a new password to the registry."""
    resolved_value = value or prompt_password(confirm=True)
    if key.lower() in passwords.data:
        typer.echo(
            f"Error: password already exists for key {key!r}. Use 'update' instead.",
            err=True,
        )
        raise typer.Exit(code=1)
    passwords.add(key, resolved_value)
    typer.echo(f"Password added for key {key!r}.")


@passwords_app.command("update")
def passwords_update_command(
    key: str = typer.Argument(..., help="Key of the password to update."),
    value: str | None = typer.Option(
        None,
        "--value",
        "-v",
        help="New password value (omit to be prompted securely).",
    ),
) -> None:
    """Update an existing password in the registry."""
    resolved_value = value or prompt_password(confirm=True)
    if key.lower() not in passwords.data:
        typer.echo(f"Error: no password found for key {key!r}.", err=True)
        raise typer.Exit(code=1)
    passwords.update(key, resolved_value)
    typer.echo(f"Password updated for key {key!r}.")


@passwords_app.command("list")
def passwords_list_command() -> None:
    """List all stored password keys."""
    keys = sorted(passwords.data.keys())
    if not keys:
        typer.echo("No passwords stored.")
        raise typer.Exit()
    for k in keys:
        typer.echo(k)


if __name__ == "__main__":
    """Run the Typer CLI app."""
    app()
