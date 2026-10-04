"""Tests for the public encryption interface."""

from pathlib import Path
from unittest.mock import patch

import pytest
from pytest import CaptureFixture

from encrypt import (
    DecryptError,
    confirm_password,
    decrypt_file,
    decrypt_text,
    encrypt_file,
    encrypt_text,
    get_password,
)
from encrypt.__main__ import main

PASSWORD = "correct horse battery staple"


def test_text_round_trip() -> None:
    """Round-trip Unicode and reject invalid text tokens."""
    first = encrypt_text("Hello, \N{EARTH GLOBE EUROPE-AFRICA}", PASSWORD)
    second = encrypt_text("Hello, \N{EARTH GLOBE EUROPE-AFRICA}", PASSWORD)

    assert first != second
    assert decrypt_text(first, PASSWORD) == "Hello, \N{EARTH GLOBE EUROPE-AFRICA}"
    assert decrypt_text(encrypt_text("", PASSWORD), PASSWORD) == ""

    with pytest.raises(DecryptError, match="wrong password or invalid"):
        decrypt_text(first, "wrong password")

    with pytest.raises(DecryptError, match="wrong password or invalid"):
        decrypt_text("not base64", PASSWORD)


def test_file_round_trip(tmp_path: Path) -> None:
    """Round-trip arbitrary bytes without overwriting files."""
    source = tmp_path / "input.bin"
    source.write_bytes(b"\x00secret\xff")

    encrypted = encrypt_file(source, password=PASSWORD)
    restored = decrypt_file(encrypted, tmp_path / "restored.bin", password=PASSWORD)

    assert encrypted == tmp_path / "input.bin.enc"
    assert restored.read_bytes() == source.read_bytes()

    encrypted.write_bytes(encrypted.read_bytes() + b"garbage")
    with pytest.raises(DecryptError, match="wrong password or invalid"):
        decrypt_file(encrypted, tmp_path / "invalid.bin", password=PASSWORD)
    assert not (tmp_path / "invalid.bin").exists()

    with pytest.raises(FileExistsError):
        encrypt_file(source, password=PASSWORD)

    with pytest.raises(ValueError, match="must differ"):
        encrypt_file(source, source, password=PASSWORD)


def test_cli_text_round_trip(capsys: CaptureFixture[str]) -> None:
    """Encrypt and decrypt text through the command-line adapter."""
    with (
        patch("encrypt.__main__.getpass", return_value="hello"),
        patch("encrypt.cipher.getpass", side_effect=[PASSWORD, PASSWORD]),
    ):
        assert main(["encrypt-text"]) == 0
    token = capsys.readouterr().out.strip()

    with patch("encrypt.cipher.getpass", return_value=PASSWORD):
        assert main(["decrypt-text", token]) == 0
    assert capsys.readouterr().out.strip() == "hello"


def test_prompted_round_trips(tmp_path: Path) -> None:
    """Prompt for omitted or None passwords across text and file operations."""
    with patch(
        "encrypt.cipher.getpass", side_effect=[PASSWORD, PASSWORD, PASSWORD]
    ) as ask:
        token = encrypt_text("hello")
        assert decrypt_text(token) == "hello"
    assert ask.call_count == 3

    source = tmp_path / "secret.bin"
    source.write_bytes(b"\x00secret\xff")
    with patch(
        "encrypt.cipher.getpass", side_effect=[PASSWORD, PASSWORD, PASSWORD]
    ) as ask:
        encrypted = encrypt_file(source)
        restored = decrypt_file(encrypted, tmp_path / "restored.bin")
    assert restored.read_bytes() == source.read_bytes()
    assert ask.call_count == 3

    with patch("encrypt.cipher.getpass", return_value=PASSWORD) as ask:
        token = encrypt_text("hello", None)
        assert decrypt_text(token, None) == "hello"
        encrypted = encrypt_file(source, tmp_path / "explicit.enc", password=None)
        restored = decrypt_file(encrypted, tmp_path / "explicit.bin", password=None)
    assert restored.read_bytes() == source.read_bytes()
    assert ask.call_count == 6


def test_password_prompt_validation() -> None:
    """Reject empty or mismatched passwords and preserve their whitespace."""
    with patch("encrypt.cipher.getpass", return_value="") as ask:
        for prompt in (get_password, confirm_password):
            with pytest.raises(ValueError, match="cannot be empty"):
                prompt()
        assert ask.call_count == 2

    with (
        patch("encrypt.cipher.getpass", side_effect=[PASSWORD, "different"]),
        pytest.raises(ValueError, match="do not match"),
    ):
        confirm_password()

    with patch("encrypt.cipher.getpass", side_effect=[" password ", " password "]):
        assert confirm_password() == " password "


def test_invalid_input_does_not_prompt(tmp_path: Path) -> None:
    """Validate text types, token encoding, and paths before asking for secrets."""
    source = tmp_path / "input.bin"
    source.write_bytes(b"secret")
    with patch("encrypt.cipher.getpass") as ask:
        with pytest.raises(TypeError, match="text must be a string"):
            encrypt_text(None)  # type: ignore[arg-type]
        with pytest.raises(DecryptError):
            decrypt_text("not base64")
        for operation in (encrypt_file, decrypt_file):
            with pytest.raises(FileNotFoundError):
                operation(tmp_path / "missing")
            with pytest.raises(ValueError, match="must differ"):
                operation(source, source)
        ask.assert_not_called()


def test_explicit_password_does_not_prompt(tmp_path: Path) -> None:
    """Keep explicit-password calls noninteractive and reject empty passwords."""
    source = tmp_path / "input.bin"
    source.write_bytes(b"secret")
    with patch("encrypt.cipher.getpass") as ask:
        token = encrypt_text("hello", PASSWORD)
        assert decrypt_text(token, PASSWORD) == "hello"
        encrypted = encrypt_file(source, password=PASSWORD)
        assert (
            decrypt_file(
                encrypted, tmp_path / "restored", password=PASSWORD
            ).read_bytes()
            == b"secret"
        )
        with pytest.raises(ValueError, match="cannot be empty"):
            encrypt_text("hello", "")
        with pytest.raises(ValueError, match="cannot be empty"):
            decrypt_text(token, "")
        with pytest.raises(ValueError, match="cannot be empty"):
            encrypt_file(source, tmp_path / "empty.enc", password="")
        with pytest.raises(ValueError, match="cannot be empty"):
            decrypt_file(encrypted, tmp_path / "empty.bin", password="")
        ask.assert_not_called()
