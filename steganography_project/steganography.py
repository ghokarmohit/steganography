"""
=============================================================================
Module: steganography.py
Project: Image Steganography Cybersecurity System
Description: LSB (Least Significant Bit) Image Steganography Engine.

Cybersecurity Concepts:
- Steganography ("covered writing"): Concealing the very existence of a secret
  message inside an ordinary carrier medium (digital image).
- LSB Substitution: Modifying the least significant bit (bit 0) of RGB color
  channels. A change of 1 unit in a channel value (e.g. 182 -> 183) produces an
  imperceptible change in human visual perception (Delta-E < 1.0).
- Lossless Format Requirement: Steganography MUST use lossless image formats
  such as PNG or BMP. Lossy compression formats like JPEG apply Discrete Cosine
  Transform (DCT) and quantization, which discards high-frequency pixel details
  and destroys LSB-encoded data.
- Structured Binary Packet:
  [MAGIC: 4B ("STEG")] + [VER: 1B (0x01)] + [SALT: 16B] + [NONCE: 12B] +
  [SHA256: 32B] + [CIPHERTEXT_LEN: 4B] + [CIPHERTEXT: N Bytes]
=============================================================================
"""

import os
import struct
from typing import Dict, Any, Tuple
from PIL import Image

from encryption import (
    encrypt_payload,
    decrypt_payload,
    StegoCryptoError,
    SALT_SIZE_BYTES,
    NONCE_SIZE_BYTES,
)

# Steganography Protocol Constants
MAGIC_HEADER = b"STEG"        # 4 bytes identifier
PROTOCOL_VERSION = 0x01       # 1 byte version
SHA256_SIZE_BYTES = 32        # 32 bytes plaintext integrity hash
LEN_FIELD_SIZE_BYTES = 4      # 4 bytes unsigned int (>I) for ciphertext length

# Fixed header size:
# 4 (Magic) + 1 (Version) + 16 (Salt) + 12 (Nonce) + 32 (SHA256) + 4 (Length) = 69 bytes
FIXED_HEADER_SIZE_BYTES = (
    len(MAGIC_HEADER)
    + 1
    + SALT_SIZE_BYTES
    + NONCE_SIZE_BYTES
    + SHA256_SIZE_BYTES
    + LEN_FIELD_SIZE_BYTES
)
FIXED_HEADER_SIZE_BITS = FIXED_HEADER_SIZE_BYTES * 8  # 552 bits


class StegoError(Exception):
    """Base exception for steganography operations."""
    pass


class UnsupportedFormatError(StegoError):
    """Raised when an unsupported or lossy image format is selected."""
    pass


class InsufficientCapacityError(StegoError):
    """Raised when the message payload exceeds available carrier image capacity."""
    pass


class NoHiddenMessageError(StegoError):
    """Raised when the carrier image does not contain the STEG magic identifier."""
    pass


class CorruptedStegoDataError(StegoError):
    """Raised when extracted steganographic packet structure is invalid or truncated."""
    pass


def get_image_info(image_path: str) -> Dict[str, Any]:
    """
    Analyzes an image and computes steganographic capacity metrics.

    Args:
        image_path (str): Path to carrier image file.

    Returns:
        dict: Detailed metadata and capacity statistics.
    """
    if not os.path.isfile(image_path):
        raise FileNotFoundError(f"Image not found at path: {image_path}")

    ext = os.path.splitext(image_path)[1].lower()
    is_lossless = ext in [".png", ".bmp"]

    file_size_bytes = os.path.getsize(image_path)

    with Image.open(image_path) as img:
        width, height = img.size
        mode = img.mode
        img_format = (img.format or ext.replace(".", "").upper()).upper()

    total_pixels = width * height
    # We use 3 channels (RGB) for embedding: 1 bit per channel = 3 bits per pixel
    raw_capacity_bits = total_pixels * 3
    raw_capacity_bytes = raw_capacity_bits // 8

    usable_payload_bytes = max(0, raw_capacity_bytes - FIXED_HEADER_SIZE_BYTES)

    return {
        "file_path": image_path,
        "file_name": os.path.basename(image_path),
        "file_size_bytes": file_size_bytes,
        "file_size_str": format_bytes(file_size_bytes),
        "dimensions": (width, height),
        "width": width,
        "height": height,
        "total_pixels": total_pixels,
        "mode": mode,
        "format": img_format,
        "extension": ext,
        "is_lossless": is_lossless,
        "raw_capacity_bytes": raw_capacity_bytes,
        "usable_capacity_bytes": usable_payload_bytes,
        "usable_capacity_str": format_bytes(usable_payload_bytes),
        "fixed_header_bytes": FIXED_HEADER_SIZE_BYTES,
    }


