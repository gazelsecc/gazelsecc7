#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
import time
import random
import subprocess
import json
import socket
import requests
import re
import hashlib
import base64
import urllib.parse
from datetime import datetime
from colorama import init, Fore, Style

init(autoreset=True)

VERSION = "2.0.0"

# ── gazelsecc5 büyük ASCII art ────────────────
GAZEL_ART = r"""
   ██████╗  █████╗ ███████╗███████╗██╗     ███████╗███████╗ ██████╗  ██████╗███████╗
  ██╔════╝ ██╔══██╗╚══███╔╝██╔════╝██║     ██╔════╝██╔════╝██╔════╝ ██╔════╝╚════██║
  ██║  ███╗███████║  ███╔╝ █████╗  ██║     ███████╗█████╗  ██║      ██║         ██╔╝
  ██║   ██║██╔══██║ ███╔╝  ██╔══╝  ██║     ╚════██║██╔══╝  ██║      ██║        ██╔╝
  ╚██████╔╝██║  ██║███████╗███████╗███████╗███████║███████╗╚██████╗ ╚██████╗   ██║
   ╚═════╝ ╚═╝  ╚═╝╚══════╝╚══════╝╚══════╝╚══════╝╚══════╝ ╚═════╝  ╚═════╝   ╚═╝
"""

# ─────────────────────────────────────────────
#  MATRIX ANIMATION
# ─────────────────────────────────────────────
def matrix_rain(duration=3):
    cols = os.get_terminal_size().columns
    chars = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789@#$%^&*()_+-=[]{}|;':\",./<>?ｦｧｨｩｪｫｬｭｮｯｰｱｲｳｴｵｶｷｸｹｺｻｼｽｾｿﾀﾁﾂﾃﾄﾅﾆﾇﾈﾉﾊﾋﾌﾍﾎﾏﾐﾑﾒﾓﾔﾕﾖﾗﾘﾙﾚﾛﾜﾝ"
    end_time = time.time() + duration
    drops = [random.randint(-20, 0) for _ in range(cols)]
    while time.time() < end_time:
        line = ""
        for i in range(cols):
            if drops[i] >= 0:
                ch = random.choice(chars)
                if random.random() > 0.8:
                    line += Fore.WHITE + Style.BRIGHT + ch
                else:
                    line += Fore.GREEN + ch
            else:
                line += " "
            drops[i] += 1
            if drops[i] > 30 and random.random() > 0.9:
                drops[i] = random.randint(-20, 0)
        sys.stdout.write("\r" + line[:cols])
        sys.stdout.flush()
        time.sleep(0.04)
    print()

def matrix_to_banner():
    """Matrix yavaşça solar, banner yavaşça belirir."""
    cols = os.get_terminal_size().columns
    chars = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789@#$%^&*()"
    # Matrix yavaşça solar (density azalır)
    drops = [random.randint(0, 20) for _ in range(cols)]
    for fade in range(18):
        density = 1.0 - (fade / 18.0)
        line = ""
        for i in range(cols):
            if random.random() < density and drops[i] >= 0:
                ch = random.choice(chars)
                # Giderek koyulaşan yeşil → sönük
                if fade < 6:
                    line += Fore.GREEN + Style.BRIGHT + ch
                elif fade < 12:
                    line += Fore.GREEN + ch
                else:
                    line += Fore.GREEN + Style.DIM + ch
            else:
                line += " "
        sys.stdout.write("\r" + line[:cols])
        sys.stdout.flush()
        time.sleep(0.07)
    print()

    # Ekranı temizle
    time.sleep(0.15)
    os.system("cls" if os.name == "nt" else "clear")

    # Banner satırlarını tek tek yavaşça yazdır
    banner_lines = [l for l in GAZEL_ART.split("\n") if l.strip()]
    colors = [Fore.GREEN, Fore.GREEN, Fore.CYAN, Fore.CYAN, Fore.GREEN, Fore.GREEN]
    print()
    for idx, line in enumerate(banner_lines):
        c = colors[idx % len(colors)]
        # Her satırı karakter karakter yaz
        sys.stdout.write(c + Style.BRIGHT)
        centered = line.center(cols)
        for ch in centered:
            sys.stdout.write(ch)
            sys.stdout.flush()
            time.sleep(0.004)
        sys.stdout.write("\n")
        time.sleep(0.08)
    print()

