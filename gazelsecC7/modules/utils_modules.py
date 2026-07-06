#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Utility Modules"""

import os
import re
import json
import hashlib
import requests
from datetime import datetime
from colorama import Fore, Style
from utils.helpers import print_error, print_info, separator

# ── 58: Password Strength Analyzer ───────────────────────────────────────────
def password_analyzer():
    print_info("Password Strength Analyzer")
    import getpass
    password = getpass.getpass(Fore.CYAN + "  Enter password (hidden): ")
    separator()
    length = len(password)
    has_upper  = bool(re.search(r'[A-Z]', password))
    has_lower  = bool(re.search(r'[a-z]', password))
    has_digit  = bool(re.search(r'\d', password))
    has_special= bool(re.search(r'[!@#$%^&*()_+\-=\[\]{};\':"\\|,.<>\/?]', password))
    has_space  = ' ' in password

    score = 0
    if length >= 8:  score += 1
    if length >= 12: score += 1
    if length >= 16: score += 1
    if has_upper:    score += 1
    if has_lower:    score += 1
    if has_digit:    score += 1
    if has_special:  score += 1

    strength_map = {
        0: (Fore.RED,    "VERY WEAK"),
        1: (Fore.RED,    "VERY WEAK"),
        2: (Fore.RED,    "WEAK"),
        3: (Fore.YELLOW, "FAIR"),
        4: (Fore.YELLOW, "MODERATE"),
        5: (Fore.GREEN,  "STRONG"),
        6: (Fore.GREEN,  "STRONG"),
        7: (Fore.GREEN + Style.BRIGHT, "VERY STRONG"),
    }
    color, label = strength_map.get(score, (Fore.WHITE, "UNKNOWN"))

    print(Fore.GREEN + "  Length      : " + Fore.WHITE + str(length))
    print(Fore.GREEN + "  Uppercase   : " + (Fore.GREEN + "✔" if has_upper  else Fore.RED + "✘"))
    print(Fore.GREEN + "  Lowercase   : " + (Fore.GREEN + "✔" if has_lower  else Fore.RED + "✘"))
    print(Fore.GREEN + "  Digits      : " + (Fore.GREEN + "✔" if has_digit  else Fore.RED + "✘"))
    print(Fore.GREEN + "  Special     : " + (Fore.GREEN + "✔" if has_special else Fore.RED + "✘"))
    print(Fore.GREEN + "  Score       : " + Fore.WHITE + f"{score}/7")
    print(Fore.GREEN + "  Strength    : " + color + Style.BRIGHT + label)

    # Check HIBP pwned passwords
    sha1 = hashlib.sha1(password.encode()).hexdigest().upper()
    prefix, suffix = sha1[:5], sha1[5:]
    try:
        r = requests.get(f"https://api.pwnedpasswords.com/range/{prefix}", timeout=10)
        hashes = {line.split(":")[0]: int(line.split(":")[1]) for line in r.text.strip().split("\r\n")}
        if suffix in hashes:
            count = hashes[suffix]
            print(Fore.RED + Style.BRIGHT + f"\n  ⚠ PWNED! This password appeared {count:,} times in data breaches!")
        else:
            print(Fore.GREEN + "\n  ✔ Not found in known data breaches (HaveIBeenPwned)")
    except:
        pass
    separator()

