"""
=============================================================================
Script: create_sample_assets.py
Description: Generates sample carrier images (PNG and BMP) with cybersecurity
patterns for testing and demonstration purposes.
=============================================================================
"""

import os
import math
from PIL import Image, ImageDraw


def generate_carrier_png(output_path: str, width: int = 800, height: int = 600):
    """Creates a dark cybersecurity-themed carrier image with circuit grids."""
    img = Image.new("RGB", (width, height), color=(10, 15, 26))
    draw = ImageDraw.Draw(img)

    # Draw ambient cyber gradient
    for y in range(height):
        ratio = y / height
        r = int(10 + 20 * ratio)
        g = int(18 + 45 * ratio)
        b = int(32 + 70 * ratio)
        draw.line([(0, y), (width, y)], fill=(r, g, b))

    # Draw grid lines
    grid_size = 40
    grid_color = (20, 45, 75)
    for x in range(0, width, grid_size):
        draw.line([(x, 0), (x, height)], fill=grid_color, width=1)
    for y in range(0, height, grid_size):
        draw.line([(0, y), (width, y)], fill=grid_color, width=1)

    # Draw decorative cyber circles and nodes
    center_x, center_y = width // 2, height // 2
    accent_cyan = (0, 229, 255)
    accent_emerald = (0, 245, 160)

    # Concentric target circles
    for radius in [180, 140, 100, 60]:
        bbox = [center_x - radius, center_y - radius, center_x + radius, center_y + radius]
        draw.arc(bbox, start=0, end=360, fill=(35, 70, 110), width=2)

    # Circuit traces radiating outward
    for angle_deg in range(0, 360, 45):
        rad = math.radians(angle_deg)
        x1 = int(center_x + 190 * math.cos(rad))
        y1 = int(center_y + 190 * math.sin(rad))
        x2 = int(center_x + 280 * math.cos(rad))
        y2 = int(center_y + 280 * math.sin(rad))
        draw.line([(x1, y1), (x2, y2)], fill=accent_cyan, width=2)
        draw.ellipse([x2 - 4, y2 - 4, x2 + 4, y2 + 4], fill=accent_emerald)

    # Center core emblem
    draw.ellipse([center_x - 30, center_y - 30, center_x + 30, center_y + 30], fill=(14, 28, 48), outline=accent_cyan, width=2)

    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    img.save(output_path, format="PNG")
    print(f"[+] Created PNG Carrier: {output_path} ({width}x{height})")


def generate_carrier_bmp(output_path: str, width: int = 640, height: int = 480):
    """Creates a sample BMP carrier image with geometric cybersecurity patterns."""
    img = Image.new("RGB", (width, height), color=(14, 18, 30))
    draw = ImageDraw.Draw(img)

    # Hexagonal / isometric grid effect
    for y in range(0, height, 30):
        for x in range(0, width, 30):
            val = (x * 7 + y * 13) % 40
            r = 15 + val
            g = 25 + val * 2
            b = 45 + val * 3
            draw.rectangle([x, y, x + 28, y + 28], fill=(r, g, b), outline=(30, 50, 80))

    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    img.save(output_path, format="BMP")
    print(f"[+] Created BMP Carrier: {output_path} ({width}x{height})")


if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.abspath(__file__))
    input_dir = os.path.join(base_dir, "input_images")
    generate_carrier_png(os.path.join(input_dir, "cyber_carrier_1.png"), 800, 600)
    generate_carrier_bmp(os.path.join(input_dir, "cyber_carrier_2.bmp"), 640, 480)
    print("Sample carrier images ready.")
