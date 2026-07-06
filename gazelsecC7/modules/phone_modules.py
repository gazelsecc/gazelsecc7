#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Phone Modules"""

import requests
from colorama import Fore, Style
from utils.helpers import print_error, print_info, separator, get_cfg

# ── 23: Phone Number Lookup ───────────────────────────────────────────────────
def phone_lookup():
    print_info("Phone Number Lookup")
    number = input(Fore.CYAN + "  Telefon numarası gir (örn: +14155552671): ").strip()
    api_key = get_cfg("numverify_api_key")
    if not api_key or "YOUR_" in api_key:
        print_error("NumVerify API key gerekli. [99] Settings'ten ekle.")
        return
    try:
        r = requests.get(
            f"http://apilayer.net/api/validate?access_key={api_key}&number={number}&format=1",
            timeout=10
        )
        data = r.json()
        separator()
        valid = data.get("valid", False)
        print(Fore.GREEN + "  Numara      : " + Fore.WHITE + str(data.get("number", "")))
        print(Fore.GREEN + "  Geçerli     : " + (Fore.GREEN + "✔ EVET" if valid else Fore.RED + "✘ HAYIR"))
        print(Fore.GREEN + "  Yerel Format: " + Fore.WHITE + str(data.get("local_format", "")))
        print(Fore.GREEN + "  Ulusl.Format: " + Fore.WHITE + str(data.get("international_format", "")))
        print(Fore.GREEN + "  Ülke        : " + Fore.WHITE + f"{data.get('country_name','')} ({data.get('country_code','')})")
        print(Fore.GREEN + "  Konum       : " + Fore.WHITE + str(data.get("location", "")))
        print(Fore.GREEN + "  Operatör    : " + Fore.CYAN  + str(data.get("carrier", "")))
        line_type = str(data.get("line_type", ""))
        type_color = Fore.GREEN if line_type == "mobile" else (Fore.YELLOW if line_type == "landline" else Fore.WHITE)
        print(Fore.GREEN + "  Hat Tipi    : " + type_color + line_type)
        separator()
    except Exception as e:
        print_error(str(e))

# ── 24: Carrier & Line Type ───────────────────────────────────────────────────
def carrier_info():
    print_info("Carrier & Line Type Info")
    number = input(Fore.CYAN + "  Telefon numarası gir (örn: +14155552671): ").strip()
    api_key = get_cfg("numverify_api_key")
    if not api_key or "YOUR_" in api_key:
        print_error("NumVerify API key gerekli. [99] Settings'ten ekle.")
        return
    try:
        r = requests.get(
            f"http://apilayer.net/api/validate?access_key={api_key}&number={number}&format=1",
            timeout=10
        )
        data = r.json()
        separator()
        line_type = str(data.get("line_type", ""))
        carrier   = str(data.get("carrier", ""))
        country   = str(data.get("country_name", ""))
        print(Fore.GREEN + "  Numara      : " + Fore.WHITE + number)
        print(Fore.GREEN + "  Operatör    : " + Fore.CYAN  + carrier)
        type_color = Fore.GREEN if line_type == "mobile" else (Fore.YELLOW if line_type == "landline" else Fore.RED)
        print(Fore.GREEN + "  Hat Tipi    : " + type_color + line_type)
        print(Fore.GREEN + "  Ülke        : " + Fore.WHITE + country)
        print(Fore.GREEN + "  Konum       : " + Fore.WHITE + str(data.get("location", "")))
        separator()
    except Exception as e:
        print_error(str(e))
