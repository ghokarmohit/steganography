# CYBERSTEG // Image Steganography Cybersecurity System

> **B.Tech Cybersecurity Engineering Capstone Project**  
> A complete offline cryptographic and steganographic framework combining **AES-256-GCM**, **PBKDF2 Key Derivation**, **SHA-256 Plaintext Digest Verification**, and **Least Significant Bit (LSB)** image steganography into a modern CustomTkinter dark GUI.

---

## 📋 Table of Contents
1. [Project Overview](#-project-overview)
2. [Technology Stack](#-technology-stack)
3. [Key Features](#-key-features)
4. [Cryptographic & Steganographic Architecture](#-cryptographic--steganographic-architecture)
5. [Binary Packet Specification](#-binary-packet-specification)
6. [Project Directory Structure](#-project-directory-structure)
7. [Installation & Setup](#-installation--setup)
8. [Usage Guide](#-usage-guide)
   - [Hiding a Secret Message (Encode)](#1-hiding-a-secret-message-encode)
   - [Extracting a Secret Message (Decode)](#2-extracting-a-secret-message-decode)
   - [Image Capacity Inspector](#3-image-capacity-inspector)
9. [Automated Verification & Testing](#-automated-verification--testing)
10. [Cybersecurity Principles Explained](#-cybersecurity-principles-explained)

---

## 🛡️ Project Overview

**CYBERSTEG** implements **Defense-in-Depth** for confidential digital communications:
1. **Cryptographic Confidentiality & Authenticity**: The message is encrypted using **AES-256-GCM** (Galois/Counter Mode). Keys are derived from user passphrases using **PBKDF2-HMAC-SHA256** with a random 16-byte salt and 100,000 iterations to withstand rainbow tables and brute-force attacks.
2. **Steganographic Concealment & Deniability**: The encrypted binary packet is embedded into the **Least Significant Bits (LSB)** of 24-bit TrueColor image pixels (PNG / BMP). A change in bit 0 produces an imperceptible color difference ($\Delta E < 1.0$), making the stego image visually indistinguishable from the carrier.
3. **Cryptographic Integrity & Tamper Detection**: An independent **SHA-256 hash** of the original plaintext is sealed inside the stego header. Upon extraction, both the AES-GCM 128-bit authentication tag and the SHA-256 digest are evaluated. If even a single bit of the stego image is modified, extraction fails immediately with a clear security alert.
4. **100% Offline & Local**: No internet connectivity, no external API calls, and no database required. All keys and memory are wiped upon application exit.

---

## 💻 Technology Stack

| Layer / Role | Technology | Purpose |
| :--- | :--- | :--- |
| **Language** | Python 3.8+ (Tested on Python 3.11) | Core logic & scripting |
| **GUI Framework** | `customtkinter` (v6.0.0+) | Modern, dark-mode cybersecurity user interface |
| **Image Processing** | `Pillow` (PIL v12.0.0+) | Pixel buffer manipulation, lossless format handling, thumbnails |
| **Symmetric Encryption** | `cryptography` (AES-256-GCM) | Confidentiality & AEAD authenticated encryption |
| **Key Derivation** | `cryptography` (PBKDF2HMAC-SHA256) | Passphrase hardening (100,000 rounds) |
| **Integrity Hash** | `hashlib` & `hmac` (SHA-256) | Message integrity, avalanche effect, constant-time verification |
| **Stego Algorithm** | Spatial Domain LSB (RGB channels) | Embedding 3 bits per pixel into carrier images |

---

## 🚀 Key Features

* **Cyberpunk / Dark Cybersecurity Aesthetic**: High-contrast dark obsidian theme with electric cyan and neon emerald status accents.
* **Sidebar Navigation System**: Switch seamlessly between Dashboard, Encode, Decode, Image Inspector, and Technical Documentation.
* **Live Payload Capacity Meter**: As you type your secret message, a dynamic progress bar shows the exact percentage of the image capacity used, bytes remaining, and warns if capacity is exceeded.
* **Passphrase Entropy & Strength Evaluator**: Live evaluation of password complexity (Length, Uppercase, Lowercase, Digits, Special Characters).
* **Live Image Telemetry & Thumbnails**: Real-time display of dimensions, color mode, pixel counts, and maximum storage capacity.
* **Interactive Security Audit Badges**: During extraction, four live status badges confirm:
  - 🟢 `Header Magic` validated (`STEG` signature)
  - 🟢 `PBKDF2 Key` derived (100k rounds)
  - 🟢 `AES-256 Auth` tag authenticated
  - 🟢 `SHA-256 Match` integrity confirmed
* **One-Click Clipboard & Export**: Easily copy extracted secrets or export them to `.txt` files.
* **Rigorous Input Validation**: Catches empty messages, empty passwords, lossy formats (`.jpg`), invalid passphrases, and file tampering.

---

## 🔒 Cryptographic & Steganographic Architecture

```
ENCODING WORKFLOW:
[ Secret Plaintext ] ─────────────────────────┐
                                              ▼
[ Passphrase ] ──> PBKDF2 (100k rounds) ──> AES-256-GCM  ──> [ Ciphertext + Tag ]
               + Random 16B Salt              ▲                     │
                                              │                     │
[ Plaintext ]  ──> SHA-256 Hash ──────────────┴─────────────────────┤
                                                                    ▼
                                                    [ Assemble Binary Packet ]
                                                    (STEG | Salt | Nonce | SHA256 | Len | Ciphertext)
                                                                    │
                                                                    ▼
[ Carrier Image (PNG/BMP) ] ──────────────────────> [ LSB Bit Substitution (RGB) ]
                                                                    │
                                                                    ▼
                                                        [ Lossless Stego Image ]

DECODING WORKFLOW:
[ Stego Image ] ──> [ Read LSB Bits ] ──> [ Validate Magic 'STEG' ]
                                                      │
                                                      ▼
[ Passphrase ]  ──> PBKDF2 (100k rounds) ──> AES-256-GCM Decrypt
               + Extracted Salt                       │
                                                      ▼
                                              [ Decrypted Text ]
                                                      │
                                                      ▼
                                           Verify Plaintext SHA-256
                                                      │
                                            ┌─────────┴─────────┐
                                            ▼                   ▼
                                     [ PASS: Verified ]  [ FAIL: Tampered ]
```

---

## 📦 Binary Packet Specification

Every secret concealed inside the carrier image is packed into an unambiguous binary structure:

| Offset | Length | Data Type | Field Name | Description |
| :---: | :---: | :---: | :--- | :--- |
| `0x00` | 4 Bytes | Bytes | `MAGIC_HEADER` | Fixed identifier: `b"STEG"` (0x53, 0x54, 0x45, 0x47) |
| `0x04` | 1 Byte | Byte | `VERSION` | Protocol version (`0x01`) |
| `0x05` | 16 Bytes | Bytes | `SALT` | Cryptographically random PBKDF2 salt |
| `0x15` | 12 Bytes | Bytes | `NONCE` | AES-256-GCM 96-bit Initialization Vector |
| `0x21` | 32 Bytes | Bytes | `SHA256_DIGEST` | Raw 256-bit SHA-256 hash of original plaintext |
| `0x41` | 4 Bytes | Big-Endian uint32 | `CIPHERTEXT_LEN` | Exact byte count of the encrypted payload ($N$) |
| `0x45` | $N$ Bytes | Bytes | `CIPHERTEXT` | AES-256 ciphertext + 16-byte appended GCM auth tag |

* **Fixed Header Overhead**: Exactly **69 Bytes** (552 bits).
* **Maximum Theoretical Payload**: Over 4 Gigabytes ($2^{32} - 1$ bytes).

---

## 📁 Project Directory Structure

```
steganography_project/
├── main.py                   # Application entry point & dependency checks
├── gui.py                    # CustomTkinter Dark Theme Graphical User Interface
├── steganography.py          # LSB embedding/extraction, packet packaging, capacity checks
├── encryption.py             # PBKDF2 key derivation & AES-256-GCM authenticated encryption
├── hashing.py                # SHA-256 cryptographic hashing & constant-time verification
├── create_sample_assets.py   # Generates sample carrier demonstration images
├── test_pipeline.py          # Automated test suite (13 comprehensive tests)
├── requirements.txt          # Python dependencies
├── README.md                 # Complete project documentation
├── input_images/             # Carrier demonstration images (PNG, BMP)
│   ├── cyber_carrier_1.png
│   └── cyber_carrier_2.bmp
└── output/                   # Destination folder for generated stego images
    └── test_stego_output.png
```

---

## ⚙️ Installation & Setup

### Prerequisites
- Python 3.8, 3.9, 3.10, 3.11, or 3.12 installed on your system.

### Step 1: Clone or Navigate to Project
```bash
cd "steganography_project"
```

### Step 2: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 3: Launch the Application
You can run the application directly using:
```bash
python main.py
```
*(Or from the parent repository directory: `python run.py`)*

---

## 📖 Usage Guide

### 1. Hiding a Secret Message (Encode)
1. Click **🔒 Encode (Hide)** on the left sidebar.
2. Select a carrier image by clicking **Browse...** or click **Quick Load: Sample PNG**.
3. Observe the dimensions and **Max Usable Capacity** displayed in the telemetry box.
4. Type or paste your secret message in the **Secret Message** text area. Notice the capacity bar update in real-time.
5. Enter a strong password in the **Encryption Passphrase** field.
6. Verify or customize the destination path in the **Save Stego Image As** field.
7. Click **🔒 Encrypt & Hide Message**.
8. A success popup confirms that your message was encrypted with AES-256 and concealed into the image.

### 2. Extracting a Secret Message (Decode)
1. Click **🔓 Decode (Extract)** on the left sidebar.
2. Select your stego image by clicking **Browse...** or click **⚡ Load Last Generated Stego Image**.
3. Enter the exact passphrase used during encoding.
4. Click **🔓 Extract & Decrypt Message**.
5. The four security badges will light up:
   - 🟢 Header Magic: Verified
   - 🟢 PBKDF2 Key: Verified
   - 🟢 AES-256 Auth: Verified
   - 🟢 SHA-256 Match: Verified
6. Your decrypted plaintext appears in the text area. You can click **📋 Copy to Clipboard** or **💾 Save to TXT**.

### 3. Image Capacity Inspector
1. Click **🔍 Image Inspector** on the sidebar.
2. Browse any digital image.
3. The tool calculates:
   - Physical dimensions and aspect ratio
   - Lossless suitability classification
   - Maximum character storage capacity
   - Full SHA-256 file checksum

---

## 🧪 Automated Verification & Testing

CYBERSTEG includes a full suite of automated unit and end-to-end integration tests.

To run the test suite:
```bash
python test_pipeline.py
```

### Test Coverage (13 Tests):
- `test_01`: SHA-256 calculation & constant-time equality check.
- `test_02`: SHA-256 **Avalanche Effect** verification (>80 bit flips on single character change).
- `test_03`: PBKDF2 key derivation consistency (same salt = identical key; different salt = distinct key).
- `test_04`: AES-256-GCM encryption and decryption roundtrip.
- `test_05`: Rejection of decryption with incorrect passphrase.
- `test_06`: Detection of single-bit ciphertext tampering via GCM authentication tag.
- `test_07`: Validation and rejection of empty messages and empty passphrases.
- `test_08`: End-to-end PNG Stego: Encode $\to$ Save $\to$ Extract $\to$ Decrypt $\to$ SHA-256 verification.
- `test_09`: End-to-end BMP Stego: Encode $\to$ Save $\to$ Extract $\to$ Decrypt $\to$ SHA-256 verification.
- `test_10`: Steganography extraction rejection with incorrect password.
- `test_11`: Clean carrier image inspection (reports no hidden message without crashing).
- `test_12`: Image capacity boundary protection (oversized payload correctly blocked).
- `test_13`: Rejection and warning for lossy image formats (`.jpg`).

---

## 🔬 Cybersecurity Principles Explained

### 1. Why is LSB Undetectable to the Human Eye?
In standard 24-bit TrueColor, an RGB pixel is composed of three 8-bit values ($0$ to $255$). Changing the least significant bit (bit 0) alters the channel intensity by at most $1/256 \approx 0.39\%$. The human eye cannot discern this difference under normal viewing conditions.

$$\text{Channel}_{\text{new}} = (\text{Channel}_{\text{old}} \ \& \ \sim 1) \ \mid \ \text{SecretBit}$$

### 2. Why is Lossless (PNG/BMP) Required?
JPEG uses lossy Discrete Cosine Transform (DCT) compression and quantization tables. It rounds off high-frequency coefficients, changing pixel values slightly (e.g. from 182 to 180). This completely destroys the least significant bits. Lossless formats (PNG with DEFLATE, BMP with raw raster) preserve every pixel bit-for-bit.

### 3. Why AES-256-GCM Over AES-CBC?
AES-CBC provides confidentiality, but does not inherently provide authenticity—it is susceptible to bit-flipping attacks unless paired with an HMAC. AES-GCM is an AEAD (Authenticated Encryption with Associated Data) mode that computes a 128-bit GHASH authentication tag. Any tampering with the ciphertext causes authentication failure immediately upon decryption.

### 4. Why PBKDF2 With Random Salt?
Human passwords often lack high entropy. If two users use the password `"Secret123"`, an attacker with a precomputed rainbow table could crack both instantly. A 16-byte random salt ensures that every encryption derives a globally unique key even for identical passwords. 100,000 rounds of HMAC-SHA256 dramatically increases the computation cost for brute-force attacks.

### 5. Why SHA-256 Message Integrity?
SHA-256 satisfies pre-image resistance and strong collision resistance. By embedding the raw SHA-256 hash of the original plaintext inside the encrypted packet, the system independently verifies that the recovered message is 100% bit-for-bit identical to what was entered by the sender.

---

## 📜 License
Developed as an academic and engineering cybersecurity project for B.Tech demonstrations. Licensed under the MIT License.