# ─────────────────────────────────────────────
#  BANNER (normal yenileme için)
# ─────────────────────────────────────────────
def print_banner():
    os.system("cls" if os.name == "nt" else "clear")
    cols = os.get_terminal_size().columns
    colors = [Fore.GREEN, Fore.GREEN, Fore.CYAN, Fore.CYAN, Fore.GREEN, Fore.GREEN]
    lines = [l for l in GAZEL_ART.split("\n") if l.strip()]
    print()
    for idx, line in enumerate(lines):
        print(colors[idx % len(colors)] + Style.BRIGHT + line.center(cols))
        time.sleep(0.04)
    print()

# ─────────────────────────────────────────────
#  MODULES LIST
# ─────────────────────────────────────────────
MODULES = [
    # ── NETWORK & IP ──────────────────────────
    ("01", "IP Lookup & Geolocation",       "network"),
    ("02", "Reverse IP Lookup",             "network"),
    ("03", "Port Scanner",                  "network"),
    ("04", "Shodan Host Search",            "network"),
    ("05", "AbuseIPDB Check",               "network"),
    ("06", "Traceroute",                    "network"),
    ("07", "BGP / ASN Lookup",              "network"),
    ("08", "SSL Certificate Inspector",     "network"),
    # ── DOMAIN & DNS ──────────────────────────
    ("09", "WHOIS Lookup",                  "domain"),
    ("10", "DNS Records Analyzer",          "domain"),
    ("11", "Subdomain Enumerator",          "domain"),
    ("12", "HTTP Headers Analyzer",         "domain"),
    ("13", "Web Technology Detector",       "domain"),
    ("14", "Wayback Machine Lookup",        "domain"),
    ("15", "Zone Transfer Test",            "domain"),
    # ── EMAIL ─────────────────────────────────
    ("16", "Email Full Recon",              "email"),
    ("17", "Email Breach Check (HIBP)",     "email"),
    ("18", "Email Header Analyzer",         "email"),
    ("19", "Disposable Email Detector",     "email"),
    ("20", "SMTP Verify & Banner",          "email"),
    ("21", "Email Permutator",              "email"),
    ("22", "Hunter.io Email Finder",        "email"),
    # ── PHONE ─────────────────────────────────
    ("23", "Phone Number Lookup",           "phone"),
    ("24", "Carrier & Line Type",           "phone"),
    # ── SOCIAL MEDIA ──────────────────────────
    ("25", "Username OSINT (30+ sites)",    "social"),
    ("26", "GitHub User Recon",             "social"),
    ("27", "Reddit User Analyzer",          "social"),
    ("28", "Twitter/X Profile Lookup",      "social"),
    ("29", "Pastebin Search",               "social"),
    # ── MALWARE & THREAT ──────────────────────
    ("30", "VirusTotal Scan",               "threat"),
    ("31", "Malware Hash Lookup",           "threat"),
    ("32", "Phishing URL Detector",         "threat"),
    ("33", "Threat Intel Feed",             "threat"),
    ("34", "CVE Vulnerability Search",      "threat"),
    ("35", "Exploit-DB Search",             "threat"),
    # ── CRYPTO ────────────────────────────────
    ("36", "Bitcoin Address Lookup",        "crypto"),
    ("37", "Ethereum Address Lookup",       "crypto"),
    ("38", "Blockchain TX Analyzer",        "crypto"),
    # ── FILES & METADATA ──────────────────────
    ("39", "File Hash Generator",           "files"),
    ("40", "Metadata Extractor",            "files"),
    ("41", "Base64 / Hex Decoder",          "files"),
    # ── PEOPLE ────────────────────────────────
    ("42", "Reverse Image Search",          "people"),
    ("43", "Public Records Search",         "people"),
    # ── UTILITIES ─────────────────────────────
    ("44", "Password Strength Analyzer",    "utils"),
    ("45", "Dork Generator",                "utils"),
    ("46", "Report Generator",              "utils"),
]

CATEGORY_COLORS = {
    "network": Fore.CYAN,
    "domain":  Fore.YELLOW,
    "email":   Fore.MAGENTA,
    "phone":   Fore.BLUE + Style.BRIGHT,
    "social":  Fore.GREEN + Style.BRIGHT,
    "threat":  Fore.RED + Style.BRIGHT,
    "crypto":  Fore.YELLOW + Style.BRIGHT,
    "files":   Fore.WHITE,
    "people":  Fore.MAGENTA + Style.BRIGHT,
    "utils":   Fore.CYAN + Style.BRIGHT,
}

