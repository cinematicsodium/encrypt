"""Command-line interface for :mod:`encrypt`."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from getpass import getpass
from pathlib import Path

from . import DecryptError, decrypt_file, decrypt_text, encrypt_file, encrypt_text


def _parser() -> argparse.ArgumentParser:
    """Build the parser for text and file encryption commands.

    Parameters
    ----------
    None

    Returns
    -------
    argparse.ArgumentParser
        Parser with a required subcommand and its arguments.
    """
    parser = argparse.ArgumentParser(
        prog="python -m encrypt",
        description="Encrypt and decrypt text or files with a password.",
    )
    commands = parser.add_subparsers(dest="command", required=True)

    commands.add_parser("encrypt-text", help="encrypt prompted text")

    decrypt_text_parser = commands.add_parser("decrypt-text", help="decrypt text")
    decrypt_text_parser.add_argument("token")

    for name, help_text in (
        ("encrypt-file", "encrypt a file"),
        ("decrypt-file", "decrypt a file"),
    ):
        file_parser = commands.add_parser(name, help=help_text)
        file_parser.add_argument("source", type=Path)
        file_parser.add_argument("-o", "--output", type=Path)

    return parser


def _password(*, confirm: bool) -> str:
    """Prompt for a non-empty password without echoing input.

    Parameters
    ----------
    confirm : bool
        Prompt a second time and require matching passwords.

    Returns
    -------
    str
        Entered password.

    Raises
    ------
    ValueError
        If the password is empty or confirmation does not match.
    """
    password = getpass("Password: ")
    if not password:
        raise ValueError("password cannot be empty")
    if confirm and getpass("Confirm password: ") != password:
        raise ValueError("passwords do not match")
    return password


def main(argv: Sequence[str] | None = None) -> int:
    """Run the command-line interface.

    Parameters
    ----------
    argv : collections.abc.Sequence of str or None, default=None
        Arguments to parse. ``None`` uses the process arguments.

    Returns
    -------
    int
        Process exit status.
    """
    args = _parser().parse_args(argv)
    try:
        text = getpass("Text: ") if args.command == "encrypt-text" else ""
        password = _password(confirm=args.command.startswith("encrypt"))
        if args.command == "encrypt-text":
            print(encrypt_text(text, password))
        elif args.command == "decrypt-text":
            print(decrypt_text(args.token, password))
        elif args.command == "encrypt-file":
            print(encrypt_file(args.source, args.output, password=password))
        else:
            print(decrypt_file(args.source, args.output, password=password))
    except (DecryptError, OSError, TypeError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
