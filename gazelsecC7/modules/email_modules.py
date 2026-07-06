#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Email Modules - Güçlendirilmiş"""

import re
import smtplib
import socket
import requests
import dns.resolver
from colorama import Fore, Style
from utils.helpers import print_error, print_info, separator, get_cfg

# ── 16: Email Full Recon (ANA MODÜL) ─────────────────────────────────────────
def email_full_recon():
    print_info("Email Full Recon")
    email = input(Fore.CYAN + "  Email adresi gir: ").strip().lower()
    if "@" not in email:
        print_error("Geçersiz email formatı.")
        return

    domain = email.split("@")[1]
    separator()

    # ── 1. Format kontrolü
    pattern = r'^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$'
    valid = bool(re.match(pattern, email))
    print(Fore.GREEN + "  [FORMAT]")
    print(Fore.WHITE + f"    Email       : {email}")
    print(Fore.WHITE + f"    Domain      : {domain}")
    print((Fore.GREEN + "    Format      : ✔ Geçerli") if valid else (Fore.RED + "    Format      : ✘ Geçersiz"))
    print()

    # ── 2. MX kayıtları
    print(Fore.GREEN + "  [MX KAYITLARI]")
    mx_hosts = []
    try:
        mx_records = dns.resolver.resolve(domain, "MX", lifetime=5)
        for mx in sorted(mx_records, key=lambda r: r.preference):
            host = str(mx.exchange).rstrip(".")
            pref = mx.preference
            mx_hosts.append(host)
            print(Fore.WHITE + f"    ✔ {host:<40} (öncelik: {pref})")
        # Mail provider tespiti
        provider = "Bilinmiyor"
        mx_str = " ".join(mx_hosts).lower()
        if "google" in mx_str or "gmail" in mx_str:
            provider = "Google / Gmail"
        elif "outlook" in mx_str or "microsoft" in mx_str or "hotmail" in mx_str:
            provider = "Microsoft / Outlook"
        elif "yahoo" in mx_str:
            provider = "Yahoo"
        elif "protonmail" in mx_str:
            provider = "ProtonMail"
        elif "zoho" in mx_str:
            provider = "Zoho Mail"
        elif "mailchimp" in mx_str or "mandrillapp" in mx_str:
            provider = "Mailchimp / Mandrill"
        elif "sendgrid" in mx_str:
            provider = "SendGrid"
        elif "amazonses" in mx_str:
            provider = "Amazon SES"
        print(Fore.CYAN + f"    Provider    : {provider}")
    except Exception as e:
        print(Fore.RED + f"    ✘ MX kaydı bulunamadı: {e}")
    print()

    # ── 3. DNS kayıtları (SPF, DMARC, DKIM)
    print(Fore.GREEN + "  [EMAIL GÜVENLİK KAYITLARI]")
    # SPF
    try:
        txt = dns.resolver.resolve(domain, "TXT", lifetime=5)
        spf_found = False
        for r in txt:
            val = str(r)
            if "v=spf1" in val:
                print(Fore.GREEN + f"    ✔ SPF      : {val[:80]}")
                spf_found = True
        if not spf_found:
            print(Fore.RED + "    ✘ SPF      : Bulunamadı")
    except:
        print(Fore.RED + "    ✘ SPF      : Sorgu başarısız")

    # DMARC
    try:
        dmarc = dns.resolver.resolve(f"_dmarc.{domain}", "TXT", lifetime=5)
        for r in dmarc:
            val = str(r)
            if "v=DMARC1" in val:
                print(Fore.GREEN + f"    ✔ DMARC    : {val[:80]}")
    except:
        print(Fore.RED + "    ✘ DMARC    : Bulunamadı")

    # DKIM (common selectors)
    dkim_found = False
    for selector in ["default", "google", "mail", "k1", "s1", "s2", "dkim"]:
        try:
            dns.resolver.resolve(f"{selector}._domainkey.{domain}", "TXT", lifetime=3)
            print(Fore.GREEN + f"    ✔ DKIM     : Selector '{selector}' mevcut")
            dkim_found = True
            break
        except:
            pass
    if not dkim_found:
        print(Fore.YELLOW + "    ? DKIM     : Yaygın selector'lar bulunamadı")
    print()

    # ── 4. Disposable kontrol
    print(Fore.GREEN + "  [DİSPOSABLE KONTROL]")
    try:
        r = requests.get(f"https://open.kickbox.com/v1/disposable/{domain}", timeout=8)
        disposable = r.json().get("disposable", False)
        if disposable:
            print(Fore.RED + "    ✘ Tek kullanımlık / geçici email!")
        else:
            print(Fore.GREEN + "    ✔ Gerçek email servisi")
    except:
        print(Fore.YELLOW + "    ? Kontrol edilemedi")
    print()

    # ── 5. EmailRep skoru
    print(Fore.GREEN + "  [EMAIL REPÜTASYONu]")
    api_key = get_cfg("emailrep_key")
    headers = {"Key": api_key} if api_key and "YOUR_" not in api_key else {}
    try:
        r = requests.get(f"https://emailrep.io/{email}", headers=headers, timeout=10)
        data = r.json()
        rep = data.get("reputation", "unknown")
        suspicious = data.get("suspicious", False)
        refs = data.get("references", 0)
        rep_color = Fore.GREEN if rep == "high" else (Fore.YELLOW if rep == "medium" else Fore.RED)
        print(rep_color + f"    Reputation  : {rep.upper()}")
        print((Fore.RED + "    Suspicious  : ✘ ŞÜPHELI!") if suspicious else (Fore.GREEN + "    Suspicious  : ✔ Temiz"))
        print(Fore.WHITE + f"    References  : {refs}")
        details = data.get("details", {})
        for k, v in list(details.items())[:6]:
            print(Fore.WHITE + f"    {k:<28}: {v}")
    except:
        print(Fore.YELLOW + "    ? EmailRep erişilemedi (API key ekle [99])")
    print()

    # ── 6. SMTP doğrulama
    print(Fore.GREEN + "  [SMTP DOĞRULAMA]")
    if mx_hosts:
        try:
            with smtplib.SMTP(mx_hosts[0], 25, timeout=8) as smtp:
                smtp.ehlo("verify.local")
                smtp.mail("check@verify.local")
                code, msg = smtp.rcpt(email)
                if code == 250:
                    print(Fore.GREEN + "    ✔ Email teslim edilebilir (SMTP 250)")
                elif code == 550:
                    print(Fore.RED + "    ✘ Email mevcut değil (SMTP 550)")
                else:
                    print(Fore.YELLOW + f"    ? SMTP kodu: {code} - {msg.decode()[:60]}")
        except smtplib.SMTPConnectError:
            print(Fore.YELLOW + "    ? SMTP bağlantısı reddedildi (port 25 kapalı)")
        except Exception as e:
            print(Fore.YELLOW + f"    ? SMTP doğrulanamadı: {str(e)[:60]}")
    else:
        print(Fore.RED + "    ✘ MX kaydı olmadığı için SMTP atlandı")
    print()

    # ── 7. HaveIBeenPwned
    print(Fore.GREEN + "  [VERİ İHLALİ KONTROLÜ]")
    api_key = get_cfg("haveibeenpwned_key")
    if api_key and "YOUR_" not in api_key:
        try:
            headers = {"hibp-api-key": api_key, "user-agent": "gazelsec-osint"}
            r = requests.get(
                f"https://haveibeenpwned.com/api/v3/breachedaccount/{email}?truncateResponse=false",
                headers=headers, timeout=10
            )
            if r.status_code == 404:
                print(Fore.GREEN + "    ✔ Hiçbir veri ihlalinde bulunamadı")
            elif r.status_code == 200:
                breaches = r.json()
                print(Fore.RED + Style.BRIGHT + f"    ⚠ {len(breaches)} ihlalde bulundu!")
                for b in breaches[:5]:
                    classes = ", ".join(b.get("DataClasses", [])[:4])
                    print(Fore.WHITE + f"      • {b.get('Name',''):<25} {b.get('BreachDate','')}  [{classes}]")
                if len(breaches) > 5:
                    print(Fore.YELLOW + f"      ... ve {len(breaches)-5} tane daha")
            else:
                print(Fore.YELLOW + f"    ? HTTP {r.status_code}")
        except Exception as e:
            print(Fore.YELLOW + f"    ? Hata: {str(e)[:60]}")
    else:
        print(Fore.YELLOW + "    ? HIBP API key gerekli ([99] Settings)")
    print()

    # ── 8. Hunter.io
    print(Fore.GREEN + "  [HUNTER.IO DOĞRULAMA]")
    hunter_key = get_cfg("hunter_api_key")
    if hunter_key and "YOUR_" not in hunter_key:
        try:
            r = requests.get(
                f"https://api.hunter.io/v2/email-verifier?email={email}&api_key={hunter_key}",
                timeout=10
            )
            data = r.json().get("data", {})
            status = data.get("status", "")
            score  = data.get("score", "")
            result = data.get("result", "")
            s_color = Fore.GREEN if result == "deliverable" else (Fore.RED if result == "undeliverable" else Fore.YELLOW)
            print(s_color + f"    Sonuç       : {result.upper()}")
            print(Fore.WHITE + f"    Durum       : {status}")
            print(Fore.WHITE + f"    Skor        : {score}/100")
            for field in ["smtp_server","smtp_check","accept_all","block","disposable","webmail"]:
                val = data.get(field)
                if val is not None:
                    print(Fore.WHITE + f"    {field:<20}: {val}")
        except Exception as e:
            print(Fore.YELLOW + f"    ? Hata: {str(e)[:60]}")
    else:
        print(Fore.YELLOW + "    ? Hunter.io API key gerekli ([99] Settings)")

    separator()