CATEGORY_LABELS = {
    "network": "NETWORK & IP",
    "domain":  "DOMAIN & DNS",
    "email":   "EMAIL",
    "phone":   "PHONE",
    "social":  "SOCIAL MEDIA",
    "threat":  "MALWARE & THREAT",
    "crypto":  "CRYPTO",
    "files":   "FILES & METADATA",
    "people":  "PEOPLE",
    "utils":   "UTILITIES",
}

# ─────────────────────────────────────────────
#  MENU
# ─────────────────────────────────────────────
def print_menu():
    cols = os.get_terminal_size().columns
    print(Fore.GREEN + "═" * cols)
    title = "◈  gazelsec panel  ◈"
    print(Fore.GREEN + Style.BRIGHT + title.center(cols))
    print(Fore.GREEN + "═" * cols)
    print()

    from collections import OrderedDict
    groups = OrderedDict()
    for num, name, cat in MODULES:
        groups.setdefault(cat, []).append((num, name))

    for cat, items in groups.items():
        label = CATEGORY_LABELS.get(cat, cat.upper())
        color = CATEGORY_COLORS.get(cat, Fore.WHITE)

        print(Fore.GREEN + Style.BRIGHT + f"  {label}")

        i = 0
        while i < len(items):
            num, name = items[i]
            if i + 1 < len(items):
                num2, name2 = items[i + 1]
                line = (Fore.GREEN + "  " + Style.BRIGHT + f"[{num}]" +
                        Style.RESET_ALL + color + f" {name:<36}" +
                        Fore.GREEN + Style.BRIGHT + f"[{num2}]" +
                        Style.RESET_ALL + color + f" {name2}")
                print(line)
                i += 2
            else:
                print(Fore.GREEN + "  " + Style.BRIGHT + f"[{num}]" +
                      Style.RESET_ALL + color + f" {name}")
                i += 1
        print()

    print(Fore.GREEN + "═" * cols)
    print(Fore.CYAN + "  [00] " + Fore.WHITE + "Exit" +
          Fore.GREEN + "   |   " +
          Fore.CYAN + "[99] " + Fore.WHITE + "API Keys" +
          Fore.GREEN + "   |   " +
          Fore.CYAN + "[98] " + Fore.WHITE + "Clear")
    print(Fore.GREEN + "═" * cols)
    print()

# ─────────────────────────────────────────────
#  SETTINGS
# ─────────────────────────────────────────────
def settings_menu():
    from utils.helpers import load_cfg, save_cfg
    os.system("cls" if os.name == "nt" else "clear")
    print_banner()
    cols = os.get_terminal_size().columns
    print(Fore.GREEN + "═" * cols)
    print(Fore.GREEN + Style.BRIGHT + "  ◈  API KEY MANAGER".center(cols))
    print(Fore.GREEN + "═" * cols)
    print()

    cfg = load_cfg()
    keys = [
        ("shodan_api_key",       "Shodan",         "https://account.shodan.io"),
        ("virustotal_api_key",   "VirusTotal",     "https://www.virustotal.com/gui/my-apikey"),
        ("hunter_api_key",       "Hunter.io",      "https://hunter.io/api-keys"),
        ("ipinfo_token",         "IPInfo",         "https://ipinfo.io/account/token"),
        ("abuseipdb_api_key",    "AbuseIPDB",      "https://www.abuseipdb.com/account/api"),
        ("numverify_api_key",    "NumVerify",      "https://numverify.com/dashboard"),
        ("haveibeenpwned_key",   "HaveIBeenPwned", "https://haveibeenpwned.com/API/Key"),
        ("censys_api_id",        "Censys ID",      "https://search.censys.io/account"),
        ("censys_api_secret",    "Censys Secret",  "https://search.censys.io/account"),
        ("securitytrails_key",   "SecurityTrails", "https://securitytrails.com/app/account/credentials"),
        ("emailrep_key",         "EmailRep",       "https://emailrep.io/key"),
        ("greynoise_key",        "GreyNoise",      "https://viz.greynoise.io/account/api-key"),
        ("urlscan_key",          "URLScan.io",     "https://urlscan.io/user/profile/"),
    ]

    for i, (key, label, url) in enumerate(keys, 1):
        val = cfg.get(key, "NOT SET")
        masked = val[:6] + "..." + val[-4:] if len(val) > 12 and "YOUR_" not in val else "NOT SET"
        status = Fore.GREEN + "✔" if "YOUR_" not in val and val != "NOT SET" else Fore.RED + "✘"
        print(f"  {status} {Fore.CYAN}[{i:02d}]{Fore.WHITE} {label:<18} {Fore.YELLOW}{masked:<25} {Fore.WHITE}{url}")

    print()
    choice = input(Fore.CYAN + "  Key numarası gir (0 = geri): ").strip()
    if choice == "0":
        return
    try:
        idx = int(choice) - 1
        if 0 <= idx < len(keys):
            key, label, _ = keys[idx]
            new_val = input(Fore.CYAN + f"  {label} için yeni değer: ").strip()
            if new_val:
                cfg[key] = new_val
                save_cfg(cfg)
                print(Fore.GREEN + f"  ✔ {label} güncellendi!")
                time.sleep(1)
    except:
        pass

