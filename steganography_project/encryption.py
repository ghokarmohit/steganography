"""
=============================================================================
Module: encryption.py
Project: Image Steganography Cybersecurity System
Description: Cryptographic encryption and key derivation using AES-256 and PBKDF2.

Cybersecurity Concepts:
- AES-256 (Advanced Encryption Standard with 256-bit key): Industry-standard
  symmetric cipher approved by NIST for classified data. Provides 2^256 key
  combinations, rendering brute-force attacks computationally infeasible.
- GCM (Galois/Counter Mode): Modern AEAD (Authenticated Encryption with
  Associated Data) providing confidentiality, high throughput, and cryptographic
  authenticity (tamper detection).
- PBKDF2 (Password-Based Key Derivation Function 2): Derives a strong 256-bit
  cryptographic key from a human passphrase by applying HMAC-SHA256 over
  100,000 iterations.
- Salt (Cryptographic): Random 16 bytes generated per encryption to ensure
  identical passwords yield distinct derived keys, defeating precomputed rainbow
  table attacks.
- Nonce (Number Used Once): Unique 12-byte initialization vector per encryption
  to ensure the same plaintext produces completely different ciphertexts.
=============================================================================
"""

import os
from typing import Tuple, Dict, Any

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from hashing import compute_sha256_bytes, verify_sha256


class StegoCryptoError(Exception):
    """Base exception for cryptographic operations in the steganography system."""
    pass


class EmptyMessageError(StegoCryptoError):
    """Raised when the user provides an empty secret message."""
    pass


class EmptyPasswordError(StegoCryptoError):
    """Raised when the user provides an empty password."""
    pass


class IncorrectPasswordOrCorruptedError(StegoCryptoError):
    """Raised when decryption fails due to invalid password or altered ciphertext."""
    pass


class IntegrityCheckFailedError(StegoCryptoError):
    """Raised when decrypted plaintext does not match its expected SHA-256 digest."""
    pass


# Cryptographic Constants
SALT_SIZE_BYTES = 16          # 128-bit cryptographic salt
NONCE_SIZE_BYTES = 12         # 96-bit nonce recommended for AES-GCM
KEY_SIZE_BYTES = 32           # 256-bit encryption key (AES-256)
PBKDF2_ITERATIONS = 100_000   # 100,000 rounds of HMAC-SHA256
TAG_SIZE_BYTES = 16           # 128-bit GCM authentication tag


def derive_key(password: str, salt: bytes, iterations: int = PBKDF2_ITERATIONS) -> bytes:
    """
    Derives a 256-bit cryptographic key from a passphrase using PBKDF2-HMAC-SHA256.

    Args:
        password (str): User-provided passphrase.
        salt (bytes): 16-byte cryptographically secure random salt.
        iterations (int): Work factor (default: 100,000).

    Returns:
        bytes: 32-byte (256-bit) raw derived encryption key.
    """
    if not password:
        raise EmptyPasswordError("Password cannot be empty.")
    if not isinstance(salt, (bytes, bytearray)) or len(salt) != SALT_SIZE_BYTES:
        raise ValueError(f"Salt must be exactly {SALT_SIZE_BYTES} bytes.")

    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=KEY_SIZE_BYTES,
        salt=salt,
        iterations=iterations,
    )
    return kdf.derive(password.encode("utf-8"))


