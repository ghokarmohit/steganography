"""
=============================================================================
Module: gui.py
Project: Image Steganography Cybersecurity System
Description: Clean, high-legibility CustomTkinter Modern Dark GUI.
             Engineered without unsupported emojis for flawless text rendering
             on Windows Tkinter / GDI font engines.
=============================================================================
"""

import os
import time
from typing import Optional

import customtkinter as ctk
from PIL import Image
from tkinter import filedialog, messagebox

from hashing import compute_file_sha256
from encryption import (
    PBKDF2_ITERATIONS,
    EmptyMessageError,
    EmptyPasswordError,
    IncorrectPasswordOrCorruptedError,
    IntegrityCheckFailedError,
)
from steganography import (
    hide_message,
    extract_message,
    get_image_info,
    format_bytes,
    InsufficientCapacityError,
    UnsupportedFormatError,
    NoHiddenMessageError,
    CorruptedStegoDataError,
)

# ---------------------------------------------------------------------------
# Clean Cybersecurity Theme Palette (Glitch-free, High Contrast)
# ---------------------------------------------------------------------------
COLOR_BG = "#0B0F19"             # Window Background
COLOR_SIDEBAR = "#111827"        # Dark Sidebar
COLOR_CARD = "#1C2538"           # Elevated Card Background
COLOR_CARD_ALT = "#24314A"       # Accent Card / Pill
COLOR_INNER = "#0E1422"          # Input / Inner Wells
COLOR_BORDER = "#2B3A55"         # Accent Border

COLOR_TEXT_WHITE = "#FFFFFF"     # 100% Crisp White for main headers
COLOR_TEXT_LIGHT = "#E2E8F0"     # High-legibility light slate
COLOR_TEXT_MUTED = "#94A3B8"     # Secondary labels

COLOR_CYAN = "#00D2FF"           # Cyber Cyan Accent
COLOR_CYAN_HOVER = "#00B4D8"
COLOR_GREEN = "#10B981"          # Success Emerald
COLOR_GREEN_HOVER = "#059669"
COLOR_DANGER = "#EF4444"         # Error Crimson
COLOR_WARNING = "#F59E0B"        # Warning Amber


class StegoApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Window Settings
        self.title("CYBERSTEG - AES-256 & LSB Image Steganography System")
        self.geometry("1200x800")
        self.minsize(1020, 680)

        ctk.set_appearance_mode("Dark")
        ctk.set_default_color_theme("blue")
        self.configure(fg_color=COLOR_BG)

        # Paths
        self.base_dir = os.path.dirname(os.path.abspath(__file__))
        self.input_dir = os.path.join(self.base_dir, "input_images")
        self.output_dir = os.path.join(self.base_dir, "output")
        os.makedirs(self.input_dir, exist_ok=True)
        os.makedirs(self.output_dir, exist_ok=True)

        # State
        self.encode_image_path: Optional[str] = None
        self.decode_image_path: Optional[str] = None
        self.last_stego_path: Optional[str] = None

        # Build Layout
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        self._build_sidebar()
        self._build_main_views()

        # Start on Dashboard
        self.show_view("dashboard")

    # -----------------------------------------------------------------------
    # Sidebar
    # -----------------------------------------------------------------------
    def _build_sidebar(self):
        self.sidebar_frame = ctk.CTkFrame(
            self,
            width=240,
            corner_radius=0,
            border_width=0,
            fg_color=COLOR_SIDEBAR,
        )
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(7, weight=1)

        # Logo / Brand Header
        header_f = ctk.CTkFrame(self.sidebar_frame, fg_color="transparent", border_width=0)
        header_f.grid(row=0, column=0, padx=20, pady=(22, 16), sticky="ew")

        ctk.CTkLabel(
            header_f,
            text="CYBERSTEG",
            font=("Segoe UI", 22, "bold"),
            text_color=COLOR_CYAN,
        ).pack(anchor="w")

        ctk.CTkLabel(
            header_f,
            text="AES-256 & LSB Security Engine",
            font=("Segoe UI", 12),
            text_color=COLOR_TEXT_LIGHT,
        ).pack(anchor="w", pady=(2, 6))

        tag = ctk.CTkLabel(
            header_f,
            text="LOCAL / OFFLINE SYSTEM",
            font=("Segoe UI", 10, "bold"),
            text_color=COLOR_GREEN,
            fg_color="#064E3B",
            corner_radius=4,
            padx=8,
            pady=3,
        )
        tag.pack(anchor="w")

        # Divider
        div = ctk.CTkFrame(self.sidebar_frame, height=1, fg_color=COLOR_CARD_ALT, border_width=0)
        div.grid(row=1, column=0, sticky="ew", padx=16, pady=(0, 14))

        # Nav Buttons (Pure text, NO emojis to ensure 100% clean rendering)
        self.nav_buttons = {}
        nav_items = [
            ("dashboard", "Dashboard", self._nav_dashboard),
            ("encode", "Encode (Hide)", self._nav_encode),
            ("decode", "Decode (Extract)", self._nav_decode),
            ("inspector", "Image Inspector", self._nav_inspector),
            ("about", "About & Docs", self._nav_about),
        ]

        for idx, (key, label, cmd) in enumerate(nav_items, start=2):
            btn = ctk.CTkButton(
                self.sidebar_frame,
                text=f"  {label}",
                anchor="w",
                font=("Segoe UI", 13, "bold"),
                fg_color="transparent",
                text_color=COLOR_TEXT_LIGHT,
                hover_color=COLOR_CARD,
                height=42,
                corner_radius=6,
                border_width=0,
                command=cmd,
            )
            btn.grid(row=idx, column=0, padx=14, pady=3, sticky="ew")
            self.nav_buttons[key] = btn

        # Bottom Security Card
        sec_box = ctk.CTkFrame(
            self.sidebar_frame,
            fg_color=COLOR_CARD,
            border_width=0,
            corner_radius=8,
        )
        sec_box.grid(row=8, column=0, padx=14, pady=20, sticky="ew")

        ctk.CTkLabel(
            sec_box,
            text="CRYPTOGRAPHIC PROTOCOL",
            font=("Segoe UI", 10, "bold"),
            text_color=COLOR_CYAN,
        ).pack(anchor="w", padx=12, pady=(10, 2))

        sec_text = (
            "Cipher: AES-256-GCM\n"
            "KDF: PBKDF2 (100k rounds)\n"
            "Digest: SHA-256 Integrity\n"
            "Stego: LSB RGB TrueColor"
        )
        ctk.CTkLabel(
            sec_box,
            text=sec_text,
            font=("Segoe UI", 11),
            text_color=COLOR_TEXT_LIGHT,
            justify="left",
        ).pack(anchor="w", padx=12, pady=(0, 10))

    # -----------------------------------------------------------------------
    # View Router
    # -----------------------------------------------------------------------
    def _build_main_views(self):
        self.main_container = ctk.CTkFrame(self, fg_color=COLOR_BG, corner_radius=0, border_width=0)
        self.main_container.grid(row=0, column=1, sticky="nsew")
        self.main_container.grid_rowconfigure(0, weight=1)
        self.main_container.grid_columnconfigure(0, weight=1)

        self.views = {
            "dashboard": self._create_dashboard_view(),
            "encode": self._create_encode_view(),
            "decode": self._create_decode_view(),
            "inspector": self._create_inspector_view(),
            "about": self._create_about_view(),
        }

    def show_view(self, view_name: str):
        for key, btn in self.nav_buttons.items():
            if key == view_name:
                btn.configure(
                    fg_color=COLOR_CARD_ALT,
                    text_color=COLOR_CYAN,
                )
            else:
                btn.configure(
                    fg_color="transparent",
                    text_color=COLOR_TEXT_LIGHT,
                )

        for name, frame in self.views.items():
            frame.grid_forget()

        if view_name in self.views:
            self.views[view_name].grid(row=0, column=0, sticky="nsew", padx=20, pady=16)

    def _nav_dashboard(self): self.show_view("dashboard")
    def _nav_encode(self): self.show_view("encode")
    def _nav_decode(self): self.show_view("decode")
    def _nav_inspector(self): self.show_view("inspector")
    def _nav_about(self): self.show_view("about")

    # =======================================================================
    # VIEW 1: DASHBOARD
    # =======================================================================
    def _create_dashboard_view(self) -> ctk.CTkFrame:
        view = ctk.CTkScrollableFrame(self.main_container, fg_color="transparent", border_width=0)
        view.grid_columnconfigure(0, weight=1)

        # Hero Banner
        hero = ctk.CTkFrame(view, fg_color=COLOR_CARD, corner_radius=10, border_width=0)
        hero.grid(row=0, column=0, sticky="ew", pady=(0, 16))

        ctk.CTkLabel(
            hero,
            text="Cybersecurity Steganography Suite",
            font=("Segoe UI", 22, "bold"),
            text_color=COLOR_TEXT_WHITE,
        ).pack(anchor="w", padx=20, pady=(18, 4))

        ctk.CTkLabel(
            hero,
            text="Multi-layered Defense-in-Depth: AES-256-GCM authenticated encryption paired with "
                 "Least Significant Bit (LSB) image concealment. Provides cryptographic confidentiality and steganographic deniability.",
            font=("Segoe UI", 12),
            text_color=COLOR_TEXT_LIGHT,
            wraplength=880,
            justify="left",
        ).pack(anchor="w", padx=20, pady=(0, 18))

        # Action Cards Row
        action_f = ctk.CTkFrame(view, fg_color="transparent", border_width=0)
        action_f.grid(row=1, column=0, sticky="ew", pady=(0, 16))
        action_f.grid_columnconfigure((0, 1), weight=1, uniform="act")

        # Encode Card
        c1 = ctk.CTkFrame(action_f, fg_color=COLOR_CARD, corner_radius=10, border_width=0)
        c1.grid(row=0, column=0, padx=(0, 8), sticky="nsew")

        ctk.CTkLabel(
            c1,
            text="Encode / Hide Message",
            font=("Segoe UI", 16, "bold"),
            text_color=COLOR_CYAN,
        ).pack(anchor="w", padx=18, pady=(16, 6))

        txt1 = (
            "- Select any lossless PNG or BMP carrier image\n"
            "- Live payload capacity gauge updates as you type\n"
            "- Passphrase hardened via PBKDF2 (100,000 rounds)\n"
            "- AES-256-GCM encryption + SHA-256 integrity hash\n"
            "- Conceal ciphertext into image pixels using LSB"
        )
        ctk.CTkLabel(
            c1,
            text=txt1,
            font=("Segoe UI", 12),
            text_color=COLOR_TEXT_LIGHT,
            justify="left",
        ).pack(anchor="w", padx=18, pady=(0, 14))

        btn_enc = ctk.CTkButton(
            c1,
            text="Open Encode Module ->",
            height=38,
            font=("Segoe UI", 13, "bold"),
            fg_color=COLOR_CYAN,
            text_color="#000000",
            hover_color=COLOR_CYAN_HOVER,
            corner_radius=6,
            border_width=0,
            command=self._nav_encode,
        )
        btn_enc.pack(fill="x", padx=18, pady=(0, 18))

        # Decode Card
        c2 = ctk.CTkFrame(action_f, fg_color=COLOR_CARD, corner_radius=10, border_width=0)
        c2.grid(row=0, column=1, padx=(8, 0), sticky="nsew")

        ctk.CTkLabel(
            c2,
            text="Decode / Extract Message",
            font=("Segoe UI", 16, "bold"),
            text_color=COLOR_GREEN,
        ).pack(anchor="w", padx=18, pady=(16, 6))

        txt2 = (
            "- Select stego image or load recent stego output\n"
            "- Automatic LSB header signature verification\n"
            "- PBKDF2 key derivation and AES-256-GCM decryption\n"
            "- End-to-end SHA-256 plaintext integrity validation\n"
            "- One-click clipboard copy and TXT export"
        )
        ctk.CTkLabel(
            c2,
            text=txt2,
            font=("Segoe UI", 12),
            text_color=COLOR_TEXT_LIGHT,
            justify="left",
        ).pack(anchor="w", padx=18, pady=(0, 14))

        btn_dec = ctk.CTkButton(
            c2,
            text="Open Decode Module ->",
            height=38,
            font=("Segoe UI", 13, "bold"),
            fg_color=COLOR_GREEN,
            text_color="#000000",
            hover_color=COLOR_GREEN_HOVER,
            corner_radius=6,
            border_width=0,
            command=self._nav_decode,
        )
        btn_dec.pack(fill="x", padx=18, pady=(0, 18))

        # Pipeline Architecture
        pipe = ctk.CTkFrame(view, fg_color=COLOR_CARD, corner_radius=10, border_width=0)
        pipe.grid(row=2, column=0, sticky="ew", pady=(0, 16))

        ctk.CTkLabel(
            pipe,
            text="Security Pipeline & Cryptographic Flow",
            font=("Segoe UI", 16, "bold"),
            text_color=COLOR_TEXT_WHITE,
        ).pack(anchor="w", padx=18, pady=(16, 10))

        steps = [
            ("Step 1: Input", "Secret message and passphrase entered by user.", COLOR_CYAN),
            ("Step 2: PBKDF2", "100,000 rounds HMAC-SHA256 with 16B salt derives 256-bit key.", "#A78BFA"),
            ("Step 3: AES-256-GCM", "Plaintext encrypted into ciphertext with 16B authentication tag.", "#38BDF8"),
            ("Step 4: SHA-256 Hash", "Plaintext hash computed and stored in packet for tamper audit.", COLOR_GREEN),
            ("Step 5: Packet Assembly", "Packet: [STEG | Salt | Nonce | SHA256 | Length | Ciphertext].", COLOR_WARNING),
            ("Step 6: LSB Embedding", "Bits embedded into least significant bit of RGB channels.", "#F472B6"),
        ]

        for title, desc, col in steps:
            row_f = ctk.CTkFrame(pipe, fg_color=COLOR_INNER, corner_radius=6, border_width=0)
            row_f.pack(fill="x", padx=18, pady=4)

            ctk.CTkLabel(
                row_f,
                text=title,
                font=("Segoe UI", 12, "bold"),
                text_color=col,
                width=180,
                anchor="w",
            ).pack(side="left", padx=14, pady=8)

            ctk.CTkLabel(
                row_f,
                text=f"-  {desc}",
                font=("Segoe UI", 12),
                text_color=COLOR_TEXT_LIGHT,
                anchor="w",
            ).pack(side="left", padx=4, pady=8)

        ctk.CTkLabel(pipe, text="", height=4).pack()
        return view

    # =======================================================================
    # VIEW 2: ENCODE (HIDE)
    # =======================================================================
    def _create_encode_view(self) -> ctk.CTkFrame:
        view = ctk.CTkScrollableFrame(self.main_container, fg_color="transparent", border_width=0)
        view.grid_columnconfigure(0, weight=1)

        # Title
        t_box = ctk.CTkFrame(view, fg_color="transparent", border_width=0)
        t_box.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        ctk.CTkLabel(
            t_box,
            text="Encode & Conceal Secret Message",
            font=("Segoe UI", 22, "bold"),
            text_color=COLOR_TEXT_WHITE,
        ).pack(anchor="w")
        ctk.CTkLabel(
            t_box,
            text="Encrypt secret data using AES-256-GCM and conceal it into carrier image pixels via LSB.",
            font=("Segoe UI", 12),
            text_color=COLOR_TEXT_LIGHT,
        ).pack(anchor="w")

        # 1. Carrier Image Card
        c1 = ctk.CTkFrame(view, fg_color=COLOR_CARD, corner_radius=10, border_width=0)
        c1.grid(row=1, column=0, sticky="ew", pady=(0, 14))
        c1.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            c1,
            text="1. Select Carrier Image (Lossless PNG or BMP)",
            font=("Segoe UI", 15, "bold"),
            text_color=COLOR_CYAN,
        ).grid(row=0, column=0, columnspan=3, sticky="w", padx=18, pady=(16, 8))

        self.enc_img_path_var = ctk.StringVar()
        self.enc_img_entry = ctk.CTkEntry(
            c1,
            textvariable=self.enc_img_path_var,
            placeholder_text="Select or load carrier image...",
            font=("Segoe UI", 12),
            text_color=COLOR_TEXT_WHITE,
            fg_color=COLOR_INNER,
            border_width=0,
            height=36,
        )
        self.enc_img_entry.grid(row=1, column=0, columnspan=2, sticky="ew", padx=(18, 8), pady=(0, 8))

        btn_browse_enc = ctk.CTkButton(
            c1,
            text="Browse Image...",
            width=120,
            height=36,
            font=("Segoe UI", 12, "bold"),
            command=self._browse_encode_image,
            fg_color=COLOR_CARD_ALT,
            text_color=COLOR_TEXT_WHITE,
            corner_radius=6,
            border_width=0,
        )
        btn_browse_enc.grid(row=1, column=2, padx=(0, 18), pady=(0, 8))

        # Quick sample load buttons
        q_row = ctk.CTkFrame(c1, fg_color="transparent", border_width=0)
        q_row.grid(row=2, column=0, columnspan=3, sticky="w", padx=18, pady=(0, 10))

        ctk.CTkLabel(
            q_row,
            text="Quick Load Samples:",
            font=("Segoe UI", 11, "bold"),
            text_color=COLOR_TEXT_MUTED,
        ).pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            q_row,
            text="Sample PNG (800x600)",
            height=26,
            font=("Segoe UI", 11),
            fg_color=COLOR_CARD_ALT,
            text_color=COLOR_TEXT_LIGHT,
            corner_radius=4,
            border_width=0,
            command=lambda: self._load_sample_encode("cyber_carrier_1.png"),
        ).pack(side="left", padx=4)

        ctk.CTkButton(
            q_row,
            text="Sample BMP (640x480)",
            height=26,
            font=("Segoe UI", 11),
            fg_color=COLOR_CARD_ALT,
            text_color=COLOR_TEXT_LIGHT,
            corner_radius=4,
            border_width=0,
            command=lambda: self._load_sample_encode("cyber_carrier_2.bmp"),
        ).pack(side="left", padx=4)

        # Image Telemetry Box (Preview + 4 Clean Metric Pills)
        telem_box = ctk.CTkFrame(c1, fg_color=COLOR_INNER, corner_radius=8, border_width=0)
        telem_box.grid(row=3, column=0, columnspan=3, sticky="ew", padx=18, pady=(0, 12))
        telem_box.grid_columnconfigure(1, weight=1)

        self.enc_preview_label = ctk.CTkLabel(
            telem_box,
            text="[No Image Selected]",
            width=140,
            height=100,
            fg_color="#080C14",
            corner_radius=6,
            font=("Segoe UI", 11),
            text_color=COLOR_TEXT_MUTED,
        )
        self.enc_preview_label.grid(row=0, column=0, padx=14, pady=14)

        metrics_f = ctk.CTkFrame(telem_box, fg_color="transparent", border_width=0)
        metrics_f.grid(row=0, column=1, sticky="nsew", padx=(0, 14), pady=14)
        metrics_f.grid_columnconfigure((0, 1), weight=1)

        self.enc_stat_dim = self._create_stat_pill(metrics_f, "Dimensions", "Not Loaded", 0, 0)
        self.enc_stat_pix = self._create_stat_pill(metrics_f, "Total Pixels", "Not Loaded", 0, 1)
        self.enc_stat_cap = self._create_stat_pill(metrics_f, "Usable Capacity", "Not Loaded", 1, 0)
        self.enc_stat_fmt = self._create_stat_pill(metrics_f, "Format / Mode", "Not Loaded", 1, 1)

        # Capacity Progress Bar
        self.enc_capacity_bar = ctk.CTkProgressBar(
            c1,
            height=12,
            fg_color=COLOR_INNER,
            progress_color=COLOR_CYAN,
            corner_radius=6,
        )
        self.enc_capacity_bar.set(0.0)
        self.enc_capacity_bar.grid(row=4, column=0, columnspan=3, sticky="ew", padx=18, pady=(0, 4))

        self.enc_capacity_label = ctk.CTkLabel(
            c1,
            text="Capacity Gauge: 0.0% used (0 B / 0 B)",
            font=("Segoe UI", 11, "bold"),
            text_color=COLOR_TEXT_LIGHT,
        )
        self.enc_capacity_label.grid(row=5, column=0, columnspan=3, sticky="w", padx=18, pady=(0, 14))

        # 2. Secret Message Card
        c2 = ctk.CTkFrame(view, fg_color=COLOR_CARD, corner_radius=10, border_width=0)
        c2.grid(row=2, column=0, sticky="ew", pady=(0, 14))
        c2.grid_columnconfigure(0, weight=1)

        m_head = ctk.CTkFrame(c2, fg_color="transparent", border_width=0)
        m_head.grid(row=0, column=0, sticky="ew", padx=18, pady=(14, 6))

        ctk.CTkLabel(
            m_head,
            text="2. Secret Message to Encrypt & Conceal",
            font=("Segoe UI", 15, "bold"),
            text_color=COLOR_CYAN,
        ).pack(side="left")

        self.enc_char_count_label = ctk.CTkLabel(
            m_head,
            text="Characters: 0 | UTF-8 Bytes: 0",
            font=("Consolas", 11, "bold"),
            text_color=COLOR_TEXT_LIGHT,
        )
        self.enc_char_count_label.pack(side="right")

        self.enc_msg_textbox = ctk.CTkTextbox(
            c2,
            height=110,
            fg_color=COLOR_INNER,
            border_width=0,
            font=("Consolas", 12),
            text_color=COLOR_TEXT_WHITE,
            wrap="word",
        )
        self.enc_msg_textbox.grid(row=1, column=0, sticky="ew", padx=18, pady=(0, 14))
        self.enc_msg_textbox.bind("<KeyRelease>", self._on_message_change)

        # 3. Security Passphrase Card
        c3 = ctk.CTkFrame(view, fg_color=COLOR_CARD, corner_radius=10, border_width=0)
        c3.grid(row=3, column=0, sticky="ew", pady=(0, 14))
        c3.grid_columnconfigure(0, weight=1)

        p_head = ctk.CTkFrame(c3, fg_color="transparent", border_width=0)
        p_head.grid(row=0, column=0, sticky="ew", padx=18, pady=(14, 6))

        ctk.CTkLabel(
            p_head,
            text="3. Encryption Passphrase (PBKDF2-HMAC-SHA256)",
            font=("Segoe UI", 15, "bold"),
            text_color=COLOR_CYAN,
        ).pack(side="left")

        self.pass_strength_badge = ctk.CTkLabel(
            p_head,
            text="Strength: Empty",
            font=("Segoe UI", 11, "bold"),
            text_color=COLOR_TEXT_MUTED,
            fg_color=COLOR_INNER,
            corner_radius=4,
            padx=8,
            pady=2,
        )
        self.pass_strength_badge.pack(side="right")

        pass_row = ctk.CTkFrame(c3, fg_color="transparent", border_width=0)
        pass_row.grid(row=1, column=0, sticky="ew", padx=18, pady=(0, 10))
        pass_row.grid_columnconfigure(0, weight=1)

        self.enc_pass_var = ctk.StringVar()
        self.enc_pass_var.trace_add("write", self._on_password_change)
        self.enc_pass_entry = ctk.CTkEntry(
            pass_row,
            textvariable=self.enc_pass_var,
            show="*",
            placeholder_text="Enter strong passphrase for key derivation...",
            font=("Segoe UI", 13),
            text_color=COLOR_TEXT_WHITE,
            fg_color=COLOR_INNER,
            border_width=0,
            height=38,
        )
        self.enc_pass_entry.grid(row=0, column=0, sticky="ew", padx=(0, 8))

        self.enc_show_pass_btn = ctk.CTkButton(
            pass_row,
            text="Show",
            width=70,
            height=38,
            font=("Segoe UI", 12, "bold"),
            fg_color=COLOR_CARD_ALT,
            text_color=COLOR_TEXT_WHITE,
            corner_radius=6,
            border_width=0,
            command=self._toggle_encode_password_visibility,
        )
        self.enc_show_pass_btn.grid(row=0, column=1)

        # Output Destination
        out_row = ctk.CTkFrame(c3, fg_color="transparent", border_width=0)
        out_row.grid(row=2, column=0, sticky="ew", padx=18, pady=(0, 14))
        out_row.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            out_row,
            text="Save Stego Output:",
            font=("Segoe UI", 12, "bold"),
            text_color=COLOR_TEXT_LIGHT,
        ).grid(row=0, column=0, sticky="w", padx=(0, 8))

        self.enc_out_path_var = ctk.StringVar()
        def_out = os.path.join(self.output_dir, f"stego_{int(time.time())}.png")
        self.enc_out_path_var.set(def_out)

        self.enc_out_entry = ctk.CTkEntry(
            out_row,
            textvariable=self.enc_out_path_var,
            font=("Consolas", 11),
            text_color=COLOR_TEXT_WHITE,
            fg_color=COLOR_INNER,
            border_width=0,
            height=34,
        )
        self.enc_out_entry.grid(row=0, column=1, sticky="ew", padx=(0, 8))

        ctk.CTkButton(
            out_row,
            text="Change Path...",
            width=100,
            height=34,
            font=("Segoe UI", 11),
            command=self._browse_encode_output,
            fg_color=COLOR_CARD_ALT,
            text_color=COLOR_TEXT_WHITE,
            corner_radius=6,
            border_width=0,
        ).grid(row=0, column=2)

        # Action Buttons
        act_box = ctk.CTkFrame(view, fg_color="transparent", border_width=0)
        act_box.grid(row=4, column=0, sticky="ew", pady=(0, 14))
        act_box.grid_columnconfigure(1, weight=1)

        ctk.CTkButton(
            act_box,
            text="Clear All",
            width=110,
            height=44,
            font=("Segoe UI", 13),
            fg_color="#334155",
            hover_color="#475569",
            text_color=COLOR_TEXT_WHITE,
            corner_radius=6,
            border_width=0,
            command=self._clear_encode_fields,
        ).grid(row=0, column=0, padx=(0, 10))

        self.btn_execute_encode = ctk.CTkButton(
            act_box,
            text="Encrypt & Hide Message Now",
            height=44,
            font=("Segoe UI", 14, "bold"),
            fg_color=COLOR_CYAN,
            text_color="#000000",
            hover_color=COLOR_CYAN_HOVER,
            corner_radius=6,
            border_width=0,
            command=self._execute_encode,
        )
        self.btn_execute_encode.grid(row=0, column=1, sticky="ew")

        # Status Alert Box
        self.enc_status_card = ctk.CTkFrame(view, fg_color=COLOR_CARD, corner_radius=8, border_width=0)
        self.enc_status_card.grid(row=5, column=0, sticky="ew", pady=(0, 20))

        self.enc_status_title = ctk.CTkLabel(
            self.enc_status_card,
            text="Status: Ready",
            font=("Segoe UI", 13, "bold"),
            text_color=COLOR_TEXT_LIGHT,
        )
        self.enc_status_title.pack(anchor="w", padx=18, pady=(12, 4))

        self.enc_status_detail = ctk.CTkLabel(
            self.enc_status_card,
            text="Select an image, enter a secret message, and provide a passphrase to proceed.",
            font=("Segoe UI", 12),
            text_color=COLOR_TEXT_LIGHT,
            justify="left",
            wraplength=880,
        )
        self.enc_status_detail.pack(anchor="w", padx=18, pady=(0, 12))

        return view

    # =======================================================================
    # VIEW 3: DECODE (EXTRACT)
    # =======================================================================
    def _create_decode_view(self) -> ctk.CTkFrame:
        view = ctk.CTkScrollableFrame(self.main_container, fg_color="transparent", border_width=0)
        view.grid_columnconfigure(0, weight=1)

        # Title
        t_box = ctk.CTkFrame(view, fg_color="transparent", border_width=0)
        t_box.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        ctk.CTkLabel(
            t_box,
            text="Extract & Decrypt Secret Message",
            font=("Segoe UI", 22, "bold"),
            text_color=COLOR_TEXT_WHITE,
        ).pack(anchor="w")
        ctk.CTkLabel(
            t_box,
            text="Extract the LSB payload, authenticate the AES-256-GCM tag, and verify the SHA-256 integrity.",
            font=("Segoe UI", 12),
            text_color=COLOR_TEXT_LIGHT,
        ).pack(anchor="w")

        # 1. Stego Image Selection
        c1 = ctk.CTkFrame(view, fg_color=COLOR_CARD, corner_radius=10, border_width=0)
        c1.grid(row=1, column=0, sticky="ew", pady=(0, 14))
        c1.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            c1,
            text="1. Select Stego Image",
            font=("Segoe UI", 15, "bold"),
            text_color=COLOR_GREEN,
        ).grid(row=0, column=0, columnspan=3, sticky="w", padx=18, pady=(16, 8))

        self.dec_img_path_var = ctk.StringVar()
        self.dec_img_entry = ctk.CTkEntry(
            c1,
            textvariable=self.dec_img_path_var,
            placeholder_text="Path to stego image to extract...",
            font=("Segoe UI", 12),
            text_color=COLOR_TEXT_WHITE,
            fg_color=COLOR_INNER,
            border_width=0,
            height=36,
        )
        self.dec_img_entry.grid(row=1, column=0, columnspan=2, sticky="ew", padx=(18, 8), pady=(0, 8))

        btn_browse_dec = ctk.CTkButton(
            c1,
            text="Browse Stego...",
            width=120,
            height=36,
            font=("Segoe UI", 12, "bold"),
            command=self._browse_decode_image,
            fg_color=COLOR_CARD_ALT,
            text_color=COLOR_TEXT_WHITE,
            corner_radius=6,
            border_width=0,
        )
        btn_browse_dec.grid(row=1, column=2, padx=(0, 18), pady=(0, 8))

        # Quick Load Last Stego
        q_dec = ctk.CTkFrame(c1, fg_color="transparent", border_width=0)
        q_dec.grid(row=2, column=0, columnspan=3, sticky="w", padx=18, pady=(0, 10))

        ctk.CTkButton(
            q_dec,
            text="Load Last Generated Stego Image",
            height=26,
            font=("Segoe UI", 11, "bold"),
            fg_color=COLOR_CARD_ALT,
            text_color=COLOR_TEXT_LIGHT,
            corner_radius=4,
            border_width=0,
            command=self._load_last_stego,
        ).pack(side="left")

        # Telemetry Box
        telem_dec = ctk.CTkFrame(c1, fg_color=COLOR_INNER, corner_radius=8, border_width=0)
        telem_dec.grid(row=3, column=0, columnspan=3, sticky="ew", padx=18, pady=(0, 14))
        telem_dec.grid_columnconfigure(1, weight=1)

        self.dec_preview_label = ctk.CTkLabel(
            telem_dec,
            text="[No Stego Selected]",
            width=140,
            height=100,
            fg_color="#080C14",
            corner_radius=6,
            font=("Segoe UI", 11),
            text_color=COLOR_TEXT_MUTED,
        )
        self.dec_preview_label.grid(row=0, column=0, padx=14, pady=14)

        dec_metrics_f = ctk.CTkFrame(telem_dec, fg_color="transparent", border_width=0)
        dec_metrics_f.grid(row=0, column=1, sticky="nsew", padx=(0, 14), pady=14)
        dec_metrics_f.grid_columnconfigure((0, 1), weight=1)

        self.dec_stat_dim = self._create_stat_pill(dec_metrics_f, "Dimensions", "Not Loaded", 0, 0)
        self.dec_stat_size = self._create_stat_pill(dec_metrics_f, "File Size", "Not Loaded", 0, 1)
        self.dec_stat_fmt = self._create_stat_pill(dec_metrics_f, "Format", "Not Loaded", 1, 0)
        self.dec_stat_hash = self._create_stat_pill(dec_metrics_f, "File Checksum", "Not Loaded", 1, 1)

        # 2. Decryption Passphrase Card
        c2 = ctk.CTkFrame(view, fg_color=COLOR_CARD, corner_radius=10, border_width=0)
        c2.grid(row=2, column=0, sticky="ew", pady=(0, 14))
        c2.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            c2,
            text="2. Enter Decryption Passphrase",
            font=("Segoe UI", 15, "bold"),
            text_color=COLOR_GREEN,
        ).grid(row=0, column=0, columnspan=2, sticky="w", padx=18, pady=(16, 8))

        p_row = ctk.CTkFrame(c2, fg_color="transparent", border_width=0)
        p_row.grid(row=1, column=0, columnspan=2, sticky="ew", padx=18, pady=(0, 14))
        p_row.grid_columnconfigure(0, weight=1)

        self.dec_pass_var = ctk.StringVar()
        self.dec_pass_entry = ctk.CTkEntry(
            p_row,
            textvariable=self.dec_pass_var,
            show="*",
            placeholder_text="Enter secret passphrase to decrypt payload...",
            font=("Segoe UI", 13),
            text_color=COLOR_TEXT_WHITE,
            fg_color=COLOR_INNER,
            border_width=0,
            height=38,
        )
        self.dec_pass_entry.grid(row=0, column=0, sticky="ew", padx=(0, 8))

        self.dec_show_pass_btn = ctk.CTkButton(
            p_row,
            text="Show",
            width=70,
            height=38,
            font=("Segoe UI", 12, "bold"),
            fg_color=COLOR_CARD_ALT,
            text_color=COLOR_TEXT_WHITE,
            corner_radius=6,
            border_width=0,
            command=self._toggle_decode_password_visibility,
        )
        self.dec_show_pass_btn.grid(row=0, column=1)

        # 3. Action Button
        self.btn_execute_decode = ctk.CTkButton(
            view,
            text="Extract & Decrypt Message Now",
            height=44,
            font=("Segoe UI", 14, "bold"),
            fg_color=COLOR_GREEN,
            text_color="#000000",
            hover_color=COLOR_GREEN_HOVER,
            corner_radius=6,
            border_width=0,
            command=self._execute_decode,
        )
        self.btn_execute_decode.grid(row=3, column=0, sticky="ew", pady=(0, 14))

        # 4. Security Audit Indicators Card
        self.audit_card = ctk.CTkFrame(view, fg_color=COLOR_CARD, corner_radius=10, border_width=0)
        self.audit_card.grid(row=4, column=0, sticky="ew", pady=(0, 14))
        self.audit_card.grid_columnconfigure((0, 1, 2, 3), weight=1)

        ctk.CTkLabel(
            self.audit_card,
            text="Cryptographic Integrity & Tamper Audit",
            font=("Segoe UI", 15, "bold"),
            text_color=COLOR_TEXT_WHITE,
        ).grid(row=0, column=0, columnspan=4, sticky="w", padx=18, pady=(14, 10))

        self.badge_header = self._create_audit_badge(self.audit_card, "Header Magic", "STEG Signature", 1, 0)
        self.badge_pbkdf2 = self._create_audit_badge(self.audit_card, "PBKDF2 Key", "100k Rounds", 1, 1)
        self.badge_aes = self._create_audit_badge(self.audit_card, "AES-256 Auth", "AEAD Tag Check", 1, 2)
        self.badge_sha = self._create_audit_badge(self.audit_card, "SHA-256 Match", "Plaintext Digest", 1, 3)

        # 5. Extracted Message Card
        c3 = ctk.CTkFrame(view, fg_color=COLOR_CARD, corner_radius=10, border_width=0)
        c3.grid(row=5, column=0, sticky="ew", pady=(0, 14))
        c3.grid_columnconfigure(0, weight=1)

        res_head = ctk.CTkFrame(c3, fg_color="transparent", border_width=0)
        res_head.grid(row=0, column=0, sticky="ew", padx=18, pady=(14, 6))

        ctk.CTkLabel(
            res_head,
            text="Recovered Secret Message",
            font=("Segoe UI", 15, "bold"),
            text_color=COLOR_GREEN,
        ).pack(side="left")

        self.btn_copy = ctk.CTkButton(
            res_head,
            text="Copy to Clipboard",
            height=30,
            font=("Segoe UI", 11, "bold"),
            fg_color=COLOR_CARD_ALT,
            text_color=COLOR_TEXT_WHITE,
            corner_radius=4,
            border_width=0,
            command=self._copy_decrypted_message,
        )
        self.btn_copy.pack(side="right", padx=(6, 0))

        self.btn_save_txt = ctk.CTkButton(
            res_head,
            text="Save as TXT",
            height=30,
            font=("Segoe UI", 11, "bold"),
            fg_color=COLOR_CARD_ALT,
            text_color=COLOR_TEXT_WHITE,
            corner_radius=4,
            border_width=0,
            command=self._save_decrypted_message,
        )
        self.btn_save_txt.pack(side="right")

        self.dec_msg_textbox = ctk.CTkTextbox(
            c3,
            height=120,
            fg_color=COLOR_INNER,
            border_width=0,
            font=("Consolas", 12),
            text_color=COLOR_TEXT_WHITE,
            wrap="word",
        )
        self.dec_msg_textbox.grid(row=1, column=0, sticky="ew", padx=18, pady=(0, 8))

        self.dec_sha_label = ctk.CTkLabel(
            c3,
            text="Plaintext SHA-256 Digest: [Awaiting Extraction]",
            font=("Consolas", 11, "bold"),
            text_color=COLOR_TEXT_MUTED,
        )
        self.dec_sha_label.grid(row=2, column=0, sticky="w", padx=18, pady=(0, 14))

        # Status Alert Box
        self.dec_status_card = ctk.CTkFrame(view, fg_color=COLOR_CARD, corner_radius=8, border_width=0)
        self.dec_status_card.grid(row=6, column=0, sticky="ew", pady=(0, 20))

        self.dec_status_title = ctk.CTkLabel(
            self.dec_status_card,
            text="Status: Ready",
            font=("Segoe UI", 13, "bold"),
            text_color=COLOR_TEXT_LIGHT,
        )
        self.dec_status_title.pack(anchor="w", padx=18, pady=(12, 4))

        self.dec_status_detail = ctk.CTkLabel(
            self.dec_status_card,
            text="Select a stego image and enter the password to extract the hidden message.",
            font=("Segoe UI", 12),
            text_color=COLOR_TEXT_LIGHT,
            justify="left",
            wraplength=880,
        )
        self.dec_status_detail.pack(anchor="w", padx=18, pady=(0, 12))

        return view

    def _create_stat_pill(self, parent, label: str, value: str, r: int, c: int):
        pill = ctk.CTkFrame(parent, fg_color=COLOR_CARD_ALT, corner_radius=6, border_width=0)
        pill.grid(row=r, column=c, padx=4, pady=3, sticky="ew")

        ctk.CTkLabel(
            pill,
            text=label,
            font=("Segoe UI", 10, "bold"),
            text_color=COLOR_TEXT_MUTED,
        ).pack(anchor="w", padx=10, pady=(6, 1))

        val_label = ctk.CTkLabel(
            pill,
            text=value,
            font=("Segoe UI", 12, "bold"),
            text_color=COLOR_TEXT_WHITE,
        )
        val_label.pack(anchor="w", padx=10, pady=(0, 6))
        return val_label

    def _create_audit_badge(self, parent, title: str, subtitle: str, row: int, col: int):
        f = ctk.CTkFrame(parent, fg_color=COLOR_INNER, corner_radius=6, border_width=0)
        f.grid(row=row, column=col, padx=6, pady=(0, 14), sticky="ew")

        icon_lbl = ctk.CTkLabel(
            f,
            text="Pending",
            font=("Segoe UI", 12, "bold"),
            text_color=COLOR_TEXT_MUTED,
        )
        icon_lbl.pack(anchor="w", padx=10, pady=(8, 2))

        sub_lbl = ctk.CTkLabel(
            f,
            text=f"{title}\n{subtitle}",
            font=("Segoe UI", 10),
            text_color=COLOR_TEXT_MUTED,
            justify="left",
        )
        sub_lbl.pack(anchor="w", padx=10, pady=(0, 8))

        return {"frame": f, "icon": icon_lbl, "sub": sub_lbl, "title": title}

    def _update_audit_badge(self, badge, state: str):
        if state == "success":
            badge["frame"].configure(fg_color="#064E3B")
            badge["icon"].configure(text="VERIFIED", text_color=COLOR_GREEN)
            badge["sub"].configure(text_color=COLOR_TEXT_WHITE)
        elif state == "fail":
            badge["frame"].configure(fg_color="#4C0519")
            badge["icon"].configure(text="FAILED", text_color=COLOR_DANGER)
            badge["sub"].configure(text_color=COLOR_TEXT_WHITE)
        else:
            badge["frame"].configure(fg_color=COLOR_INNER)
            badge["icon"].configure(text="Pending", text_color=COLOR_TEXT_MUTED)
            badge["sub"].configure(text_color=COLOR_TEXT_MUTED)

    # =======================================================================
    # VIEW 4: IMAGE INSPECTOR
    # =======================================================================
    def _create_inspector_view(self) -> ctk.CTkFrame:
        view = ctk.CTkScrollableFrame(self.main_container, fg_color="transparent", border_width=0)
        view.grid_columnconfigure(0, weight=1)

        t_box = ctk.CTkFrame(view, fg_color="transparent", border_width=0)
        t_box.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        ctk.CTkLabel(
            t_box,
            text="Carrier Image & Capacity Inspector",
            font=("Segoe UI", 22, "bold"),
            text_color=COLOR_TEXT_WHITE,
        ).pack(anchor="w")
        ctk.CTkLabel(
            t_box,
            text="Inspect image dimensions, bit capacity, SHA-256 checksums, and compression compatibility.",
            font=("Segoe UI", 12),
            text_color=COLOR_TEXT_LIGHT,
        ).pack(anchor="w")

        # Pick Image Card
        c1 = ctk.CTkFrame(view, fg_color=COLOR_CARD, corner_radius=10, border_width=0)
        c1.grid(row=1, column=0, sticky="ew", pady=(0, 14))
        c1.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            c1,
            text="Select Image to Analyze",
            font=("Segoe UI", 15, "bold"),
            text_color=COLOR_CYAN,
        ).pack(anchor="w", padx=18, pady=(16, 8))

        row_pick = ctk.CTkFrame(c1, fg_color="transparent", border_width=0)
        row_pick.pack(fill="x", padx=18, pady=(0, 16))
        row_pick.grid_columnconfigure(0, weight=1)

        self.insp_path_var = ctk.StringVar()
        self.insp_entry = ctk.CTkEntry(
            row_pick,
            textvariable=self.insp_path_var,
            placeholder_text="Choose any PNG, BMP, or JPG image...",
            font=("Segoe UI", 12),
            text_color=COLOR_TEXT_WHITE,
            fg_color=COLOR_INNER,
            border_width=0,
            height=36,
        )
        self.insp_entry.grid(row=0, column=0, sticky="ew", padx=(0, 8))

        ctk.CTkButton(
            row_pick,
            text="Browse Image...",
            width=120,
            height=36,
            font=("Segoe UI", 12, "bold"),
            command=self._browse_inspector_image,
            fg_color=COLOR_CARD_ALT,
            text_color=COLOR_TEXT_WHITE,
            corner_radius=6,
            border_width=0,
        ).grid(row=0, column=1)

        # Inspection Details Card
        c2 = ctk.CTkFrame(view, fg_color=COLOR_CARD, corner_radius=10, border_width=0)
        c2.grid(row=2, column=0, sticky="ew", pady=(0, 14))
        c2.grid_columnconfigure(1, weight=1)

        self.insp_preview_label = ctk.CTkLabel(
            c2,
            text="[No Image Loaded]",
            width=180,
            height=130,
            fg_color=COLOR_INNER,
            corner_radius=6,
            font=("Segoe UI", 11),
            text_color=COLOR_TEXT_MUTED,
        )
        self.insp_preview_label.grid(row=0, column=0, padx=16, pady=16)

        self.insp_details_label = ctk.CTkLabel(
            c2,
            text="Select an image file above to view full forensic telemetry and steganographic capacity analysis.",
            font=("Consolas", 12),
            justify="left",
            text_color=COLOR_TEXT_LIGHT,
        )
        self.insp_details_label.grid(row=0, column=1, sticky="nw", padx=14, pady=16)

        # Technical Callout
        callout = ctk.CTkFrame(view, fg_color=COLOR_INNER, corner_radius=8, border_width=0)
        callout.grid(row=3, column=0, sticky="ew", pady=(0, 20))

        ctk.CTkLabel(
            callout,
            text="Steganography Rule: Lossless vs Lossy Formats",
            font=("Segoe UI", 13, "bold"),
            text_color=COLOR_WARNING,
        ).pack(anchor="w", padx=18, pady=(14, 4))

        expl = (
            "- PNG / BMP (Lossless): Exact pixel values are preserved bit-for-bit. "
            "Our encrypted payload is hidden in the least significant bit (bit 0) of each color byte. "
            "Because no pixel data is discarded, the hidden ciphertext survives flawlessly.\n\n"
            "- JPEG / JPG (Lossy): Uses Discrete Cosine Transform (DCT) and quantization compression. "
            "It rounds off high-frequency pixel values, completely wiping out LSB bits and destroying any concealed data. "
            "Always use PNG or BMP for steganography!"
        )
        ctk.CTkLabel(
            callout,
            text=expl,
            font=("Segoe UI", 11),
            text_color=COLOR_TEXT_WHITE,
            justify="left",
            wraplength=880,
        ).pack(anchor="w", padx=18, pady=(0, 14))

        return view

    # =======================================================================
    # VIEW 5: ABOUT & DOCS
    # =======================================================================
    def _create_about_view(self) -> ctk.CTkFrame:
        view = ctk.CTkScrollableFrame(self.main_container, fg_color="transparent", border_width=0)
        view.grid_columnconfigure(0, weight=1)

        t_box = ctk.CTkFrame(view, fg_color="transparent", border_width=0)
        t_box.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        ctk.CTkLabel(
            t_box,
            text="Technical Architecture & Cybersecurity Principles",
            font=("Segoe UI", 22, "bold"),
            text_color=COLOR_TEXT_WHITE,
        ).pack(anchor="w")
        ctk.CTkLabel(
            t_box,
            text="Complete breakdown of the cryptographic primitives and steganographic mechanics used in CYBERSTEG.",
            font=("Segoe UI", 12),
            text_color=COLOR_TEXT_LIGHT,
        ).pack(anchor="w")

        doc_sections = [
            (
                "Steganography vs Cryptography (Defense-in-Depth)",
                "- Cryptography encrypts the message content into pseudorandom ciphertext (Confidentiality).\n"
                "- Steganography conceals the very presence of the communication inside a normal cover medium (Deniability).\n\n"
                "When combined, they form a multi-layered Defense-in-Depth posture: An adversary intercepting the image "
                "sees only an ordinary digital graphic. Even if they suspect steganography, they cannot read the message without the master passphrase.",
                COLOR_CYAN,
            ),
            (
                "LSB (Least Significant Bit) Algorithm Mechanics",
                "Digital truecolor images represent pixels using three 8-bit channels: Red, Green, and Blue (0 to 255).\n"
                "The least significant bit (Bit 0) carries an intensity weight of only 1 / 256 (~0.39%).\n\n"
                "LSB substitution alters this lowest-order bit:\n"
                "    New_Channel = (Old_Channel & ~1) | Secret_Bit\n\n"
                "This modification produces a perceptual color change of Delta-E < 1.0, rendering it totally invisible to human vision.",
                COLOR_GREEN,
            ),
            (
                "PBKDF2-HMAC-SHA256 Key Derivation",
                "Human passwords have low entropy and can easily fall to dictionary and precomputed rainbow table attacks.\n"
                f"PBKDF2 hardens passphrases through:\n"
                "  1. 16-byte cryptographically secure random salt generated per encryption.\n"
                f"  2. 100,000 iterative rounds of HMAC-SHA256 ({PBKDF2_ITERATIONS:,} rounds).\n"
                "  3. Expansion into a mathematically uniform 256-bit AES encryption key.\n"
                "This exponentially increases the computational barrier against brute-force attacks.",
                "#A78BFA",
            ),
            (
                "AES-256-GCM (Authenticated Encryption with Associated Data)",
                "Unlike older modes like ECB or CBC, Galois/Counter Mode (GCM) provides:\n"
                "  - Confidentiality: AES 256-bit symmetric block cipher.\n"
                "  - Cryptographic Authenticity: A 128-bit GHASH authentication tag computed over the ciphertext.\n\n"
                "If even one pixel bit covering the ciphertext is altered, the GCM tag check fails instantly, "
                "preventing covert tampering or bit-flipping attacks.",
                "#38BDF8",
            ),
            (
                "SHA-256 Plaintext Hash & Avalanche Effect",
                "SHA-256 is a one-way cryptographic hash producing a fixed 32-byte digest.\n"
                "The Avalanche Effect ensures that changing even 1 bit in the input message inverts more than 50% "
                "of the output hash bits. By storing this digest in our binary header, the recipient independently verifies "
                "that the decrypted message is 100% bit-for-bit identical to the original.",
                COLOR_WARNING,
            ),
            (
                "Binary Packet Framing Specification",
                "Every secret payload is assembled into this strict binary packet before embedding:\n"
                "  [Offset 00-03]: 4 Bytes  -> Magic Header (b'STEG')\n"
                "  [Offset 04-04]: 1 Byte   -> Protocol Version (0x01)\n"
                "  [Offset 05-20]: 16 Bytes -> PBKDF2 Salt\n"
                "  [Offset 21-32]: 12 Bytes -> AES-GCM Nonce (IV)\n"
                "  [Offset 33-64]: 32 Bytes -> Plaintext SHA-256 Digest\n"
                "  [Offset 65-68]: 4 Bytes  -> Ciphertext Length (Big-Endian uint32)\n"
                "  [Offset 69-..]: N Bytes  -> Ciphertext + 16B GCM Authentication Tag",
                "#F472B6",
            ),
        ]

        for idx, (title, content, color) in enumerate(doc_sections, start=1):
            c = ctk.CTkFrame(view, fg_color=COLOR_CARD, corner_radius=10, border_width=0)
            c.grid(row=idx, column=0, sticky="ew", pady=(0, 14))

            ctk.CTkLabel(
                c,
                text=title,
                font=("Segoe UI", 15, "bold"),
                text_color=color,
            ).pack(anchor="w", padx=18, pady=(16, 6))

            ctk.CTkLabel(
                c,
                text=content,
                font=("Segoe UI", 12),
                text_color=COLOR_TEXT_WHITE,
                justify="left",
                wraplength=880,
            ).pack(anchor="w", padx=18, pady=(0, 16))

        return view

    # -----------------------------------------------------------------------
    # Logic: Encode
    # -----------------------------------------------------------------------
    def _browse_encode_image(self):
        types = [
            ("Lossless Images (*.png;*.bmp)", "*.png;*.bmp"),
            ("PNG Files (*.png)", "*.png"),
            ("BMP Files (*.bmp)", "*.bmp"),
            ("All Files (*.*)", "*.*"),
        ]
        p = filedialog.askopenfilename(title="Select Carrier Image", initialdir=self.input_dir, filetypes=types)
        if p:
            self._set_encode_image(p)

    def _load_sample_encode(self, filename: str):
        p = os.path.join(self.input_dir, filename)
        if os.path.exists(p):
            self._set_encode_image(p)
        else:
            messagebox.showwarning("Not Found", f"Sample file '{filename}' was not found.")

    def _set_encode_image(self, path: str):
        try:
            info = get_image_info(path)
            self.encode_image_path = path
            self.enc_img_path_var.set(path)

            if not info["is_lossless"]:
                messagebox.showwarning(
                    "Lossy Format Alert",
                    f"Selected image '{info['format']}' is lossy! "
                    "LSB steganography will not survive JPEG compression. Please choose PNG or BMP.",
                )

            self.enc_stat_dim.configure(text=f"{info['width']} x {info['height']} px")
            self.enc_stat_pix.configure(text=f"{info['total_pixels']:,} px")
            self.enc_stat_cap.configure(text=f"{info['usable_capacity_str']} (~{info['usable_capacity_bytes']:,} chars)")
            self.enc_stat_fmt.configure(text=f"{info['format']} ({info['mode']})")

            self._load_thumbnail(path, self.enc_preview_label, (140, 100))

            ext = ".bmp" if info["extension"] == ".bmp" else ".png"
            suggested = os.path.join(self.output_dir, f"stego_{int(time.time())}{ext}")
            self.enc_out_path_var.set(suggested)

            self._update_capacity_gauge()

        except Exception as e:
            messagebox.showerror("Error", f"Failed to read image:\n{str(e)}")

    def _browse_encode_output(self):
        ext = ".bmp" if self.enc_img_path_var.get().lower().endswith(".bmp") else ".png"
        p = filedialog.asksaveasfilename(
            title="Save Stego Image",
            initialdir=self.output_dir,
            defaultextension=ext,
            filetypes=[("PNG Image (*.png)", "*.png"), ("BMP Image (*.bmp)", "*.bmp")],
        )
        if p:
            self.enc_out_path_var.set(p)

    def _on_message_change(self, event=None):
        msg = self.enc_msg_textbox.get("1.0", "end-1c")
        chars = len(msg)
        raw_bytes = len(msg.encode("utf-8"))
        self.enc_char_count_label.configure(text=f"Characters: {chars:,} | UTF-8 Bytes: {raw_bytes:,}")
        self._update_capacity_gauge()

    def _update_capacity_gauge(self):
        if not self.encode_image_path or not os.path.exists(self.encode_image_path):
            self.enc_capacity_bar.set(0.0)
            self.enc_capacity_label.configure(
                text="Capacity Gauge: 0.0% used (0 B / 0 B)",
                text_color=COLOR_TEXT_MUTED,
            )
            return

        try:
            info = get_image_info(self.encode_image_path)
            max_b = info["usable_capacity_bytes"]
            msg = self.enc_msg_textbox.get("1.0", "end-1c")
            msg_b = len(msg.encode("utf-8"))
            payload_b = msg_b + 16

            if max_b > 0:
                pct = payload_b / max_b
                self.enc_capacity_bar.set(min(1.0, max(0.0, pct)))
                pct_str = pct * 100
                rem = max(0, max_b - payload_b)

                if pct > 1.0:
                    self.enc_capacity_bar.configure(progress_color=COLOR_DANGER)
                    self.enc_capacity_label.configure(
                        text=f"OVERFLOW! Message exceeds capacity by {payload_b - max_b:,} Bytes!",
                        text_color=COLOR_DANGER,
                    )
                elif pct > 0.8:
                    self.enc_capacity_bar.configure(progress_color=COLOR_WARNING)
                    self.enc_capacity_label.configure(
                        text=f"Capacity Gauge: {pct_str:.2f}% used ({payload_b:,} B / {max_b:,} B) - {rem:,} B remaining",
                        text_color=COLOR_WARNING,
                    )
                else:
                    self.enc_capacity_bar.configure(progress_color=COLOR_CYAN)
                    self.enc_capacity_label.configure(
                        text=f"Capacity Gauge: {pct_str:.2f}% used ({payload_b:,} B / {max_b:,} B) - {rem:,} B remaining",
                        text_color=COLOR_TEXT_LIGHT,
                    )
        except Exception:
            pass

    def _on_password_change(self, *args):
        pwd = self.enc_pass_var.get()
        if not pwd:
            self.pass_strength_badge.configure(text="Strength: Empty", text_color=COLOR_TEXT_MUTED, fg_color=COLOR_INNER)
            return

        score = 0
        if len(pwd) >= 8: score += 1
        if len(pwd) >= 12: score += 1
        if any(c.isupper() for c in pwd): score += 1
        if any(c.islower() for c in pwd): score += 1
        if any(c.isdigit() for c in pwd): score += 1
        if any(c in "!@#$%^&*()-_=+[]{}|;:,.<>?" for c in pwd): score += 1

        if score <= 2:
            self.pass_strength_badge.configure(text="Strength: Weak", text_color=COLOR_DANGER, fg_color="#4C0519")
        elif score <= 4:
            self.pass_strength_badge.configure(text="Strength: Moderate", text_color=COLOR_WARNING, fg_color="#451A03")
        elif score <= 5:
            self.pass_strength_badge.configure(text="Strength: Strong", text_color=COLOR_CYAN, fg_color="#083344")
        else:
            self.pass_strength_badge.configure(text="Strength: Excellent", text_color=COLOR_GREEN, fg_color="#064E3B")

    def _toggle_encode_password_visibility(self):
        if self.enc_pass_entry.cget("show") == "*":
            self.enc_pass_entry.configure(show="")
            self.enc_show_pass_btn.configure(text="Hide")
        else:
            self.enc_pass_entry.configure(show="*")
            self.enc_show_pass_btn.configure(text="Show")

    def _clear_encode_fields(self):
        self.enc_msg_textbox.delete("1.0", "end")
        self.enc_pass_var.set("")
        self._on_message_change()
        self.enc_status_title.configure(text="Status: Cleared", text_color=COLOR_TEXT_LIGHT)
        self.enc_status_detail.configure(text="Message and password inputs cleared.")

    def _execute_encode(self):
        img_p = self.enc_img_path_var.get().strip()
        msg = self.enc_msg_textbox.get("1.0", "end-1c")
        pwd = self.enc_pass_var.get()
        out_p = self.enc_out_path_var.get().strip()

        if not img_p:
            self._set_encode_error("Validation Error", "Please select a carrier image first.")
            messagebox.showwarning("Missing Image", "Please select a carrier image.")
            return

        if not os.path.exists(img_p):
            self._set_encode_error("File Not Found", f"Carrier image does not exist: {img_p}")
            messagebox.showerror("Error", "Selected carrier image does not exist.")
            return

        if not msg.strip():
            self._set_encode_error("Empty Message", "The secret message field cannot be empty.")
            messagebox.showwarning("Empty Message", "Please enter a secret message to encrypt and hide.")
            return

        if not pwd:
            self._set_encode_error("Empty Passphrase", "Encryption passphrase cannot be empty.")
            messagebox.showwarning("Missing Password", "Please provide a passphrase for AES-256 key derivation.")
            return

        if not out_p:
            out_p = os.path.join(self.output_dir, f"stego_{int(time.time())}.png")
            self.enc_out_path_var.set(out_p)

        try:
            self.btn_execute_encode.configure(state="disabled", text="Encrypting & Embedding...")
            self.update_idletasks()

            start_t = time.time()
            res = hide_message(image_path=img_p, secret_message=msg, password=pwd, output_path=out_p)
            ms = (time.time() - start_t) * 1000

            self.last_stego_path = res["output_path"]

            self.enc_status_title.configure(
                text="Encryption Successful & Message Hidden Successfully!",
                text_color=COLOR_GREEN,
            )
            detail = (
                f"- Saved Stego File: {res['output_path']}\n"
                f"- Ciphertext Size: {res['ciphertext_bytes']:,} Bytes (AES-256-GCM AEAD)\n"
                f"- Total Packet Size: {res['total_payload_bytes']:,} Bytes ({res['capacity_used_pct']:.3f}% of image used)\n"
                f"- Plaintext SHA-256 Digest: {res['plaintext_sha256']}\n"
                f"- Execution Time: {ms:.1f} ms"
            )
            self.enc_status_detail.configure(text=detail, text_color=COLOR_TEXT_WHITE)

            messagebox.showinfo(
                "Stego Creation Successful",
                f"Message successfully encrypted and concealed into image!\n\nSaved to:\n{res['output_path']}",
            )

        except UnsupportedFormatError as e:
            self._set_encode_error("Unsupported Format", str(e))
            messagebox.showerror("Unsupported Format", str(e))
        except InsufficientCapacityError as e:
            self._set_encode_error("Capacity Exceeded", str(e))
            messagebox.showerror("Capacity Exceeded", str(e))
        except Exception as e:
            self._set_encode_error("Encode Failed", str(e))
            messagebox.showerror("Encode Error", f"Failed: {str(e)}")
        finally:
            self.btn_execute_encode.configure(state="normal", text="Encrypt & Hide Message Now")

    def _set_encode_error(self, title: str, message: str):
        self.enc_status_title.configure(text=f"Error: {title}", text_color=COLOR_DANGER)
        self.enc_status_detail.configure(text=message, text_color=COLOR_DANGER)

    # -----------------------------------------------------------------------
    # Logic: Decode
    # -----------------------------------------------------------------------
    def _browse_decode_image(self):
        types = [
            ("Lossless Stego Images (*.png;*.bmp)", "*.png;*.bmp"),
            ("PNG Files (*.png)", "*.png"),
            ("BMP Files (*.bmp)", "*.bmp"),
            ("All Files (*.*)", "*.*"),
        ]
        p = filedialog.askopenfilename(title="Select Stego Image", initialdir=self.output_dir, filetypes=types)
        if p:
            self._set_decode_image(p)

    def _load_last_stego(self):
        if self.last_stego_path and os.path.exists(self.last_stego_path):
            self._set_decode_image(self.last_stego_path)
            return

        if os.path.exists(self.output_dir):
            files = [
                os.path.join(self.output_dir, f)
                for f in os.listdir(self.output_dir)
                if f.lower().endswith((".png", ".bmp"))
            ]
            if files:
                newest = max(files, key=os.path.getmtime)
                self._set_decode_image(newest)
                return

        messagebox.showinfo("Not Found", "No stego images found in the output directory.")

    def _set_decode_image(self, path: str):
        try:
            info = get_image_info(path)
            f_hash = compute_file_sha256(path)

            self.decode_image_path = path
            self.dec_img_path_var.set(path)

            self.dec_stat_dim.configure(text=f"{info['width']} x {info['height']} px")
            self.dec_stat_size.configure(text=info['file_size_str'])
            self.dec_stat_fmt.configure(text=f"{info['format']} ({info['mode']})")
            self.dec_stat_hash.configure(text=f"{f_hash[:18]}...")

            self._load_thumbnail(path, self.dec_preview_label, (140, 100))
            self._reset_audit_badges()

        except Exception as e:
            messagebox.showerror("Error", f"Could not load stego image:\n{str(e)}")

    def _toggle_decode_password_visibility(self):
        if self.dec_pass_entry.cget("show") == "*":
            self.dec_pass_entry.configure(show="")
            self.dec_show_pass_btn.configure(text="Hide")
        else:
            self.dec_pass_entry.configure(show="*")
            self.dec_show_pass_btn.configure(text="Show")

    def _reset_audit_badges(self):
        self._update_audit_badge(self.badge_header, "pending")
        self._update_audit_badge(self.badge_pbkdf2, "pending")
        self._update_audit_badge(self.badge_aes, "pending")
        self._update_audit_badge(self.badge_sha, "pending")

    def _execute_decode(self):
        img_p = self.dec_img_path_var.get().strip()
        pwd = self.dec_pass_var.get()

        if not img_p:
            self._set_decode_error("Validation Error", "Please select a stego image to extract.")
            messagebox.showwarning("Missing Image", "Please select a stego image.")
            return

        if not os.path.exists(img_p):
            self._set_decode_error("File Not Found", f"Stego image does not exist: {img_p}")
            messagebox.showerror("Error", "Selected stego image does not exist.")
            return

        if not pwd:
            self._set_decode_error("Empty Passphrase", "Please enter the decryption passphrase.")
            messagebox.showwarning("Missing Password", "Decryption requires the secret passphrase.")
            return

        self._reset_audit_badges()

        try:
            self.btn_execute_decode.configure(state="disabled", text="Extracting & Decrypting...")
            self.update_idletasks()

            start_t = time.time()
            res = extract_message(image_path=img_p, password=pwd)
            ms = (time.time() - start_t) * 1000

            self._update_audit_badge(self.badge_header, "success")
            self._update_audit_badge(self.badge_pbkdf2, "success")
            self._update_audit_badge(self.badge_aes, "success")
            self._update_audit_badge(self.badge_sha, "success")

            self.dec_msg_textbox.delete("1.0", "end")
            self.dec_msg_textbox.insert("1.0", res["secret_message"])

            self.dec_sha_label.configure(
                text=f"Plaintext SHA-256 Digest: {res['sha256_hex']}",
                text_color=COLOR_GREEN,
            )

            self.dec_status_title.configure(
                text="Extraction Successful & SHA-256 Integrity Verified!",
                text_color=COLOR_GREEN,
            )
            detail = (
                f"- Message Length: {res['message_chars']:,} characters ({res['message_bytes']:,} UTF-8 bytes)\n"
                f"- AES-256-GCM AEAD Tag Authentication: PASSED\n"
                f"- Plaintext SHA-256 Integrity Verification: PASSED (Cryptographically Identical)\n"
                f"- Extraction Time: {ms:.1f} ms"
            )
            self.dec_status_detail.configure(text=detail, text_color=COLOR_TEXT_WHITE)

            messagebox.showinfo(
                "Decryption Successful",
                f"Secret message extracted and decrypted!\n\n"
                f"Integrity Check: PASSED\nLength: {res['message_chars']} characters",
            )

        except NoHiddenMessageError as e:
            self._update_audit_badge(self.badge_header, "fail")
            self._set_decode_error("No Hidden Message Found", str(e))
            messagebox.showerror("No Hidden Message", str(e))
        except IncorrectPasswordOrCorruptedError as e:
            self._update_audit_badge(self.badge_header, "success")
            self._update_audit_badge(self.badge_pbkdf2, "success")
            self._update_audit_badge(self.badge_aes, "fail")
            self._set_decode_error("Incorrect Passphrase or Corrupted Payload", str(e))
            messagebox.showerror(
                "Decryption Failed",
                "Authentication tag mismatch!\nEither the passphrase is incorrect or the stego image has been altered.",
            )
        except IntegrityCheckFailedError as e:
            self._update_audit_badge(self.badge_header, "success")
            self._update_audit_badge(self.badge_pbkdf2, "success")
            self._update_audit_badge(self.badge_aes, "success")
            self._update_audit_badge(self.badge_sha, "fail")
            self._set_decode_error("SHA-256 Tampering Detected", str(e))
            messagebox.showerror("Tampering Detected", str(e))
        except CorruptedStegoDataError as e:
            self._set_decode_error("Corrupted Stego Data", str(e))
            messagebox.showerror("Corrupted Data", str(e))
        except Exception as e:
            self._set_decode_error("Extraction Failed", str(e))
            messagebox.showerror("Error", f"Extraction failed: {str(e)}")
        finally:
            self.btn_execute_decode.configure(state="normal", text="Extract & Decrypt Message Now")

    def _set_decode_error(self, title: str, message: str):
        self.dec_status_title.configure(text=f"Error: {title}", text_color=COLOR_DANGER)
        self.dec_status_detail.configure(text=message, text_color=COLOR_DANGER)

    def _copy_decrypted_message(self):
        msg = self.dec_msg_textbox.get("1.0", "end-1c")
        if msg:
            self.clipboard_clear()
            self.clipboard_append(msg)
            self.btn_copy.configure(text="Copied!")
            self.after(2000, lambda: self.btn_copy.configure(text="Copy to Clipboard"))
        else:
            messagebox.showinfo("Empty", "No decrypted message to copy.")

    def _save_decrypted_message(self):
        msg = self.dec_msg_textbox.get("1.0", "end-1c")
        if not msg:
            messagebox.showinfo("Empty", "No decrypted message to save.")
            return

        p = filedialog.asksaveasfilename(
            title="Save Decrypted Secret",
            initialdir=self.output_dir,
            defaultextension=".txt",
            filetypes=[("Text Files (*.txt)", "*.txt"), ("All Files (*.*)", "*.*")],
        )
        if p:
            with open(p, "w", encoding="utf-8") as f:
                f.write(msg)
            messagebox.showinfo("Saved", f"Decrypted message saved to:\n{p}")

    # -----------------------------------------------------------------------
    # Logic: Inspector
    # -----------------------------------------------------------------------
    def _browse_inspector_image(self):
        types = [("All Supported Images", "*.png;*.bmp;*.jpg;*.jpeg;*.webp"), ("All Files", "*.*")]
        p = filedialog.askopenfilename(title="Select Image to Inspect", filetypes=types)
        if p:
            self._inspect_image(p)

    def _inspect_image(self, path: str):
        try:
            info = get_image_info(path)
            f_hash = compute_file_sha256(path)
            self.insp_path_var.set(path)

            status = "Lossless (LSB Ready)" if info["is_lossless"] else "Lossy (Incompatible with LSB)"
            aspect = info["width"] / max(1, info["height"])

            details = (
                f"File Name:              {info['file_name']}\n"
                f"Format Category:        {status}\n"
                f"Dimensions:             {info['width']} x {info['height']} px (Aspect: {aspect:.2f}:1)\n"
                f"Total Pixels:           {info['total_pixels']:,} px\n"
                f"Color Mode:             {info['mode']} (RGB Channels)\n"
                f"File Size:              {info['file_size_str']} ({info['file_size_bytes']:,} Bytes)\n"
                f"-------------------------------------------------------------------------\n"
                f"Total LSB Raw Capacity: {format_bytes(info['raw_capacity_bytes'])} ({info['raw_capacity_bytes']:,} Bytes)\n"
                f"Stego Header Overhead:  {info['fixed_header_bytes']} Bytes\n"
                f"Max Usable Secret Text: {info['usable_capacity_str']} (~{info['usable_capacity_bytes']:,} Characters)\n"
                f"SHA-256 File Checksum:  {f_hash}\n"
            )

            self.insp_details_label.configure(text=details, text_color=COLOR_TEXT_WHITE)
            self._load_thumbnail(path, self.insp_preview_label, (180, 130))

        except Exception as e:
            messagebox.showerror("Error", f"Failed to inspect image:\n{str(e)}")

    # -----------------------------------------------------------------------
    # Thumbnail Loader
    # -----------------------------------------------------------------------
    def _load_thumbnail(self, path: str, target_label: ctk.CTkLabel, size: tuple):
        try:
            with Image.open(path) as img:
                img_copy = img.copy()
                img_copy.thumbnail(size, Image.Resampling.LANCZOS)
                ctk_img = ctk.CTkImage(light_image=img_copy, dark_image=img_copy, size=img_copy.size)

                target_label.configure(image=ctk_img, text="")
                target_label._image_ref = ctk_img
        except Exception:
            target_label.configure(image=None, text="[Preview Unavailable]")


if __name__ == "__main__":
    app = StegoApp()
    app.mainloop()
