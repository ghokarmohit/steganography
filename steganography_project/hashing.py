"""
=============================================================================
Module: hashing.py
Project: Image Steganography Cybersecurity System
Description: Cryptographic hashing and integrity verification using SHA-256.

Cybersecurity Concepts:
- SHA-256 (Secure Hash Algorithm 256-bit): A cryptographic one-way hash
  function that generates a deterministic 256-bit (32-byte) digest.
- Avalanche Effect: A single bit change in the input produces a completely
  different hash digest (>50% of bits flip).
- Integrity Verification: Guarantees that the secret message has not been
  tampered with, corrupted, or altered while hidden inside the image.
- Timing-Attack Resistant Comparison: Uses constant-time equality check
  (hmac.compare_digest) to prevent side-channel timing attacks.
=============================================================================
"""

import hashlib
import hmac
from typing import Union


def compute_sha256_bytes(data: bytes) -> bytes:
    """
    Computes the raw 32-byte SHA-256 cryptographic digest of the input data.

    Args:
        data (bytes): Input byte stream (e.g., plaintext message).

    Returns:
        bytes: 32-byte binary SHA-256 digest.
    """
    hasher = hashlib.sha256()
    hasher.update(data)
    return hasher.digest()


def compute_sha256(data: bytes) -> str:
    """
    Computes the hexadecimal string representation of the SHA-256 hash.

    Args:
        data (bytes): Input byte stream.

    Returns:
        str: 64-character lowercase hexadecimal SHA-256 string.
    """
    hasher = hashlib.sha256()
    hasher.update(data)
    return hasher.hexdigest()


def compute_file_sha256(filepath: str) -> str:
    """
    Computes the SHA-256 hash of a file by reading in 64KB chunks.
    Useful for verifying carrier and stego image file integrity.

    Args:
        filepath (str): Path to the target file.

    Returns:
        str: 64-character hexadecimal SHA-256 digest.
    """
    hasher = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            hasher.update(chunk)
    return hasher.hexdigest()


def verify_sha256(data: bytes, expected_hash: Union[bytes, str]) -> bool:
    """
    Verifies that the SHA-256 hash of data matches the expected hash.
    Employs hmac.compare_digest() to mitigate timing-based side-channel attacks.

    Args:
        data (bytes): Data to verify.
        expected_hash (bytes | str): Expected SHA-256 digest (32 bytes or 64 hex chars).

    Returns:
        bool: True if hashes match exactly, False otherwise.
    """
    if isinstance(expected_hash, str):
        actual_hash_hex = compute_sha256(data)
        return hmac.compare_digest(actual_hash_hex.lower(), expected_hash.lower())
    elif isinstance(expected_hash, (bytes, bytearray)):
        actual_hash_bytes = compute_sha256_bytes(data)
        return hmac.compare_digest(actual_hash_bytes, bytes(expected_hash))
    else:
        raise TypeError("expected_hash must be either a hex string or bytes.")