# ─────────────────────────────────────────────
#  DISPATCHER
# ─────────────────────────────────────────────
def dispatch(choice):
    from modules.network       import (ip_lookup, reverse_ip, port_scanner, shodan_search,
                                       abuseipdb_check, traceroute, asn_lookup, ssl_inspector)
    from modules.domain        import (whois_lookup, dns_analyzer, subdomain_enum,
                                       http_headers, web_tech_detect, wayback_lookup, zone_transfer)
    from modules.email_modules import (email_full_recon, hibp_check, email_header_analyzer,
                                       disposable_email_check, smtp_verify, email_permutator,
                                       hunter_email_finder)
    from modules.phone_modules import phone_lookup, carrier_info
    from modules.social        import (username_osint, github_recon, reddit_analyzer,
                                       twitter_lookup, pastebin_search)
    from modules.threat        import (virustotal_scan, malware_hash_lookup, phishing_detector,
                                       threat_intel_feed, cve_search, exploitdb_search)
    from modules.crypto_modules import bitcoin_lookup, ethereum_lookup, blockchain_tx
    from modules.files_modules  import file_hash_generator, metadata_extractor, decoder
    from modules.people_modules import reverse_image_search, public_records
    from modules.utils_modules  import password_analyzer, dork_generator, report_generator

    dispatch_map = {
        "01": ip_lookup,            "02": reverse_ip,           "03": port_scanner,
        "04": shodan_search,        "05": abuseipdb_check,      "06": traceroute,
        "07": asn_lookup,           "08": ssl_inspector,        "09": whois_lookup,
        "10": dns_analyzer,         "11": subdomain_enum,       "12": http_headers,
        "13": web_tech_detect,      "14": wayback_lookup,       "15": zone_transfer,
        "16": email_full_recon,     "17": hibp_check,           "18": email_header_analyzer,
        "19": disposable_email_check,"20": smtp_verify,         "21": email_permutator,
        "22": hunter_email_finder,  "23": phone_lookup,         "24": carrier_info,
        "25": username_osint,       "26": github_recon,         "27": reddit_analyzer,
        "28": twitter_lookup,       "29": pastebin_search,      "30": virustotal_scan,
        "31": malware_hash_lookup,  "32": phishing_detector,    "33": threat_intel_feed,
        "34": cve_search,           "35": exploitdb_search,     "36": bitcoin_lookup,
        "37": ethereum_lookup,      "38": blockchain_tx,        "39": file_hash_generator,
        "40": metadata_extractor,   "41": decoder,              "42": reverse_image_search,
        "43": public_records,       "44": password_analyzer,    "45": dork_generator,
        "46": report_generator,
    }

    key = choice.zfill(2)
    func = dispatch_map.get(key)
    if func:
        func()
    else:
        print(Fore.RED + f"  [!] Geçersiz seçim: {choice}")

# ─────────────────────────────────────────────
#  MAIN
# ─────────────────────────────────────────────
def main():
    matrix_rain(duration=3)
    matrix_to_banner()   # yavaş geçiş: matrix solar → gazelsecc5 belirir

    while True:
        print_menu()
        try:
            choice = input(Fore.GREEN + Style.BRIGHT + "  gazelsec~# " + Fore.WHITE).strip()
        except (KeyboardInterrupt, EOFError):
            print(Fore.GREEN + "\n\n  Çıkılıyor...\n")
            break

        if choice == "00" or choice.lower() in ["exit", "quit", "q"]:
            print(Fore.GREEN + "\n  Çıkılıyor...\n")
            break
        elif choice == "99":
            settings_menu()
            print_banner()
        elif choice == "98":
            os.system("cls" if os.name == "nt" else "clear")
            print_banner()
        else:
            try:
                dispatch(choice)
            except KeyboardInterrupt:
                print(Fore.YELLOW + "\n  [!] Modül durduruldu.")
            input(Fore.GREEN + "\n  Menüye dönmek için Enter'a bas...")
            os.system("cls" if os.name == "nt" else "clear")
            print_banner()

if __name__ == "__main__":
    main()