# ── 17: HaveIBeenPwned (standalone) ──────────────────────────────────────────
def hibp_check():
    print_info("Email Breach Check - HaveIBeenPwned")
    email = input(Fore.CYAN + "  Email adresi gir: ").strip()
    api_key = get_cfg("haveibeenpwned_key")
    if not api_key or "YOUR_" in api_key:
        print_error("HaveIBeenPwned API key gerekli. [99] Settings'ten ekle.")
        return
    try:
        headers = {"hibp-api-key": api_key, "user-agent": "gazelsec-osint"}
        r = requests.get(
            f"https://haveibeenpwned.com/api/v3/breachedaccount/{email}?truncateResponse=false",
            headers=headers, timeout=15
        )
        separator()
        if r.status_code == 404:
            print(Fore.GREEN + "  ✔ Hiçbir veri ihlalinde bulunamadı.")
        elif r.status_code == 200:
            breaches = r.json()
            print(Fore.RED + Style.BRIGHT + f"  ⚠ {len(breaches)} ihlalde bulundu!\n")
            for b in breaches:
                print(Fore.RED   + f"  ◈ {b.get('Name','')}")
                print(Fore.WHITE + f"    Domain    : {b.get('Domain','')}")
                print(Fore.WHITE + f"    Tarih     : {b.get('BreachDate','')}")
                print(Fore.WHITE + f"    Hesap     : {b.get('PwnCount',0):,}")
                classes = ", ".join(b.get("DataClasses", [])[:5])
                print(Fore.YELLOW+ f"    Veri      : {classes}")
                print()
        else:
            print_error(f"HTTP {r.status_code}")
        separator()
    except Exception as e:
        print_error(str(e))