# ── 59: Dork Generator ────────────────────────────────────────────────────────
def dork_generator():
    print_info("Google / Bing Dork Generator")
    print(Fore.YELLOW + "  [1] Domain/Site Recon")
    print(Fore.YELLOW + "  [2] File Type Search")
    print(Fore.YELLOW + "  [3] Login Pages")
    print(Fore.YELLOW + "  [4] Exposed Cameras")
    print(Fore.YELLOW + "  [5] Database Files")
    print(Fore.YELLOW + "  [6] Email Harvesting")
    print(Fore.YELLOW + "  [7] Custom Dork Builder")
    choice = input(Fore.CYAN + "  Choose: ").strip()
    target = input(Fore.CYAN + "  Enter target (domain/keyword): ").strip()
    separator()

    dorks = []
    if choice == "1":
        dorks = [
            f"site:{target}",
            f"site:{target} inurl:admin",
            f"site:{target} inurl:login",
            f"site:{target} inurl:wp-admin",
            f"site:{target} inurl:config",
            f"site:{target} filetype:pdf",
            f"site:{target} filetype:xls",
            f"site:{target} filetype:sql",
            f"site:{target} \"index of\"",
            f"site:{target} intitle:\"index of\"",
            f"site:{target} intext:password",
            f"site:{target} intext:username",
            f"site:{target} intext:\"error\"",
            f"related:{target}",
            f"link:{target}",
        ]
    elif choice == "2":
        for ft in ["pdf","xls","xlsx","doc","docx","txt","sql","env","log","bak","conf","config","xml","json"]:
            dorks.append(f"site:{target} filetype:{ft}")
    elif choice == "3":
        dorks = [
            f"site:{target} inurl:login",
            f"site:{target} inurl:signin",
            f"site:{target} inurl:admin",
            f"site:{target} inurl:dashboard",
            f"site:{target} intitle:login",
            f"site:{target} intitle:\"admin panel\"",
            f"site:{target} inurl:wp-login",
            f"site:{target} inurl:phpmyadmin",
        ]
    elif choice == "4":
        dorks = [
            "inurl:\"view/index.shtml\"",
            "inurl:\"ViewerFrame?Mode=\"",
            "intitle:\"Live View / - AXIS\"",
            "inurl:\"axis-cgi/jpg\"",
            "intitle:\"webcamXP 5\"",
            "inurl:\"CgiStart?page=\"",
            "intitle:\"IP Camera\" inurl:\"/view\"",
        ]
    elif choice == "5":
        dorks = [
            f"site:{target} filetype:sql",
            f"site:{target} filetype:db",
            f"site:{target} filetype:mdb",
            f"site:{target} inurl:backup",
            f"site:{target} inurl:dump",
            f"site:{target} \"mysql_connect\"",
            f"site:{target} \"DB_PASSWORD\"",
        ]
    elif choice == "6":
        dorks = [
            f"site:{target} intext:\"@{target}\"",
            f"site:{target} filetype:pdf intext:email",
            f"\"@{target}\" filetype:xls",
            f"\"@{target}\" filetype:csv",
            f"\"@{target}\" site:linkedin.com",
        ]
    else:
        operator = input(Fore.CYAN + "  Enter dork operator (site/inurl/intitle/intext/filetype): ").strip()
        value    = input(Fore.CYAN + "  Enter value: ").strip()
        dorks    = [f"{operator}:{value} {target}"]

    print(Fore.YELLOW + f"  Generated {len(dorks)} dorks:\n")
    for d in dorks:
        encoded = requests.utils.quote(d)
        google = f"https://www.google.com/search?q={encoded}"
        print(Fore.GREEN + f"  Dork  : " + Fore.WHITE + d)
        print(Fore.CYAN  + f"  Google: {google}\n")
    separator()

# ── 60: Report Generator ──────────────────────────────────────────────────────
def report_generator():
    print_info("Report Generator (HTML / JSON)")
    print(Fore.YELLOW + "  [1] Generate HTML Report  [2] Generate JSON Report")
    choice = input(Fore.CYAN + "  Choose: ").strip()
    title  = input(Fore.CYAN + "  Report title: ").strip() or "BLACKOUT OSINT Report"
    target = input(Fore.CYAN + "  Target (domain/IP/email): ").strip()
    notes  = input(Fore.CYAN + "  Notes/findings: ").strip()

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    os.makedirs("reports", exist_ok=True)

    if choice == "2":
        report = {
            "tool": "BLACKOUT OSINT",
            "version": "1.0.0",
            "generated": datetime.now().isoformat(),
            "title": title,
            "target": target,
            "notes": notes,
        }
        fname = f"reports/report_{timestamp}.json"
        with open(fname, "w") as f:
            json.dump(report, f, indent=2)
        print(Fore.GREEN + f"\n  ✔ JSON report saved: {fname}")
    else:
        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>{title}</title>
<style>
  body {{ background:#0a0a0a; color:#00ff41; font-family:'Courier New',monospace; padding:30px; }}
  h1   {{ color:#00ff41; border-bottom:2px solid #00ff41; padding-bottom:10px; }}
  h2   {{ color:#00cc33; }}
  .box {{ background:#111; border:1px solid #00ff41; padding:15px; margin:15px 0; border-radius:5px; }}
  .label {{ color:#00cc33; font-weight:bold; }}
  .val   {{ color:#ffffff; }}
  .footer{{ color:#555; font-size:12px; margin-top:30px; border-top:1px solid #333; padding-top:10px; }}
</style>
</head>
<body>
<h1>🔍 {title}</h1>
<div class="box">
  <p><span class="label">Generated  :</span> <span class="val">{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</span></p>
  <p><span class="label">Tool       :</span> <span class="val">BLACKOUT OSINT v1.0.0</span></p>
  <p><span class="label">Target     :</span> <span class="val">{target}</span></p>
</div>
<h2>📋 Findings</h2>
<div class="box">
  <p class="val">{notes.replace(chr(10),'<br>')}</p>
</div>
<div class="footer">
  Generated by BLACKOUT OSINT | For authorized use only
</div>
</body>
</html>"""
        fname = f"reports/report_{timestamp}.html"
        with open(fname, "w", encoding="utf-8") as f:
            f.write(html)
        print(Fore.GREEN + f"\n  ✔ HTML report saved: {fname}")
    separator()
