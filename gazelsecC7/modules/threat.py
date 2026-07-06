#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Malware & Threat Intelligence Modules"""

import requests
import hashlib
import json
from colorama import Fore, Style
from utils.helpers import print_error, print_info, separator, get_cfg

# ── 40: VirusTotal URL/File/IP Scan ──────────────────────────────────────────
def virustotal_scan():
    print_info("VirusTotal URL / File Hash / IP Scan")
    api_key = get_cfg("virustotal_api_key")
    if api_key == "YOUR_VIRUSTOTAL_API_KEY":
        print_error("VirusTotal API key not configured.")
        return
    print(Fore.YELLOW + "  [1] URL  [2] File Hash  [3] IP  [4] Domain")
    choice = input(Fore.CYAN + "  Choose type: ").strip()
    target = input(Fore.CYAN + "  Enter value: ").strip()
    headers = {"x-apikey": api_key}
    try:
        import base64
        if choice == "1":
            url_id = base64.urlsafe_b64encode(target.encode()).decode().strip("=")
            r = requests.get(f"https://www.virustotal.com/api/v3/urls/{url_id}", headers=headers, timeout=15)
        elif choice == "2":
            r = requests.get(f"https://www.virustotal.com/api/v3/files/{target}", headers=headers, timeout=15)
        elif choice == "3":
            r = requests.get(f"https://www.virustotal.com/api/v3/ip_addresses/{target}", headers=headers, timeout=15)
        else:
            r = requests.get(f"https://www.virustotal.com/api/v3/domains/{target}", headers=headers, timeout=15)

        data = r.json().get("data",{}).get("attributes",{})
        stats = data.get("last_analysis_stats",{})
        separator()
        mal  = stats.get("malicious",0)
        sus  = stats.get("suspicious",0)
        harm = stats.get("harmless",0)
        undet= stats.get("undetected",0)
        total= mal + sus + harm + undet

        verdict_color = Fore.RED if mal > 0 else (Fore.YELLOW if sus > 0 else Fore.GREEN)
        verdict = "MALICIOUS" if mal > 0 else ("SUSPICIOUS" if sus > 0 else "CLEAN")
        print(Fore.GREEN + "  Target      : " + Fore.WHITE + target)
        print(Fore.GREEN + "  Verdict     : " + verdict_color + Style.BRIGHT + verdict)
        print(Fore.RED   + f"  Malicious   : {mal}/{total}")
        print(Fore.YELLOW+ f"  Suspicious  : {sus}/{total}")
        print(Fore.GREEN + f"  Harmless    : {harm}/{total}")
        print(Fore.WHITE + f"  Undetected  : {undet}/{total}")

        # Show malicious engines
        results = data.get("last_analysis_results",{})
        mal_engines = [(k,v) for k,v in results.items() if v.get("category") in ["malicious","suspicious"]]
        if mal_engines:
            print(Fore.RED + "\n  Flagged by:")
            for eng, res in mal_engines[:10]:
                print(Fore.WHITE + f"    • {eng:<25} {res.get('result','')}")
        separator()
    except Exception as e:
        print_error(str(e))