# ── 18: Email Header Analyzer ─────────────────────────────────────────────────
def email_header_analyzer():
    print_info("Email Header Analyzer")
    print(Fore.YELLOW + "  Email header'larını yapıştır (bitince 2 kez Enter):")
    lines = []
    empty_count = 0
    while True:
        line = input()
        if line == "":
            empty_count += 1
            if empty_count >= 2:
                break
        else:
            empty_count = 0
        lines.append(line)
    headers_raw = "\n".join(lines)
    separator()

    patterns = {
        "From":             r"^From:\s*(.+)",
        "To":               r"^To:\s*(.+)",
        "Subject":          r"^Subject:\s*(.+)",
        "Date":             r"^Date:\s*(.+)",
        "Message-ID":       r"^Message-ID:\s*(.+)",
        "Reply-To":         r"^Reply-To:\s*(.+)",
        "X-Originating-IP": r"X-Originating-IP:\s*\[?([0-9.]+)\]?",
        "X-Mailer":         r"X-Mailer:\s*(.+)",
        "Received-SPF":     r"Received-SPF:\s*(.+)",
        "DKIM-Signature":   r"(DKIM-Signature:)",
        "ARC-Seal":         r"(ARC-Seal:)",
    }
    for label, pat in patterns.items():
        m = re.search(pat, headers_raw, re.MULTILINE | re.IGNORECASE)
        if m:
            val = m.group(1).strip() if m.lastindex else "Mevcut"
            print(Fore.GREEN + f"  {label:<25}" + Fore.WHITE + f": {val[:100]}")

    # IP'leri çıkar
    ips = list(set(re.findall(r'\b(?:\d{1,3}\.){3}\d{1,3}\b', headers_raw)))
    if ips:
        print(Fore.YELLOW + "\n  Header'larda bulunan IP'ler:")
        for ip in ips[:10]:
            print(Fore.WHITE + f"    • {ip}")
    separator()

