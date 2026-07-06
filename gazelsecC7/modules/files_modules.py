#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Files & Metadata Modules"""

import os
import hashlib
import base64
import requests
from colorama import Fore, Style
from utils.helpers import print_error, print_info, separator

# ── 39: File Hash Generator ───────────────────────────────────────────────────
def file_hash_generator():
    print_info("File Hash Generator")
    path = input(Fore.CYAN + "  Dosya yolu gir: ").strip().strip('"')
    if not os.path.isfile(path):
        print_error(f"Dosya bulunamadı: {path}")
        return
    try:
        separator()
        with open(path, "rb") as f:
            data = f.read()
        md5    = hashlib.md5(data).hexdigest()
        sha1   = hashlib.sha1(data).hexdigest()
        sha256 = hashlib.sha256(data).hexdigest()
        sha512 = hashlib.sha512(data).hexdigest()
        size   = os.path.getsize(path)
        print(Fore.GREEN + "  Dosya       : " + Fore.WHITE + os.path.basename(path))
        print(Fore.GREEN + "  Boyut       : " + Fore.WHITE + f"{size:,} bytes ({size/1024:.2f} KB)")
        print(Fore.GREEN + "  MD5         : " + Fore.YELLOW + md5)
        print(Fore.GREEN + "  SHA1        : " + Fore.YELLOW + sha1)
        print(Fore.GREEN + "  SHA256      : " + Fore.YELLOW + sha256)
        print(Fore.GREEN + "  SHA512      : " + Fore.YELLOW + sha512[:64] + "...")
        separator()
    except Exception as e:
        print_error(str(e))

# ── 40: Metadata Extractor ────────────────────────────────────────────────────
def metadata_extractor():
    print_info("Metadata Extractor")
    path = input(Fore.CYAN + "  Dosya yolu gir (resim/PDF): ").strip().strip('"')
    if not os.path.isfile(path):
        print_error(f"Dosya bulunamadı: {path}")
        return
    try:
        separator()
        ext = os.path.splitext(path)[1].lower()
        stat = os.stat(path)
        from datetime import datetime
        print(Fore.GREEN + "  Dosya       : " + Fore.WHITE + os.path.basename(path))
        print(Fore.GREEN + "  Boyut       : " + Fore.WHITE + f"{stat.st_size:,} bytes")
        print(Fore.GREEN + "  Oluşturulma : " + Fore.WHITE + str(datetime.fromtimestamp(stat.st_ctime)))
        print(Fore.GREEN + "  Değiştirilme: " + Fore.WHITE + str(datetime.fromtimestamp(stat.st_mtime)))
        print(Fore.GREEN + "  Erişim      : " + Fore.WHITE + str(datetime.fromtimestamp(stat.st_atime)))

        if ext in [".jpg", ".jpeg", ".png", ".tiff", ".bmp"]:
            try:
                from PIL import Image
                from PIL.ExifTags import TAGS
                img = Image.open(path)
                print(Fore.GREEN + "  Format      : " + Fore.WHITE + str(img.format))
                print(Fore.GREEN + "  Boyutlar    : " + Fore.WHITE + str(img.size))
                print(Fore.GREEN + "  Mod         : " + Fore.WHITE + str(img.mode))
                exif_data = img._getexif()
                if exif_data:
                    print(Fore.YELLOW + "\n  EXIF Verisi:")
                    for tag_id, value in exif_data.items():
                        tag = TAGS.get(tag_id, tag_id)
                        if isinstance(value, bytes):
                            value = value.hex()
                        print(Fore.WHITE + f"    {str(tag):<30}: {str(value)[:80]}")
                else:
                    print(Fore.YELLOW + "  EXIF verisi bulunamadı.")
            except ImportError:
                print(Fore.YELLOW + "  Pillow kurulu değil: pip install Pillow")
        elif ext == ".pdf":
            try:
                import PyPDF2
                with open(path, "rb") as f:
                    reader = PyPDF2.PdfReader(f)
                    meta = reader.metadata
                    print(Fore.YELLOW + "\n  PDF Metadata:")
                    if meta:
                        for k, v in meta.items():
                            print(Fore.WHITE + f"    {k:<30}: {v}")
                    print(Fore.GREEN + "  Sayfa Sayısı: " + Fore.WHITE + str(len(reader.pages)))
            except ImportError:
                print(Fore.YELLOW + "  PyPDF2 kurulu değil: pip install PyPDF2")
        separator()
    except Exception as e:
        print_error(str(e))

# ── 41: Base64 / Hex Decoder ──────────────────────────────────────────────────
def decoder():
    print_info("Base64 / Hex / URL Decoder & Encoder")
    print(Fore.YELLOW + "  [1] Base64 Decode  [2] Base64 Encode")
    print(Fore.YELLOW + "  [3] Hex Decode     [4] Hex Encode")
    print(Fore.YELLOW + "  [5] URL Decode     [6] URL Encode")
    print(Fore.YELLOW + "  [7] ROT13          [8] Binary Decode")
    choice = input(Fore.CYAN + "  Seç: ").strip()
    data   = input(Fore.CYAN + "  Veri gir: ").strip()
    separator()
    try:
        import urllib.parse, codecs
        if choice == "1":
            result = base64.b64decode(data + "==").decode("utf-8", errors="replace")
        elif choice == "2":
            result = base64.b64encode(data.encode()).decode()
        elif choice == "3":
            result = bytes.fromhex(data.replace(" ", "")).decode("utf-8", errors="replace")
        elif choice == "4":
            result = data.encode().hex()
        elif choice == "5":
            result = urllib.parse.unquote(data)
        elif choice == "6":
            result = urllib.parse.quote(data)
        elif choice == "7":
            result = codecs.encode(data, "rot_13")
        elif choice == "8":
            result = "".join(chr(int(b, 2)) for b in data.split())
        else:
            result = "Geçersiz seçim"
        print(Fore.GREEN + "  Sonuç:")
        print(Fore.WHITE + f"  {result}")
        separator()
    except Exception as e:
        print_error(str(e))