# ── 41: Malware Hash Lookup ───────────────────────────────────────────────────
def malware_hash_lookup():
    print_info("Malware Hash Lookup")
    hash_val = input(Fore.CYAN + "  Enter MD5/SHA1/SHA256 hash: ").strip()
    api_key  = get_cfg("virustotal_api_key")
    try:
        separator()
        # MalwareBazaar (no key needed)
        r = requests.post(
            "https://mb-api.abuse.ch/api/v1/",
            data={"query": "get_info", "hash": hash_val},
            timeout=15
        )
        data = r.json()
        if data.get("query_status") == "hash_not_found":
            print(Fore.GREEN + "  ✔ Hash not found in MalwareBazaar (likely clean)")
        else:
            info = data.get("data",[{}])[0]
            print(Fore.RED + Style.BRIGHT + "  ⚠ MALWARE FOUND in MalwareBazaar!\n")
            print(Fore.GREEN + "  SHA256      : " + Fore.WHITE + str(info.get("sha256_hash","")))
            print(Fore.GREEN + "  MD5         : " + Fore.WHITE + str(info.get("md5_hash","")))
            print(Fore.GREEN + "  File Name   : " + Fore.WHITE + str(info.get("file_name","")))
            print(Fore.GREEN + "  File Type   : " + Fore.WHITE + str(info.get("file_type","")))
            print(Fore.GREEN + "  File Size   : " + Fore.WHITE + str(info.get("file_size","")))
            print(Fore.GREEN + "  Signature   : " + Fore.RED   + str(info.get("signature","")))
            print(Fore.GREEN + "  First Seen  : " + Fore.WHITE + str(info.get("first_seen","")))
            tags = ", ".join(info.get("tags",[]))
            print(Fore.GREEN + "  Tags        : " + Fore.YELLOW + tags)

        # Also check VirusTotal if key available
        if api_key != "YOUR_VIRUSTOTAL_API_KEY":
            headers = {"x-apikey": api_key}
            r2 = requests.get(f"https://www.virustotal.com/api/v3/files/{hash_val}", headers=headers, timeout=15)
            vt = r2.json().get("data",{}).get("attributes",{})
            stats = vt.get("last_analysis_stats",{})
            mal = stats.get("malicious",0)
            total = sum(stats.values())
            print(Fore.YELLOW + f"\n  VirusTotal  : {mal}/{total} engines flagged")
        separator()
    except Exception as e:
        print_error(str(e))

# ── 42: Phishing URL Detector ─────────────────────────────────────────────────
def phishing_detector():
    print_info("Phishing URL Detector")
    url = input(Fore.CYAN + "  Enter URL to check: ").strip()
    try:
        separator()
        # Google Safe Browsing (no key needed for basic)
        # PhishTank
        r = requests.post(
            "https://checkurl.phishtank.com/checkurl/",
            data={"url": url, "format": "json", "app_key": ""},
            headers={"User-Agent": "phishtank/BLACKOUT-OSINT"},
            timeout=10
        )
        data = r.json()
        results = data.get("results",{})
        in_db   = results.get("in_database", False)
        valid   = results.get("valid", False)
        print(Fore.GREEN + "  URL         : " + Fore.WHITE + url)
        print(Fore.GREEN + "  In PhishTank: " + (Fore.RED + "YES - PHISHING!" if in_db else Fore.GREEN + "NO"))
        if in_db:
            print(Fore.GREEN + "  Verified    : " + Fore.WHITE + str(valid))
            print(Fore.GREEN + "  Detail URL  : " + Fore.CYAN  + str(results.get("phish_detail_page","")))
        separator()
    except Exception as e:
        print_error(str(e))

# ── 43: Threat Intelligence Feed ─────────────────────────────────────────────
def threat_intel_feed():
    print_info("Threat Intelligence Feed")
    separator()
    print(Fore.YELLOW + "  Fetching latest threat feeds...\n")
    feeds = [
        ("AlienVault OTX Pulses", "https://otx.alienvault.com/api/v1/pulses/subscribed?limit=5"),
        ("Abuse.ch URLhaus",      "https://urlhaus-api.abuse.ch/v1/urls/recent/limit/10/"),
    ]
    # URLhaus (no key needed)
    try:
        r = requests.post("https://urlhaus-api.abuse.ch/v1/urls/recent/", data={"limit": "10"}, timeout=10)
        data = r.json()
        urls = data.get("urls",[])
        print(Fore.RED + Style.BRIGHT + "  Recent Malicious URLs (URLhaus):\n")
        for u in urls[:10]:
            status = u.get("url_status","")
            threat = u.get("threat","")
            url    = u.get("url","")
            date   = u.get("date_added","")
            color  = Fore.RED if status == "online" else Fore.YELLOW
            print(color + f"  [{status.upper():<7}] " + Fore.WHITE + f"{url[:60]:<60} " + Fore.YELLOW + f"{threat}")
    except Exception as e:
        print_error(f"URLhaus: {e}")
    separator()