def format_bytes(size: int) -> str:
    """Formats byte counts into human-readable strings (B, KB, MB)."""
    if size < 1024:
        return f"{size} B"
    elif size < 1024 * 1024:
        return f"{size / 1024:.2f} KB"
    else:
        return f"{size / (1024 * 1024):.2f} MB"


def _bytes_to_bits(data: bytes) -> list:
    """Converts a bytes object into a list of integers (0 or 1), MSB first."""
    bits = []
    for byte in data:
        for i in range(7, -1, -1):
            bits.append((byte >> i) & 1)
    return bits


def _bits_to_bytes(bits: list) -> bytes:
    """Converts a list of bits (0 or 1) into a bytes object."""
    byte_array = bytearray()
    for i in range(0, len(bits), 8):
        byte_chunk = bits[i : i + 8]
        if len(byte_chunk) < 8:
            break
        byte_val = 0
        for bit in byte_chunk:
            byte_val = (byte_val << 1) | bit
        byte_array.append(byte_val)
    return bytes(byte_array)


def hide_message(
    image_path: str,
    secret_message: str,
    password: str,
    output_path: str,
) -> Dict[str, Any]:
    """
    Encrypts secret_message with AES-256-GCM and hides the binary packet
    into image_path using LSB steganography, saving the result to output_path.

    Args:
        image_path (str): Input carrier image path (PNG or BMP).
        secret_message (str): Secret plaintext to hide.
        password (str): Passphrase for PBKDF2 + AES-256.
        output_path (str): Destination path for the stego image (.png).

    Returns:
        dict: Operation summary with statistics and hashes.
    """
    # Step 1: Format validation
    ext = os.path.splitext(image_path)[1].lower()
    if ext in [".jpg", ".jpeg", ".webp"]:
        raise UnsupportedFormatError(
            f"Lossy image format '{ext.upper()}' is not supported. "
            "JPEG compression irreversibly modifies pixel values and destroys LSB data. "
            "Please select a PNG or BMP image."
        )

    out_ext = os.path.splitext(output_path)[1].lower()
    if out_ext not in [".png", ".bmp"]:
        # Enforce lossless output
        output_path = os.path.splitext(output_path)[0] + ".png"

    # Step 2: Encrypt plaintext message
    crypto_result = encrypt_payload(secret_message, password)
    salt = crypto_result["salt"]
    nonce = crypto_result["nonce"]
    ciphertext = crypto_result["ciphertext_with_tag"]
    plaintext_sha256 = crypto_result["plaintext_sha256"]

    # Step 3: Assemble binary packet
    # [MAGIC(4)] + [VER(1)] + [SALT(16)] + [NONCE(12)] + [SHA256(32)] + [CIPHERTEXT_LEN(4)] + [CIPHERTEXT]
    ciphertext_len = len(ciphertext)
    header = (
        MAGIC_HEADER
        + bytes([PROTOCOL_VERSION])
        + salt
        + nonce
        + plaintext_sha256
        + struct.pack(">I", ciphertext_len)
    )
    full_packet = header + ciphertext
    required_bits = len(full_packet) * 8

    # Step 4: Open image and verify capacity
    with Image.open(image_path) as img:
        img_rgb = img.convert("RGB")
        width, height = img_rgb.size
        pixel_bytes = bytearray(img_rgb.tobytes())

    total_available_bits = len(pixel_bytes)  # 1 bit per RGB byte
    if required_bits > total_available_bits:
        max_payload_bytes = max(0, (total_available_bits // 8) - FIXED_HEADER_SIZE_BYTES)
        raise InsufficientCapacityError(
            f"Payload requires {len(full_packet)} bytes ({required_bits} bits), "
            f"but this image only holds {total_available_bits // 8} bytes ({total_available_bits} bits).\n"
            f"Maximum secret message capacity for this image is ~{max_payload_bytes} bytes. "
            "Please choose a larger carrier image or reduce message size."
        )

    # Step 5: Embed bitstream into LSB of pixel bytes
    packet_bits = _bytes_to_bits(full_packet)
    for idx, bit in enumerate(packet_bits):
        # Clear least significant bit (bit 0) and OR with secret bit
        pixel_bytes[idx] = (pixel_bytes[idx] & 0xFE) | bit

    # Step 6: Save lossless stego image
    stego_img = Image.frombytes("RGB", (width, height), bytes(pixel_bytes))

    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    save_format = "BMP" if output_path.lower().endswith(".bmp") else "PNG"
    stego_img.save(output_path, format=save_format)

    capacity_used_pct = (required_bits / total_available_bits) * 100

    return {
        "status": "success",
        "output_path": output_path,
        "carrier_dimensions": (width, height),
        "carrier_pixels": width * height,
        "message_chars": len(secret_message),
        "message_bytes": len(secret_message.encode("utf-8")),
        "ciphertext_bytes": ciphertext_len,
        "total_payload_bytes": len(full_packet),
        "capacity_used_pct": capacity_used_pct,
        "plaintext_sha256": plaintext_sha256.hex(),
        "save_format": save_format,
    }


def extract_message(image_path: str, password: str) -> Dict[str, Any]:
    """
    Extracts, authenticates, and decrypts a secret message hidden inside image_path.

    Args:
        image_path (str): Path to stego image file.
        password (str): Passphrase used during encryption.

    Returns:
        dict: Decryption results containing the recovered message,
              integrity check status, and metadata.
    """
    if not os.path.isfile(image_path):
        raise FileNotFoundError(f"Stego image not found at: {image_path}")

    # Step 1: Open image and read pixel stream
    with Image.open(image_path) as img:
        img_rgb = img.convert("RGB")
        pixel_bytes = img_rgb.tobytes()

    total_bits = len(pixel_bytes)
    if total_bits < FIXED_HEADER_SIZE_BITS:
        raise StegoError("Image is too small to contain a valid steganography packet.")

    # Step 2: Extract the fixed header (552 bits = 69 bytes)
    header_bits = [pixel_bytes[i] & 1 for i in range(FIXED_HEADER_SIZE_BITS)]
    header_bytes = _bits_to_bytes(header_bits)

    # Step 3: Validate MAGIC header
    magic = header_bytes[0:4]
    if magic != MAGIC_HEADER:
        raise NoHiddenMessageError(
            "No valid steganography signature found in this image.\n"
            "Either this is a regular image, or the LSB data was modified / compressed."
        )

    # Step 4: Parse header fields
    version = header_bytes[4]
    if version != PROTOCOL_VERSION:
        raise CorruptedStegoDataError(f"Unsupported stego protocol version: {version}")

    salt = header_bytes[5:21]                     # 16 bytes
    nonce = header_bytes[21:33]                   # 12 bytes
    plaintext_sha256 = header_bytes[33:65]        # 32 bytes
    ciphertext_len = struct.unpack(">I", header_bytes[65:69])[0]  # 4 bytes uint32

    # Step 5: Capacity & boundary check
    total_required_bits = (FIXED_HEADER_SIZE_BYTES + ciphertext_len) * 8
    if total_required_bits > total_bits:
        raise CorruptedStegoDataError(
            "Stego packet length header indicates data beyond image boundaries. "
            "The image file appears corrupted or truncated."
        )

    # Step 6: Extract ciphertext bits
    ciphertext_start_bit = FIXED_HEADER_SIZE_BITS
    ciphertext_end_bit = ciphertext_start_bit + (ciphertext_len * 8)
    ciphertext_bits = [pixel_bytes[i] & 1 for i in range(ciphertext_start_bit, ciphertext_end_bit)]
    ciphertext_with_tag = _bits_to_bytes(ciphertext_bits)

    # Step 7: Decrypt and verify SHA-256 integrity
    # decrypt_payload raises IncorrectPasswordOrCorruptedError or IntegrityCheckFailedError
    decrypted_text, recovered_sha256 = decrypt_payload(
        salt=salt,
        nonce=nonce,
        ciphertext_with_tag=ciphertext_with_tag,
        expected_sha256=plaintext_sha256,
        password=password,
    )

    return {
        "status": "success",
        "secret_message": decrypted_text,
        "message_chars": len(decrypted_text),
        "message_bytes": len(decrypted_text.encode("utf-8")),
        "ciphertext_bytes": ciphertext_len,
        "sha256_verified": True,
        "sha256_hex": recovered_sha256,
        "protocol_version": version,
    }