# ── 19: Disposable Email Detector ────────────────────────────────────────────
def disposable_email_check():
    print_info("Disposable Email Detector")
    email = input(Fore.CYAN + "  Email adresi gir: ").strip()
    domain = email.split("@")[-1] if "@" in email else email
    try:
        r = requests.get(f"https://open.kickbox.com/v1/disposable/{domain}", timeout=10)
        data = r.json()
        separator()
        disposable = data.get("disposable", False)
        print(Fore.GREEN + "  Domain      : " + Fore.WHITE + domain)
        if disposable:
            print(Fore.RED + Style.BRIGHT + "  Sonuç       : ✘ TEK KULLANIMLIK / GEÇİCİ EMAIL!")
        else:
            print(Fore.GREEN + "  Sonuç       : ✔ Gerçek email servisi")
        separator()
    except Exception as e:
        print_error(str(e))

# ── 20: SMTP Verify & Banner ──────────────────────────────────────────────────
def smtp_verify():
    print_info("SMTP Verify & Banner")
    print(Fore.YELLOW + "  [1] Email doğrula  [2] Mail server banner al")
    choice = input(Fore.CYAN + "  Seç: ").strip()
    separator()

    if choice == "1":
        email = input(Fore.CYAN + "  Email adresi: ").strip()
        domain = email.split("@")[-1]
        try:
            mx = dns.resolver.resolve(domain, "MX", lifetime=5)
            mx_host = str(sorted(mx, key=lambda r: r.preference)[0].exchange).rstrip(".")
            print(Fore.YELLOW + f"  MX: {mx_host}")
            with smtplib.SMTP(mx_host, 25, timeout=10) as smtp:
                smtp.ehlo("verify.local")
                smtp.mail("check@verify.local")
                code, msg = smtp.rcpt(email)
                msg_str = msg.decode() if isinstance(msg, bytes) else str(msg)
                if code == 250:
                    print(Fore.GREEN + f"  ✔ Teslim edilebilir (250)")
                elif code == 550:
                    print(Fore.RED + f"  ✘ Mevcut değil (550)")
                else:
                    print(Fore.YELLOW + f"  ? Kod {code}: {msg_str[:80]}")
        except Exception as e:
            print_error(str(e))

    else:
        target = input(Fore.CYAN + "  Mail server hostname/IP: ").strip()
        port   = int(input(Fore.CYAN + "  Port (varsayılan 25): ").strip() or "25")
        try:
            with smtplib.SMTP(target, port, timeout=10) as smtp:
                banner = smtp.getwelcome()
                banner = banner.decode() if isinstance(banner, bytes) else str(banner)
                print(Fore.GREEN + "  Banner      : " + Fore.WHITE + banner)
                smtp.ehlo("test.local")
                print(Fore.YELLOW + "\n  ESMTP Özellikleri:")
                for feat in smtp.esmtp_features:
                    print(Fore.WHITE + f"    • {feat}: {smtp.esmtp_features[feat]}")
        except Exception as e:
            print_error(str(e))
    separator()

