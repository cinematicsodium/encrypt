# encrypt

Small password-based authenticated encryption for UTF-8 text and local files.

## Requirements

- Python 3.10+
- [`cryptography`](https://cryptography.io/) 47 or newer
- `pyperclip`

Install the runtime dependencies:

```bash
python3 -m pip install "cryptography>=47" pyperclip
```

## Python interface

```python
from encrypt import decrypt_text, encrypt_text

password = "correct horse battery staple"
token = encrypt_text("hello", password)
assert decrypt_text(token, password) == "hello"
```

Omit `password` or pass `None` to enter it interactively. Encryption asks for a
matching confirmation; decryption asks once. Terminal input is hidden using
Python's standard-library `getpass`:

```python
token = encrypt_text("hello")  # Enter and confirm a password.
plaintext = decrypt_text(token)  # Enter the same password once.
```

Empty passwords and mismatched confirmations raise `ValueError`. Whitespace is
preserved. Supplying a non-empty password explicitly avoids all prompts, which
is useful for scripts and other noninteractive callers.

Pass `to_clipboard=True` to copy decrypted text to the system clipboard:

```python
plaintext = decrypt_text(token, password, to_clipboard=True)
```

The function still returns the plaintext and prints
`Decrypted text copied to clipboard.` after copying succeeds. Clipboard copying
is disabled by default and requires a clipboard backend supported by `pyperclip`.
If no backend is available, `pyperclip.PyperclipException` propagates to the caller.
The command-line interface does not expose this option.

Files use the same encrypted envelope and never replace an existing output:

```python
from encrypt import decrypt_file, encrypt_file

encrypted = encrypt_file("notes.txt", password=password)  # notes.txt.enc
restored = decrypt_file(encrypted, "restored.txt", password=password)
```

File functions also prompt when `password` is omitted or `None`. Source and
destination paths are checked before prompting. Decryption removes a final
`.enc` by default, or appends `.decrypted` when the source has another suffix.
If the original plaintext file still exists, choose a different destination.

The public interface is:

- `DecryptError`
- `get_password() -> str`: read a non-empty password once.
- `confirm_password() -> str`: read and confirm a non-empty password.
- `encrypt_text(text, password=None) -> str`
- `decrypt_text(token, password=None, to_clipboard=False) -> str`
- `encrypt_file(source, destination=None, *, password=None) -> Path`
- `decrypt_file(source, destination=None, *, password=None) -> Path`

## Command line

Run commands from the directory containing the `encrypt` package. Passwords are
prompted securely instead of accepted as command-line arguments.

```bash
python3 -m encrypt encrypt-text
python3 -m encrypt decrypt-text TOKEN
python3 -m encrypt encrypt-file notes.txt
python3 -m encrypt decrypt-file notes.txt.enc -o restored.txt
```

`encrypt-text` prompts for plaintext without echoing it or placing it in shell
history. The other commands accept only ciphertext or file paths as arguments.

## Security and format

Each encryption uses a fresh 16-byte salt. The password is derived with Argon2id
using the RFC 9106 memory-constrained parameters: three iterations, four lanes,
and 64 MiB of memory. Fernet provides authenticated encryption. A version marker
is included so unsupported formats fail clearly.

Wrong passwords, damaged ciphertext, and malformed input intentionally return the
same `DecryptError`. File outputs are created with restrictive permissions and
are linked into place only if the destination does not already exist.

Fernet processes a complete value in memory. Use this package for ordinary local
files, not very large files or streaming encryption.

This overhaul intentionally does not read ciphertext produced by earlier versions.

## Tests

From the directory containing the package:

```bash
python3 -m pytest encrypt -q
ruff check encrypt
```
