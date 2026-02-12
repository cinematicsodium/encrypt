from __future__ import annotations

from getpass import getpass
from typing import Callable

from .crypto import (
    CryptoError,
    decrypt_file,
    decrypt_message,
    encrypt_file,
    encrypt_message,
    generate_random_key,
)

SEPARATOR_WIDTH = 50


def display_menu() -> None:
    print(
        f"\n{'=' * SEPARATOR_WIDTH}"
        "\n       🔐 ENCRYPTION / DECRYPTION TOOL 🔐"
        f"\n{'=' * SEPARATOR_WIDTH}"
        "\n"
        "\n  1. Encrypt a message"
        "\n  2. Decrypt a message"
        "\n  3. Encrypt a file"
        "\n  4. Decrypt a file"
        "\n  5. Generate a random Fernet key"
        "\n  6. Exit"
        f"\n\n{'-' * SEPARATOR_WIDTH}"
    )




def prompt_password(*, confirm: bool = True, max_attempts: int = 3) -> str:
    for i in range(max_attempts):
        password = getpass("Enter encryption key/password: ")
        
        if not password:
            print(f"Attempt {i + 1}/{max_attempts}: Password cannot be empty.")
            continue
            
        if confirm:
            if getpass("Confirm password: ") != password:
                print(f"Attempt {i + 1}/{max_attempts}: Passwords do not match.")
                continue
        
        return password

    raise ValueError(f"Failed to provide a valid password after {max_attempts} attempts.")


def _default_decrypted_path(encrypted_path: str) -> str:
    """Derive a sensible output name by stripping the ``.enc`` suffix."""
    return (
        encrypted_path[: -len(".enc")]
        if encrypted_path.endswith(".enc")
        else encrypted_path + ".decrypted"
    )


def _handle_encrypt_message() -> None:
    print("\n--- ENCRYPT MESSAGE ---")
    message = input("Enter message to encrypt: ")
    if not message:
        print("❌ Message cannot be empty")
        return

    password = prompt_password(confirm=True)
    encrypted = encrypt_message(message, password)

    print(f"\n✓ Encrypted message:\n{'-' * 40}\n{encrypted}\n{'-' * 40}")
    print("(Save this entire string for decryption)")


def _handle_decrypt_message() -> None:
    print("\n--- DECRYPT MESSAGE ---")
    encrypted = input("Enter encrypted message: ").strip()
    if not encrypted:
        print("❌ Encrypted message cannot be empty")
        return

    password = prompt_password()
    decrypted = decrypt_message(encrypted, password)

    print(f"\n✓ Decrypted message:\n{'-' * 40}\n{decrypted}\n{'-' * 40}")


def _handle_encrypt_file() -> None:
    print("\n--- ENCRYPT FILE ---")
    input_path = input("Enter path to file to encrypt: ").strip()
    if not input_path:
        print("❌ File path cannot be empty")
        return

    output_path = input("Enter output path (or Enter for .enc): ").strip()
    if not output_path:
        output_path = input_path + ".enc"

    password = prompt_password(confirm=True)
    encrypt_file(input_path, output_path, password)
    print(f"✓ File encrypted successfully: {output_path}")


def _handle_decrypt_file() -> None:
    print("\n--- DECRYPT FILE ---")
    input_path = input("Enter path to encrypted file: ").strip()
    if not input_path:
        print("❌ File path cannot be empty")
        return

    output_path = input("Enter output path (or Enter for auto): ").strip()
    if not output_path:
        output_path = _default_decrypted_path(input_path)

    password = prompt_password()
    decrypt_file(input_path, output_path, password)
    print(f"✓ File decrypted successfully: {output_path}")


def _handle_generate_key() -> None:
    print("\n--- GENERATE RANDOM KEY ---")
    key = generate_random_key()
    print(
        f"\n✓ Random Fernet key:\n{'-' * SEPARATOR_WIDTH}\n{key}\n{'-' * SEPARATOR_WIDTH}"
    )
    print("⚠️  Save this key securely — it cannot be recovered.")
    print(
        "   (This is a standalone Fernet key, not for the password-based workflow above.)"
    )


_MENU_ACTIONS: dict[str, Callable[[], None]] = {
    "1": _handle_encrypt_message,
    "2": _handle_decrypt_message,
    "3": _handle_encrypt_file,
    "4": _handle_decrypt_file,
    "5": _handle_generate_key,
}


def main() -> None:
    """Run the interactive encryption/decryption CLI loop."""
    print("\n🔒 Secure Encryption Tool")
    print("   Fernet (AES-128-CBC + HMAC-SHA256) with PBKDF2 key derivation\n")

    while True:
        display_menu()
        try:
            choice = input("Select an option (1-6): ").strip()

            if choice == "6":
                print("\n👋 Goodbye!\n")
                break

            handler = _MENU_ACTIONS.get(choice)
            if handler is None:
                print("\n❌ Invalid option. Please select 1-6.")
                continue

            handler()

        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!\n")
            break
        except (ValueError, CryptoError, FileNotFoundError, OSError) as exc:
            print(f"\n❌ {exc}")
        except Exception as exc:
            print(f"\n❌ Unexpected error: {exc}")


if __name__ == "__main__":
    main()
