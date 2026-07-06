#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Domain & DNS Modules"""

import socket
import requests
import dns.resolver
import dns.zone
import dns.query
import whois
from colorama import Fore, Style
from utils.helpers import print_error, print_info, separator, get_cfg

# ── 11: WHOIS Lookup ──────────────────────────────────────────────────────────
def whois_lookup():
    print_info("WHOIS Lookup")
    target = input(Fore.CYAN + "  Enter domain or IP: ").strip()
    try:
        w = whois.whois(target)
        separator()
        fields = ["domain_name","registrar","creation_date","expiration_date",
                  "updated_date","name_servers","status","emails","org","country"]
        for f in fields:
            val = getattr(w, f, None)
            if val:
                if isinstance(val, list):
                    val = ", ".join(str(v) for v in val[:5])
                print(Fore.GREEN + f"  {f:<20}" + Fore.WHITE + f": {val}")
        separator()
    except Exception as e:
        print_error(str(e))

# ── 12: DNS Records Analyzer ──────────────────────────────────────────────────
def dns_analyzer():
    print_info("DNS Records Analyzer")
    target = input(Fore.CYAN + "  Enter domain: ").strip()
    record_types = ["A","AAAA","MX","NS","TXT","CNAME","SOA","PTR","SRV","CAA"]
    separator()
    for rtype in record_types:
        try:
            answers = dns.resolver.resolve(target, rtype, lifetime=5)
            print(Fore.YELLOW + f"  [{rtype}]")
            for rdata in answers:
                print(Fore.WHITE + f"    • {rdata}")
        except:
            pass
    separator()

# ── 13: Subdomain Enumerator ──────────────────────────────────────────────────
def subdomain_enum():
    print_info("Subdomain Enumerator")
    target = input(Fore.CYAN + "  Enter domain: ").strip()
    separator()
    print(Fore.YELLOW + "  [1] HackerTarget API")
    print(Fore.YELLOW + "  [2] crt.sh Certificate Transparency")
    choice = input(Fore.CYAN + "  Choose source: ").strip()
    separator()
    found = set()
    try:
        if choice == "1":
            r = requests.get(f"https://api.hackertarget.com/hostsearch/?q={target}", timeout=15)
            for line in r.text.strip().split("\n"):
                if "," in line:
                    sub = line.split(",")[0]
                    found.add(sub)
        else:
            r = requests.get(f"https://crt.sh/?q=%.{target}&output=json", timeout=15)
            data = r.json()
            for entry in data:
                names = entry.get("name_value","").split("\n")
                for n in names:
                    n = n.strip().lstrip("*.")
                    if target in n:
                        found.add(n)
        print(Fore.GREEN + f"  Found {len(found)} subdomains:\n")
        for sub in sorted(found)[:100]:
            print(Fore.WHITE + f"    • {sub}")
        separator()
    except Exception as e:
        print_error(str(e))

# ── 14: SecurityTrails History ────────────────────────────────────────────────
def securitytrails_history():
    print_info("SecurityTrails DNS History")
    target = input(Fore.CYAN + "  Enter domain: ").strip()
    api_key = get_cfg("securitytrails_key")
    if api_key == "YOUR_SECURITYTRAILS_KEY":
        print_error("SecurityTrails API key not configured.")
        return
    try:
        headers = {"APIKEY": api_key}
        r = requests.get(f"https://api.securitytrails.com/v1/history/{target}/dns/a", headers=headers, timeout=15)
        data = r.json()
        separator()
        records = data.get("records", [])
        print(Fore.GREEN + f"  Historical A Records for {target}:\n")
        for rec in records[:20]:
            first = rec.get("first_seen","")
            last  = rec.get("last_seen","")
            for v in rec.get("values",[]):
                ip = v.get("ip","")
                print(Fore.WHITE + f"    • {ip:<20} First: {first}  Last: {last}")
        separator()
    except Exception as e:
        print_error(str(e))