# ── 21: Email Permutator ──────────────────────────────────────────────────────
def email_permutator():
    print_info("Email Permutator")
    first  = input(Fore.CYAN + "  Ad    : ").strip().lower()
    last   = input(Fore.CYAN + "  Soyad : ").strip().lower()
    domain = input(Fore.CYAN + "  Domain: ").strip().lower()
    separator()
    f, l = first, last
    fi = f[0] if f else ""
    li = l[0] if l else ""
    perms = [
        f"{f}@{domain}", f"{l}@{domain}",
        f"{f}.{l}@{domain}", f"{l}.{f}@{domain}",
        f"{fi}{l}@{domain}", f"{f}{li}@{domain}",
        f"{fi}.{l}@{domain}", f"{f}.{li}@{domain}",
        f"{f}_{l}@{domain}", f"{l}_{f}@{domain}",
        f"{f}-{l}@{domain}", f"{l}-{f}@{domain}",
        f"{fi}{li}@{domain}", f"{f}{l}@{domain}",
        f"{l}{f}@{domain}",
        f"contact@{domain}", f"info@{domain}",
        f"admin@{domain}", f"support@{domain}",
        f"hello@{domain}", f"mail@{domain}",
    ]
    print(Fore.GREEN + f"  {len(perms)} permütasyon üretildi:\n")
    for p in perms:
        print(Fore.WHITE + f"    • {p}")
    separator()

# ── 22: Hunter.io Email Finder ────────────────────────────────────────────────
def hunter_email_finder():
    print_info("Hunter.io Email Finder")
    domain = input(Fore.CYAN + "  Şirket domain'i gir: ").strip()
    api_key = get_cfg("hunter_api_key")
    if not api_key or "YOUR_" in api_key:
        print_error("Hunter.io API key gerekli. [99] Settings'ten ekle.")
        return
    try:
        r = requests.get(
            f"https://api.hunter.io/v2/domain-search?domain={domain}&api_key={api_key}",
            timeout=15
        )
        data = r.json().get("data", {})
        separator()
        print(Fore.GREEN + "  Domain       : " + Fore.WHITE + str(data.get("domain", "")))
        print(Fore.GREEN + "  Organizasyon : " + Fore.WHITE + str(data.get("organization", "")))
        print(Fore.GREEN + "  Pattern      : " + Fore.WHITE + str(data.get("pattern", "")))
        emails = data.get("emails", [])
        print(Fore.GREEN + "  Toplam Email : " + Fore.WHITE + str(len(emails)))
        print(Fore.YELLOW + "\n  Bulunan Emailler:")
        for em in emails[:20]:
            addr = em.get("value", "")
            conf = em.get("confidence", "")
            name = f"{em.get('first_name','')} {em.get('last_name','')}".strip()
            pos  = em.get("position", "")
            print(Fore.WHITE + f"    • {addr:<40} {name:<25} {pos:<20} %{conf}")
        separator()
    except Exception as e:
        print_error(str(e))
