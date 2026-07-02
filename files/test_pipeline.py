from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from encrypt.files.pipeline import decrypt_files_and_save


def test_decrypt_files_and_save() -> None:
    data = [{"file_path": "/vault/_INSTALLED/app/empty.txt", "file_content": ""}]
    with (
        TemporaryDirectory() as tmp,
        patch("encrypt.files.pipeline.decrypt_file_data", return_value=data),
    ):
        paths = decrypt_files_and_save(
            encrypted_str="encrypted", output_dir=tmp, base_dir_name="_INSTALLED"
        )
        expected = Path(tmp, "app/empty.txt").resolve()
        assert paths == [expected]
        assert expected.read_text(encoding="utf-8") == ""