def encrypt_payload(plaintext: str, password: str) -> Dict[str, Any]:
    """
    Encrypts a plaintext secret message using AES-256-GCM with a PBKDF2-derived key
    and computes the SHA-256 integrity hash of the original plaintext.

    Steps:
    1. Validate non-empty message and password.
    2. Generate random 16-byte salt and 12-byte nonce.
    3. Compute SHA-256 digest of original plaintext for integrity verification.
    4. Derive 256-bit AES key via PBKDF2 (100k rounds).
    5. Encrypt plaintext via AES-256-GCM, producing ciphertext + auth tag.

    Args:
        plaintext (str): The secret message to encrypt.
        password (str): The encryption passphrase.

    Returns:
        dict containing:
            - 'salt': bytes (16B)
            - 'nonce': bytes (12B)
            - 'ciphertext_with_tag': bytes (ciphertext + 16B GCM tag)
            - 'plaintext_sha256': bytes (32B)
            - 'iterations': int (100000)
    """
    if not plaintext or not plaintext.strip():
        raise EmptyMessageError("Secret message cannot be empty.")
    if not password:
        raise EmptyPasswordError("Password cannot be empty.")

    plaintext_bytes = plaintext.encode("utf-8")

    # Step 1: Generate cryptographically secure salt & nonce
    salt = os.urandom(SALT_SIZE_BYTES)
    nonce = os.urandom(NONCE_SIZE_BYTES)

    # Step 2: Compute SHA-256 integrity digest of original plaintext
    plaintext_sha256 = compute_sha256_bytes(plaintext_bytes)

    # Step 3: Derive 256-bit key
    key = derive_key(password=password, salt=salt, iterations=PBKDF2_ITERATIONS)

    # Step 4: Encrypt with AES-256-GCM
    # Note: In cryptography's AESGCM.encrypt, the 16-byte authentication tag
    # is appended directly to the end of the ciphertext.
    aesgcm = AESGCM(key)
    ciphertext_with_tag = aesgcm.encrypt(nonce, plaintext_bytes, None)

    return {
        "salt": salt,
        "nonce": nonce,
        "ciphertext_with_tag": ciphertext_with_tag,
        "plaintext_sha256": plaintext_sha256,
        "iterations": PBKDF2_ITERATIONS,
    }


def decrypt_payload(
    salt: bytes,
    nonce: bytes,
    ciphertext_with_tag: bytes,
    expected_sha256: bytes,
    password: str,
    iterations: int = PBKDF2_ITERATIONS,
) -> Tuple[str, str]:
    """
    Decrypts an AES-256-GCM ciphertext payload and validates both GCM authentication
    tag and SHA-256 integrity digest.

    Steps:
    1. Validate inputs and password.
    2. Derive 256-bit key from password + salt via PBKDF2.
    3. Decrypt ciphertext using AES-256-GCM (verifies authentication tag).
       If invalid password or tampered ciphertext -> raises IncorrectPasswordOrCorruptedError.
    4. Compute SHA-256 digest of decrypted plaintext and compare with expected_sha256.
       If mismatch -> raises IntegrityCheckFailedError.
    5. Return decrypted plaintext string and hexadecimal SHA-256 hash.

    Args:
        salt (bytes): 16-byte PBKDF2 salt.
        nonce (bytes): 12-byte AES-GCM nonce.
        ciphertext_with_tag (bytes): Ciphertext with appended 16-byte auth tag.
        expected_sha256 (bytes): 32-byte expected SHA-256 digest of original message.
        password (str): Passphrase provided by user.
        iterations (int): PBKDF2 iterations.

    Returns:
        Tuple[str, str]: (Decrypted plaintext string, SHA-256 hex string).

    Raises:
        EmptyPasswordError: If password is empty.
        IncorrectPasswordOrCorruptedError: If key is wrong or data was corrupted.
        IntegrityCheckFailedError: If decrypted message failed SHA-256 verification.
    """
    if not password:
        raise EmptyPasswordError("Password cannot be empty.")

    # Step 1: Re-derive key using salt extracted from stego payload
    try:
        key = derive_key(password=password, salt=salt, iterations=iterations)
    except Exception as e:
        raise IncorrectPasswordOrCorruptedError(f"Key derivation failed: {str(e)}") from e

    # Step 2: Decrypt via AES-256-GCM
    aesgcm = AESGCM(key)
    try:
        decrypted_bytes = aesgcm.decrypt(nonce, ciphertext_with_tag, None)
    except InvalidTag as e:
        # InvalidTag is raised when password does not derive correct key OR
        # when the ciphertext/tag has been altered in transit/storage
        raise IncorrectPasswordOrCorruptedError(
            "Decryption failed: Incorrect password or corrupted steganography payload."
        ) from e
    except Exception as e:
        raise IncorrectPasswordOrCorruptedError(f"Decryption error: {str(e)}") from e

    # Step 3: Verify SHA-256 integrity
    if not verify_sha256(decrypted_bytes, expected_sha256):
        raise IntegrityCheckFailedError(
            "Integrity check failed: Plaintext SHA-256 hash does not match original digest! "
            "Data may have been altered or corrupted."
        )

    try:
        plaintext = decrypted_bytes.decode("utf-8")
    except UnicodeDecodeError as e:
        raise IncorrectPasswordOrCorruptedError("Decrypted data is not valid UTF-8 text.") from e

    sha256_hex = compute_sha256_bytes(decrypted_bytes).hex()
    return plaintext, sha256_hex