# ── 44: CVE Vulnerability Search ─────────────────────────────────────────────
def cve_search():
    print_info("CVE Vulnerability Search")
    query = input(Fore.CYAN + "  Enter CVE ID (e.g. CVE-2021-44228) or keyword: ").strip()
    try:
        if query.upper().startswith("CVE-"):
            r = requests.get(f"https://cveawg.mitre.org/api/cve/{query.upper()}", timeout=10)
            data = r.json()
            separator()
            meta = data.get("cveMetadata",{})
            desc = data.get("containers",{}).get("cna",{})
            print(Fore.GREEN + "  CVE ID      : " + Fore.RED + Style.BRIGHT + str(meta.get("cveId","")))
            print(Fore.GREEN + "  State       : " + Fore.WHITE + str(meta.get("state","")))
            print(Fore.GREEN + "  Published   : " + Fore.WHITE + str(meta.get("datePublished","")))
            descs = desc.get("descriptions",[])
            if descs:
                print(Fore.GREEN + "  Description : " + Fore.WHITE + descs[0].get("value","")[:200])
            metrics = desc.get("metrics",[])
            for m in metrics[:2]:
                cvss = m.get("cvssV3_1",{}) or m.get("cvssV3_0",{}) or m.get("cvssV2_0",{})
                if cvss:
                    score = cvss.get("baseScore","")
                    sev   = cvss.get("baseSeverity","")
                    sev_color = Fore.RED if sev in ["CRITICAL","HIGH"] else Fore.YELLOW
                    print(Fore.GREEN + "  CVSS Score  : " + sev_color + f"{score} ({sev})")
        else:
            # NVD search
            r = requests.get(
                f"https://services.nvd.nist.gov/rest/json/cves/2.0?keywordSearch={query}&resultsPerPage=10",
                timeout=15
            )
            data = r.json()
            vulns = data.get("vulnerabilities",[])
            separator()
            print(Fore.YELLOW + f"  Found {data.get('totalResults',0)} CVEs for '{query}':\n")
            for v in vulns[:10]:
                cve = v.get("cve",{})
                cve_id = cve.get("id","")
                descs  = cve.get("descriptions",[])
                desc_text = descs[0].get("value","")[:100] if descs else ""
                metrics = cve.get("metrics",{})
                score = ""
                for key in ["cvssMetricV31","cvssMetricV30","cvssMetricV2"]:
                    if key in metrics:
                        score = metrics[key][0].get("cvssData",{}).get("baseScore","")
                        break
                print(Fore.RED + f"  {cve_id:<20}" + Fore.YELLOW + f" Score:{score:<5}" + Fore.WHITE + f" {desc_text}")
        separator()
    except Exception as e:
        print_error(str(e))

# ── 45: Exploit-DB Search ─────────────────────────────────────────────────────
def exploitdb_search():
    print_info("Exploit-DB Search")
    query = input(Fore.CYAN + "  Enter search term (e.g. Apache, WordPress, CVE-2021): ").strip()
    try:
        r = requests.get(
            f"https://www.exploit-db.com/search?q={requests.utils.quote(query)}&draw=1&start=0&length=20",
            headers={
                "User-Agent": "Mozilla/5.0",
                "X-Requested-With": "XMLHttpRequest",
                "Accept": "application/json"
            },
            timeout=15
        )
        data = r.json()
        separator()
        records = data.get("data",[])
        print(Fore.YELLOW + f"  Found {data.get('recordsTotal',0)} exploits for '{query}':\n")
        for rec in records[:15]:
            eid   = rec.get("id","")
            title = rec.get("description","")[:60]
            date  = rec.get("date_published","")
            etype = rec.get("type","")
            platform = rec.get("platform","")
            print(Fore.RED + f"  EDB-{eid:<6}" + Fore.WHITE + f" {title:<60}" + Fore.YELLOW + f" {date}  {etype}/{platform}")
        separator()
    except Exception as e:
        print_error(str(e))
