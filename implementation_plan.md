# Implementation Plan - Image Steganography Cybersecurity Project

Build a complete, professional, offline Python cybersecurity application that securely encrypts secret messages using **AES-256** (with **PBKDF2** key derivation and **SHA-256** integrity verification) and conceals the ciphertext into images using the **LSB (Least Significant Bit)** steganography algorithm, packaged in a modern dark cybersecurity-themed **CustomTkinter** GUI.

## User Review Required

> [!IMPORTANT]
> - The application will use **AES-256-GCM** (Galois/Counter Mode) coupled with an explicit **SHA-256 digest** verification of the plaintext. This guarantees both cryptographic authenticity and tamper-detection.
> - Supported image formats are strictly lossless (**PNG** and **BMP**). Lossy formats like JPEG discard LSB data during compression, which would destroy hidden messages. The application will explicitly explain and enforce this.
> - The project is completely local and offline. No network requests or database connections are used.

## Proposed Changes

The project will be placed in `steganography_project/` with clean modular architecture:

```
steganography_project/
├── main.py              # Application entry point & dependency checks
├── gui.py               # CustomTkinter dark cybersecurity UI (Dashboard, Encode, Decode, Analyzer, About)
├── steganography.py     # LSB embedding, extraction, payload packaging, and capacity calculator
├── encryption.py        # AES-256 encryption/decryption, PBKDF2 key derivation, salt & nonce handling
├── hashing.py           # SHA-256 digest computation and integrity verification
├── requirements.txt     # Dependencies: customtkinter, pillow, cryptography
├── test_pipeline.py     # Automated test suite validating end-to-end crypto, stego, tamper detection
├── input_images/        # Pre-generated sample carrier images (PNG, BMP) for immediate testing
└── output/              # Target directory for generated stego images
```

---

### Core Cryptographic & Steganographic Modules

#### [NEW] [hashing.py](file:///c:/Users/mohit/Desktop/202503103520001/ICS%20Project/steganography_project/hashing.py)
- `compute_sha256(data: bytes) -> str`: Returns hexadecimal SHA-256 digest.
- `compute_sha256_bytes(data: bytes) -> bytes`: Returns raw 32-byte SHA-256 digest for compact binary payload embedding.
- `verify_sha256(data: bytes, expected_hash: bytes | str) -> bool`: Constant-time comparison to prevent timing attacks.

#### [NEW] [encryption.py](file:///c:/Users/mohit/Desktop/202503103520001/ICS%20Project/steganography_project/encryption.py)
- `derive_key(password: str, salt: bytes, iterations: int = 100_000) -> bytes`: Uses PBKDF2-HMAC-SHA256 with 100,000 iterations to derive a 256-bit key from user passphrase.
- `encrypt_message(plaintext: str, password: str) -> dict`:
  - Generates cryptographically secure 16-byte salt (`os.urandom(16)`) and 12-byte nonce (`os.urandom(12)`).
  - Derives 256-bit key.
  - Encrypts plaintext with AES-256-GCM.
  - Computes 32-byte SHA-256 hash of original plaintext.
  - Returns dictionary with salt, nonce, tag, ciphertext, and sha256.
- `decrypt_message(salt: bytes, nonce: bytes, tag: bytes, ciphertext: bytes, expected_sha256: bytes, password: str) -> str`:
  - Derives key from password and salt.
  - Decrypts and authenticates AES-256-GCM ciphertext.
  - Verifies decrypted plaintext against expected SHA-256 digest.
  - Raises custom exceptions (`InvalidPasswordOrCorruptedError`, `IntegrityVerificationFailedError`) on failure.

#### [NEW] [steganography.py](file:///c:/Users/mohit/Desktop/202503103520001/ICS%20Project/steganography_project/steganography.py)
- Binary Packet Structure:
  - `[MAGIC (4B: b"STEG")]` + `[VERSION (1B: 0x01)]` + `[SALT (16B)]` + `[NONCE (12B)]` + `[TAG (16B)]` + `[SHA256 (32B)]` + `[CIPHERTEXT_LEN (4B)]` + `[CIPHERTEXT (N bytes)]`.
- `calculate_capacity(image_path: str) -> dict`:
  - Returns width, height, total pixels, total raw capacity (bits/bytes), usable payload capacity, color channels, and format validation.
