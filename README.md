# CYBERSTEG — AES-256-GCM & LSB Image Steganography in Python

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/)
[![Encryption](https://img.shields.io/badge/Encryption-AES--256--GCM-00C853.svg)](#security-architecture)
[![Key Derivation](https://img.shields.io/badge/KDF-PBKDF2--HMAC--SHA256-00B0FF.svg)](#security-architecture)
[![GUI](https://img.shields.io/badge/GUI-CustomTkinter-1F6FEB.svg)](#key-features)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](#license)

**CYBERSTEG** is a 100% offline **Python image steganography and cryptography** application that hides encrypted secret messages inside lossless **PNG** and **BMP** images using **Least Significant Bit (LSB)** embedding, **AES-256-GCM** authenticated encryption, **PBKDF2-HMAC-SHA256** key derivation, and **SHA-256** integrity verification—wrapped in a dark-mode **CustomTkinter** GUI.

---

## Key Features

- **AES-256-GCM Authenticated Encryption:** Protects secret messages with confidentiality and a 128-bit GHASH authentication tag to detect tampering.
- **PBKDF2-HMAC-SHA256 Key Hardening:** Derives encryption keys from passphrases using a random 16-byte salt and 100,000 iterations.
- **SHA-256 Integrity Verification:** Seals the plaintext SHA-256 digest inside the binary packet and verifies it in constant time on extraction.
- **Lossless LSB Image Steganography:** Embeds 3 bits per pixel across RGB channels in PNG and BMP carrier images with imperceptible visual change.
- **Live Capacity & Password Telemetry:** Real-time payload capacity meter, passphrase strength evaluator, and image capacity inspector.
- **100% Offline & Local:** No internet connection, external APIs, or database required.

---

## Security Architecture

1. **Encode:** `Plaintext` + `Passphrase` → `PBKDF2 (100k rounds + 16B Salt)` → `AES-256-GCM` → `Binary Packet (STEG | Salt | Nonce | SHA-256 | Length | Ciphertext)` → `RGB LSB Embedding (PNG/BMP)`
2. **Decode:** `Stego Image` → `LSB Extraction` → `Verify Magic Header (STEG)` → `PBKDF2 + AES-256-GCM Decrypt` → `Verify SHA-256 Digest`

---

## Quick Start

### 1. Install Dependencies

```bash
cd steganography_project
pip install -r requirements.txt
```

### 2. Run the Application

From `steganography_project/`:

```bash
python main.py
```

Or from the repository root:

```bash
python main.py
```

### 3. Run the Test Suite

```bash
cd steganography_project
python test_pipeline.py
```

---

## Project Structure

- `main.py` / `run.py` — Root launchers
- `steganography_project/gui.py` — CustomTkinter dark-mode GUI
- `steganography_project/steganography.py` — LSB embedding/extraction and binary packet framing
- `steganography_project/encryption.py` — PBKDF2 key derivation and AES-256-GCM encryption/decryption
- `steganography_project/hashing.py` — SHA-256 hashing and constant-time verification
- `steganography_project/test_pipeline.py` — Automated unit and end-to-end test suite
- `steganography_project/README.md` — Full technical documentation & binary packet specification

For the complete architecture diagram, packet layout, and cybersecurity notes, see [steganography_project/README.md](steganography_project/README.md).

---

## License

Developed as a B.Tech Cybersecurity Engineering project and licensed under the MIT License.
