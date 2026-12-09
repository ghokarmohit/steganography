"""
=============================================================================
Module: main.py
Project: Image Steganography Cybersecurity System
Description: Main entry point for the Steganography Desktop Application.
             Verifies dependencies, initializes sample carrier assets,
             and starts the CustomTkinter GUI.
=============================================================================
"""

import os
import sys

# Ensure steganography_project directory is on sys.path
PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
if PROJECT_DIR not in sys.path:
    sys.path.insert(0, PROJECT_DIR)


def print_banner():
    """Prints a cybersecurity startup banner to the console."""
    banner = r"""
  ____ _   _ ____  _____ ____  ____ _____ _____ ____ 
 / ___| \ | | __ )| ____|  _ \/ ___|_   _| ____/ ___|
| |   | | | |  _ \|  _| | |_) \___ \ | | |  _|| |  _ 
| |___| |_| | |_) | |___|  _ < ___) || | | |__| |_| |
 \____|\___/|____/|_____|_| \_\____/ |_| |_____\____|
    AES-256-GCM + PBKDF2 + SHA-256 + LSB Steganography
    --------------------------------------------------
    [+] Security Mode   : 100% Offline / Local Only
    [+] Key Derivation  : PBKDF2-HMAC-SHA256 (100k rounds)
    [+] Cipher          : AES-256-GCM (AEAD Authenticated)
    [+] Integrity Check : SHA-256 Plaintext Digest
    [+] Stego Algorithm : Least Significant Bit (LSB) TrueColor
    """
    print(banner)


def verify_environment():
    """Verifies that Python and required libraries are properly installed."""
    if sys.version_info < (3, 8):
        print(f"[-] Error: Python 3.8 or higher is required. Current version: {sys.version}")
        sys.exit(1)

    missing = []
    try:
        import customtkinter
    except ImportError:
        missing.append("customtkinter")

    try:
        import PIL
    except ImportError:
        missing.append("pillow")

    try:
        import cryptography
    except ImportError:
        missing.append("cryptography")

    if missing:
        print(f"[-] Missing required packages: {', '.join(missing)}")
        print(f"[!] Please install them by running: pip install -r requirements.txt")
        sys.exit(1)

    print("[+] Core Cryptographic and GUI Dependencies Verified.")


def initialize_directories_and_samples():
    """Ensures input_images and output directories exist and sample images are ready."""
    input_dir = os.path.join(PROJECT_DIR, "input_images")
    output_dir = os.path.join(PROJECT_DIR, "output")
    os.makedirs(input_dir, exist_ok=True)
    os.makedirs(output_dir, exist_ok=True)

    sample_png = os.path.join(input_dir, "cyber_carrier_1.png")
    sample_bmp = os.path.join(input_dir, "cyber_carrier_2.bmp")

    if not os.path.exists(sample_png) or not os.path.exists(sample_bmp):
        print("[*] Generating demonstration carrier images in input_images/...")
        try:
            from create_sample_assets import generate_carrier_png, generate_carrier_bmp
            if not os.path.exists(sample_png):
                generate_carrier_png(sample_png, 800, 600)
            if not os.path.exists(sample_bmp):
                generate_carrier_bmp(sample_bmp, 640, 480)
            print("[+] Sample carrier images successfully initialized.")
        except Exception as e:
            print(f"[!] Warning: Could not auto-generate sample images: {e}")


def main():
    """Main launcher."""
    print_banner()
    verify_environment()
    initialize_directories_and_samples()

    print("[*] Launching CYBERSTEG Graphical User Interface...")
    try:
        from gui import StegoApp
        app = StegoApp()
        app.mainloop()
        print("[+] Application closed cleanly.")
    except Exception as e:
        print(f"[-] Fatal error during application execution: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