- `embed_secret(image_path: str, payload_bytes: bytes, output_path: str) -> dict`:
  - Validates image capacity.
  - Embeds bitstream into least significant bits of RGB color channels.
  - Saves as lossless PNG/BMP.
- `extract_secret(image_path: str) -> bytes`:
  - Reads LSBs, verifies magic header `STEG`, reads packet header to find payload length, and extracts payload.

---

### User Interface & Presentation

#### [NEW] [gui.py](file:///c:/Users/mohit/Desktop/202503103520001/ICS%20Project/steganography_project/gui.py)
- Modern Dark Cyber Theme:
  - Obsidian `#0A0E14` & Navy Slate `#151B26` containers with Electric Cyan `#00E5FF` / Emerald `#00F5A0` accents.
- Responsive Sidebar:
  - 🛡️ Dashboard / Overview
  - 🔒 Encode (Hide Message)
  - 🔓 Decode (Extract Message)
  - 📊 Image & Capacity Inspector
  - ℹ️ About & Cryptography Architecture
- **Encode View**:
  - Image file selector + live thumbnail preview with dimensions badge.
  - Live payload capacity meter (progress bar showing % of image capacity used as user types).
  - Secret message textarea with live char & byte count.
  - Password input with toggle visibility & password strength indicator.
  - Output path selector (defaults to `output/stego_<timestamp>.png`).
  - Encode & Save action button with status banner.
- **Decode View**:
  - Stego image selector + thumbnail preview.
  - Password input with toggle visibility.
  - Extract & Decrypt action button.
  - Security audit results:
    - Header Magic status badge
    - PBKDF2 key derivation status
    - AES-256 decryption status
    - SHA-256 integrity verification badge
  - Read-only secret message display with "Copy to Clipboard" and "Export to TXT".
- **Image Inspector View**:
  - Capacity calculator and carrier comparison tool.
- **About View**:
  - Technical cybersecurity documentation with diagrams for LSB, AES-256-GCM, PBKDF2, and SHA-256.

#### [NEW] [main.py](file:///c:/Users/mohit/Desktop/202503103520001/ICS%20Project/steganography_project/main.py)
- Dependency checker and launcher for the CustomTkinter GUI.

#### [NEW] [requirements.txt](file:///c:/Users/mohit/Desktop/202503103520001/ICS%20Project/steganography_project/requirements.txt)
- `customtkinter>=5.2.0`
- `Pillow>=10.0.0`
- `cryptography>=42.0.0`

---

### Verification and Testing

#### [NEW] [test_pipeline.py](file:///c:/Users/mohit/Desktop/202503103520001/ICS%20Project/steganography_project/test_pipeline.py)
- Automated end-to-end tests:
  1. PBKDF2 derivation & AES-256 encryption/decryption round-trip.
  2. Password mismatch rejection test.
  3. SHA-256 integrity tamper-detection test (modifying 1 bit in ciphertext causes rejection).
  4. LSB steganography encode -> save -> extract round-trip on generated sample images.
  5. Capacity overflow prevention test.

#### Sample Carrier Images
- Generate sample PNG and BMP carrier images in `input_images/` with visually appealing patterns (cyber grid, abstract gradient) so testing can occur immediately.

## Verification Plan

### Automated Tests
1. Install dependencies:
   `pip install -r steganography_project/requirements.txt`
2. Run automated test suite:
   `python steganography_project/test_pipeline.py`
   All cryptographic, steganographic, tamper-detection, and edge-case tests must pass.

### Manual Verification
1. Launch application:
   `python steganography_project/main.py`
2. Perform end-to-end Encode flow:
   - Select `input_images/sample_carrier.png`
   - Enter secret message: `"Top Secret Mission: Security Audit 2026"`
   - Enter password: `"CyberKey@2026!"`
   - Encode & save to `output/stego_test.png`
3. Perform end-to-end Decode flow:
   - Select `output/stego_test.png`
   - Enter password `"CyberKey@2026!"`
   - Verify SHA-256 badge turns green ("Integrity Verified") and exact secret message is recovered.
4. Test wrong password on `output/stego_test.png` and verify failure message.
5. Review About page layout and responsive UI design.
