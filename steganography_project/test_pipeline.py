"""
=============================================================================
Module: test_pipeline.py
Project: Image Steganography Cybersecurity System
Description: Comprehensive automated test suite validating cryptographic logic,
LSB steganography, tamper detection, and error handling.
=============================================================================
"""

import os
import unittest
from PIL import Image

from hashing import compute_sha256, compute_sha256_bytes, verify_sha256
from encryption import (
    derive_key,
    encrypt_payload,
    decrypt_payload,
    EmptyMessageError,
    EmptyPasswordError,
    IncorrectPasswordOrCorruptedError,
    IntegrityCheckFailedError,
)
from steganography import (
    hide_message,
    extract_message,
    get_image_info,
    InsufficientCapacityError,
    UnsupportedFormatError,
    NoHiddenMessageError,
)


class TestSteganographyCybersecurity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base_dir = os.path.dirname(os.path.abspath(__file__))
        cls.input_dir = os.path.join(cls.base_dir, "input_images")
        cls.output_dir = os.path.join(cls.base_dir, "output")
        os.makedirs(cls.output_dir, exist_ok=True)

        cls.sample_png = os.path.join(cls.input_dir, "cyber_carrier_1.png")
        cls.sample_bmp = os.path.join(cls.input_dir, "cyber_carrier_2.bmp")

        # Create carrier images if not already present
        if not os.path.exists(cls.sample_png):
            from create_sample_assets import generate_carrier_png
            generate_carrier_png(cls.sample_png, 400, 300)
        if not os.path.exists(cls.sample_bmp):
            from create_sample_assets import generate_carrier_bmp
            generate_carrier_bmp(cls.sample_bmp, 320, 240)

    # -------------------------------------------------------------------------
    # Hashing Tests (SHA-256)
    # -------------------------------------------------------------------------
    def test_01_sha256_computation_and_verification(self):
        """Validates SHA-256 calculation and constant-time verification."""
        data = b"CONFIDENTIAL_AGENT_REPORT_2026"
        digest_hex = compute_sha256(data)
        digest_bytes = compute_sha256_bytes(data)

        self.assertEqual(len(digest_hex), 64)
        self.assertEqual(len(digest_bytes), 32)
        self.assertTrue(verify_sha256(data, digest_hex))
        self.assertTrue(verify_sha256(data, digest_bytes))
        self.assertFalse(verify_sha256(b"ALTERED_DATA", digest_hex))

    def test_02_sha256_avalanche_effect(self):
        """Verifies that flipping 1 bit changes >30% (ideally ~50%) of the hash bits."""
        msg1 = b"TopSecret1"
        msg2 = b"TopSecret2"  # only 1 char difference
        hash1 = compute_sha256_bytes(msg1)
        hash2 = compute_sha256_bytes(msg2)

        # Count bit differences (Hamming distance)
        diff_bits = 0
        for b1, b2 in zip(hash1, hash2):
            diff_bits += bin(b1 ^ b2).count("1")

        # For 256 bits, avalanche effect typically flips ~128 bits
        self.assertGreater(diff_bits, 80, "Avalanche effect failed: too few bit flips")

    # -------------------------------------------------------------------------
    # Encryption Tests (PBKDF2 + AES-256-GCM)
    # -------------------------------------------------------------------------
    def test_03_pbkdf2_key_derivation_consistency(self):
        """Verifies PBKDF2 derives reproducible keys for identical salt/password and distinct keys for different salts."""
        password = "CyberPassphrase!2026"
        salt1 = os.urandom(16)
        salt2 = os.urandom(16)

        key1 = derive_key(password, salt1)
        key1_reproduced = derive_key(password, salt1)
        key2 = derive_key(password, salt2)

        self.assertEqual(len(key1), 32)  # 256 bits
        self.assertEqual(key1, key1_reproduced)
        self.assertNotEqual(key1, key2, "Different salts must produce different keys")

    def test_04_encryption_roundtrip(self):
        """Encrypts a plaintext and decrypts with correct password."""
        message = "CLASSIFIED: Operation Nightfall Alpha Coordinates 45.123, -93.456"
        password = "MasterPassword#991"

        crypto_data = encrypt_payload(message, password)
        decrypted_text, sha256_hex = decrypt_payload(
            salt=crypto_data["salt"],
            nonce=crypto_data["nonce"],
            ciphertext_with_tag=crypto_data["ciphertext_with_tag"],
            expected_sha256=crypto_data["plaintext_sha256"],
            password=password,
        )

        self.assertEqual(decrypted_text, message)
        self.assertEqual(sha256_hex, crypto_data["plaintext_sha256"].hex())

    def test_05_wrong_password_rejection(self):
        """Ensures decrypting with an incorrect password triggers authentication failure."""
        message = "Secret payload to protect"
        correct_password = "CorrectPass123!"
        wrong_password = "WrongPassword123!"

        crypto_data = encrypt_payload(message, correct_password)

        with self.assertRaises(IncorrectPasswordOrCorruptedError):
            decrypt_payload(
                salt=crypto_data["salt"],
                nonce=crypto_data["nonce"],
                ciphertext_with_tag=crypto_data["ciphertext_with_tag"],
                expected_sha256=crypto_data["plaintext_sha256"],
                password=wrong_password,
            )

    def test_06_ciphertext_tamper_detection(self):
        """Verifies that tampering with ciphertext/tag is detected by AES-GCM authentication."""
        message = "Bank Transfer Approval: $5,000,000"
        password = "SecureBankPassword789!"
        crypto_data = encrypt_payload(message, password)

        # Corrupt one byte in ciphertext
        tampered_ciphertext = bytearray(crypto_data["ciphertext_with_tag"])
        tampered_ciphertext[5] ^= 0xFF

        with self.assertRaises(IncorrectPasswordOrCorruptedError):
            decrypt_payload(
                salt=crypto_data["salt"],
                nonce=crypto_data["nonce"],
                ciphertext_with_tag=bytes(tampered_ciphertext),
                expected_sha256=crypto_data["plaintext_sha256"],
                password=password,
            )

    def test_07_empty_message_and_password_validation(self):
        """Verifies validation on empty message and empty password."""
        with self.assertRaises(EmptyMessageError):
            encrypt_payload("", "pass123")
        with self.assertRaises(EmptyMessageError):
            encrypt_payload("   ", "pass123")
        with self.assertRaises(EmptyPasswordError):
            encrypt_payload("Hello", "")

    # -------------------------------------------------------------------------
    # Steganography Tests (LSB Embedding and Extraction)
    # -------------------------------------------------------------------------
    def test_08_steganography_png_end_to_end(self):
        """Tests complete Encode -> Save -> Extract -> Decrypt workflow on PNG."""
        secret_message = (
            "DEFENSE INTEL: Critical infrastructure SCADA network audit initiated. "
            "Zero vulnerabilities detected in air-gapped terminal. All telemetry encrypted."
        )
        password = "SecurityKey@2026!"
        output_stego = os.path.join(self.output_dir, "test_stego_output.png")

        # Encode
        encode_res = hide_message(
            image_path=self.sample_png,
            secret_message=secret_message,
            password=password,
            output_path=output_stego,
        )
        self.assertEqual(encode_res["status"], "success")
        self.assertTrue(os.path.exists(output_stego))

        # Decode
        decode_res = extract_message(
            image_path=output_stego,
            password=password,
        )
        self.assertEqual(decode_res["status"], "success")
        self.assertEqual(decode_res["secret_message"], secret_message)
        self.assertTrue(decode_res["sha256_verified"])

    def test_09_steganography_bmp_end_to_end(self):
        """Tests complete Encode -> Save -> Extract -> Decrypt workflow on BMP."""
        secret_message = "Tactical transmission via uncompressed bitmap."
        password = "BmpCipherKey#42"
        output_stego = os.path.join(self.output_dir, "test_stego_output.bmp")

        encode_res = hide_message(
            image_path=self.sample_bmp,
            secret_message=secret_message,
            password=password,
            output_path=output_stego,
        )
        self.assertEqual(encode_res["status"], "success")

        decode_res = extract_message(
            image_path=output_stego,
            password=password,
        )
        self.assertEqual(decode_res["secret_message"], secret_message)
        self.assertTrue(decode_res["sha256_verified"])

    def test_10_stego_wrong_password_rejection(self):
        """Tests that extracting with a wrong password fails with clear error."""
        output_stego = os.path.join(self.output_dir, "test_stego_output.png")
        with self.assertRaises(IncorrectPasswordOrCorruptedError):
            extract_message(image_path=output_stego, password="IncorrectPassword#999")

    def test_11_regular_image_no_hidden_message(self):
        """Tests that reading a clean carrier image raises NoHiddenMessageError."""
        with self.assertRaises(NoHiddenMessageError):
            extract_message(image_path=self.sample_png, password="AnyPassword123")

    def test_12_insufficient_capacity_check(self):
        """Tests that exceeding carrier image capacity raises InsufficientCapacityError."""
        # Create a tiny 5x5 image (25 pixels = 75 bits = 9 bytes capacity)
        tiny_img_path = os.path.join(self.output_dir, "tiny_carrier.png")
        tiny_img = Image.new("RGB", (5, 5), (0, 0, 0))
        tiny_img.save(tiny_img_path)

        with self.assertRaises(InsufficientCapacityError):
            hide_message(
                image_path=tiny_img_path,
                secret_message="This message is much too large for a 5x5 image.",
                password="pass",
                output_path=os.path.join(self.output_dir, "overflow.png"),
            )

    def test_13_unsupported_format_warning(self):
        """Tests that attempting to hide in a .jpg triggers UnsupportedFormatError."""
        fake_jpg = os.path.join(self.output_dir, "carrier.jpg")
        with open(fake_jpg, "wb") as f:
            f.write(b"fake_jpeg_data")

        with self.assertRaises(UnsupportedFormatError):
            hide_message(fake_jpg, "secret", "pass", "out.png")


if __name__ == "__main__":
    unittest.main(verbosity=2)
