"""Tests for the public encryption interface."""

from pathlib import Path
from unittest.mock import patch

import pytest
from pytest import CaptureFixture

from encrypt import (
    DecryptError,
    decrypt_file,
    decrypt_text,
    encrypt_file,
    encrypt_text,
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
    with patch("encrypt.__main__.getpass", side_effect=["hello", PASSWORD, PASSWORD]):
        assert main(["encrypt-text"]) == 0
    token = capsys.readouterr().out.strip()

    with patch("encrypt.__main__.getpass", return_value=PASSWORD):
        assert main(["decrypt-text", token]) == 0
    assert capsys.readouterr().out.strip() == "hello"