# ── 15: HTTP Headers Analyzer ─────────────────────────────────────────────────
def http_headers():
    print_info("HTTP Headers Analyzer")
    target = input(Fore.CYAN + "  Enter URL (e.g. https://example.com): ").strip()
    if not target.startswith("http"):
        target = "https://" + target
    try:
        r = requests.get(target, timeout=10, allow_redirects=True)
        separator()
        print(Fore.YELLOW + f"  Status: {r.status_code}  |  URL: {r.url}\n")
        security_headers = ["strict-transport-security","content-security-policy",
                            "x-frame-options","x-content-type-options",
                            "x-xss-protection","referrer-policy","permissions-policy"]
        print(Fore.GREEN + "  All Headers:")
        for k, v in r.headers.items():
            color = Fore.CYAN if k.lower() in security_headers else Fore.WHITE
            print(color + f"    {k}: {v}")
        print(Fore.YELLOW + "\n  Security Header Check:")
        for sh in security_headers:
            present = sh in {k.lower() for k in r.headers}
            status  = Fore.GREEN + "✔ PRESENT" if present else Fore.RED + "✘ MISSING"
            print(f"    {sh:<40} {status}")
        separator()
    except Exception as e:
        print_error(str(e))

# ── 16: Web Technology Detector ───────────────────────────────────────────────
def web_tech_detect():
    print_info("Web Technology Detector")
    target = input(Fore.CYAN + "  Enter URL: ").strip()
    if not target.startswith("http"):
        target = "https://" + target
    try:
        r = requests.get(target, timeout=10)
        separator()
        headers = {k.lower(): v for k, v in r.headers.items()}
        body    = r.text.lower()

        techs = []
        # Server
        if "server" in headers:
            techs.append(("Server", headers["server"]))
        if "x-powered-by" in headers:
            techs.append(("Powered By", headers["x-powered-by"]))
        # CMS detection
        cms_sigs = {
            "WordPress":  ["wp-content","wp-includes","wordpress"],
            "Joomla":     ["joomla","/components/com_"],
            "Drupal":     ["drupal","sites/default/files"],
            "Shopify":    ["shopify","cdn.shopify.com"],
            "Wix":        ["wix.com","wixstatic"],
            "Magento":    ["magento","mage/"],
            "Laravel":    ["laravel_session","laravel"],
            "Django":     ["csrfmiddlewaretoken","django"],
            "React":      ["react","__react"],
            "Vue.js":     ["vue.js","__vue"],
            "Angular":    ["ng-version","angular"],
            "Bootstrap":  ["bootstrap.min.css","bootstrap.min.js"],
            "jQuery":     ["jquery.min.js","jquery-"],
        }
        for tech, sigs in cms_sigs.items():
            if any(s in body for s in sigs):
                techs.append(("Framework/CMS", tech))

        for label, val in techs:
            print(Fore.GREEN + f"  {label:<20}" + Fore.WHITE + f": {val}")
        if not techs:
            print(Fore.YELLOW + "  No specific technologies detected.")
        separator()
    except Exception as e:
        print_error(str(e))

# ── 17: Wayback Machine Lookup ────────────────────────────────────────────────
def wayback_lookup():
    print_info("Wayback Machine Lookup")
    target = input(Fore.CYAN + "  Enter domain or URL: ").strip()
    try:
        r = requests.get(
            f"http://archive.org/wayback/available?url={target}",
            timeout=10
        )
        data = r.json()
        separator()
        snap = data.get("archived_snapshots",{}).get("closest",{})
        if snap:
            print(Fore.GREEN + "  Available  : " + Fore.WHITE + str(snap.get("available","")))
            print(Fore.GREEN + "  Timestamp  : " + Fore.WHITE + str(snap.get("timestamp","")))
            print(Fore.GREEN + "  URL        : " + Fore.CYAN  + str(snap.get("url","")))
            print(Fore.GREEN + "  Status     : " + Fore.WHITE + str(snap.get("status","")))
        else:
            print(Fore.RED + "  No snapshots found.")

        # CDX API for count
        r2 = requests.get(
            f"http://web.archive.org/cdx/search/cdx?url={target}&output=json&limit=5&fl=timestamp,statuscode,mimetype",
            timeout=10
        )
        cdx = r2.json()
        if len(cdx) > 1:
            print(Fore.YELLOW + "\n  Recent Snapshots:")
            for row in cdx[1:6]:
                print(Fore.WHITE + f"    • {row[0]}  Status:{row[1]}  Type:{row[2]}")
        separator()
    except Exception as e:
        print_error(str(e))

# ── 18: URLScan.io Analyzer ───────────────────────────────────────────────────
def urlscan_analyze():
    print_info("URLScan.io Analyzer")
    target = input(Fore.CYAN + "  Enter URL to scan: ").strip()
    api_key = get_cfg("urlscan_key")
    headers = {"API-Key": api_key, "Content-Type": "application/json"} if api_key != "YOUR_URLSCAN_KEY" else {"Content-Type": "application/json"}
    try:
        # Submit scan
        payload = {"url": target, "visibility": "public"}
        r = requests.post("https://urlscan.io/api/v1/scan/", headers=headers, json=payload, timeout=15)
        data = r.json()
        uuid = data.get("uuid","")
        result_url = data.get("result","")
        separator()
        print(Fore.YELLOW + f"  Scan submitted! UUID: {uuid}")
        print(Fore.YELLOW + f"  Waiting 15 seconds for results...")
        import time; time.sleep(15)
        r2 = requests.get(f"https://urlscan.io/api/v1/result/{uuid}/", timeout=15)
        res = r2.json()
        page = res.get("page",{})
        print(Fore.GREEN + "  Domain     : " + Fore.WHITE + str(page.get("domain","")))
        print(Fore.GREEN + "  IP         : " + Fore.WHITE + str(page.get("ip","")))
        print(Fore.GREEN + "  Country    : " + Fore.WHITE + str(page.get("country","")))
        print(Fore.GREEN + "  Server     : " + Fore.WHITE + str(page.get("server","")))
        print(Fore.GREEN + "  Status     : " + Fore.WHITE + str(page.get("status","")))
        print(Fore.GREEN + "  Result URL : " + Fore.CYAN  + result_url)
        separator()
    except Exception as e:
        print_error(str(e))

# ── 19: Domain Reputation Check ───────────────────────────────────────────────
def domain_reputation():
    print_info("Domain Reputation Check")
    target = input(Fore.CYAN + "  Enter domain: ").strip()
    try:
        # Using VirusTotal
        api_key = get_cfg("virustotal_api_key")
        if api_key != "YOUR_VIRUSTOTAL_API_KEY":
            headers = {"x-apikey": api_key}
            r = requests.get(f"https://www.virustotal.com/api/v3/domains/{target}", headers=headers, timeout=15)
            data = r.json().get("data",{}).get("attributes",{})
            separator()
            stats = data.get("last_analysis_stats",{})
            print(Fore.GREEN + "  Domain     : " + Fore.WHITE + target)
            print(Fore.RED   + f"  Malicious  : {stats.get('malicious',0)}")
            print(Fore.YELLOW+ f"  Suspicious : {stats.get('suspicious',0)}")
            print(Fore.GREEN + f"  Harmless   : {stats.get('harmless',0)}")
            print(Fore.WHITE + f"  Undetected : {stats.get('undetected',0)}")
            cats = data.get("categories",{})
            if cats:
                print(Fore.YELLOW + "\n  Categories:")
                for k,v in list(cats.items())[:5]:
                    print(Fore.WHITE + f"    {k}: {v}")
        else:
            # Fallback: Google Safe Browsing (no key needed for basic check)
            r = requests.get(f"https://transparencyreport.google.com/transparencyreport/api/v3/safebrowsing/status?site={target}", timeout=10)
            separator()
            print(Fore.WHITE + r.text[:500])
        separator()
    except Exception as e:
        print_error(str(e))

# ── 20: Zone Transfer Test ────────────────────────────────────────────────────
def zone_transfer():
    print_info("DNS Zone Transfer Test (AXFR)")
    target = input(Fore.CYAN + "  Enter domain: ").strip()
    separator()
    try:
        ns_records = dns.resolver.resolve(target, "NS")
        for ns in ns_records:
            ns_str = str(ns).rstrip(".")
            print(Fore.YELLOW + f"  Testing NS: {ns_str}")
            try:
                z = dns.zone.from_xfr(dns.query.xfr(ns_str, target, timeout=5))
                print(Fore.RED + Style.BRIGHT + f"  ⚠ ZONE TRANSFER SUCCESSFUL on {ns_str}!")
                for name, node in z.nodes.items():
                    print(Fore.WHITE + f"    {name}")
            except Exception:
                print(Fore.GREEN + f"  ✔ Zone transfer refused on {ns_str}")
        separator()
    except Exception as e:
        print_error(str(e))
