#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Network & IP Modules"""

import socket
import ssl
import subprocess
import requests
from colorama import Fore, Style
from utils.helpers import print_error, print_info, separator, get_cfg

# ── 01: IP Lookup & Geolocation ──────────────────────────────────────────────
def ip_lookup():
    print_info("IP Lookup & Geolocation")
    target = input(Fore.CYAN + "  Enter IP address (leave blank for your own): ").strip()
    try:
        token = get_cfg("ipinfo_token")
        url = f"https://ipinfo.io/{target}/json" if target else "https://ipinfo.io/json"
        headers = {"Authorization": f"Bearer {token}"} if token and token != "YOUR_IPINFO_TOKEN" else {}
        r = requests.get(url, headers=headers, timeout=10)
        data = r.json()
        separator()
        fields = ["ip","hostname","city","region","country","loc","org","postal","timezone"]
        for f in fields:
            if f in data:
                print(Fore.GREEN + f"  {f:<12}" + Fore.WHITE + f": {data[f]}")
        separator()
    except Exception as e:
        print_error(str(e))

# ── 02: Reverse IP Lookup ─────────────────────────────────────────────────────
def reverse_ip():
    print_info("Reverse IP / Hosting Lookup")
    target = input(Fore.CYAN + "  Enter IP or domain: ").strip()
    try:
        # HackerTarget free API
        r = requests.get(f"https://api.hackertarget.com/reverseiplookup/?q={target}", timeout=10)
        separator()
        print(Fore.GREEN + "  Domains on same IP:")
        for line in r.text.strip().split("\n"):
            print(Fore.WHITE + f"    • {line}")
        separator()
    except Exception as e:
        print_error(str(e))

# ── 03: Port Scanner ──────────────────────────────────────────────────────────
def port_scanner():
    print_info("Port Scanner")
    target = input(Fore.CYAN + "  Enter IP or hostname: ").strip()
    port_range = input(Fore.CYAN + "  Port range (e.g. 1-1024, default 1-1024): ").strip() or "1-1024"
    try:
        start, end = map(int, port_range.split("-"))
        ip = socket.gethostbyname(target)
        separator()
        print(Fore.YELLOW + f"  Scanning {ip} ports {start}-{end}...")
        open_ports = []
        for port in range(start, min(end+1, start+500)):  # max 500 ports
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(0.5)
            result = sock.connect_ex((ip, port))
            if result == 0:
                try:
                    service = socket.getservbyport(port)
                except:
                    service = "unknown"
                open_ports.append((port, service))
                print(Fore.GREEN + f"  [OPEN] " + Fore.WHITE + f"Port {port:<6} " + Fore.CYAN + f"({service})")
            sock.close()
        if not open_ports:
            print(Fore.RED + "  No open ports found in range.")
        separator()
    except Exception as e:
        print_error(str(e))

# ── 04: Shodan Host Search ────────────────────────────────────────────────────
def shodan_search():
    print_info("Shodan Host Search")
    target = input(Fore.CYAN + "  Enter IP address: ").strip()
    api_key = get_cfg("shodan_api_key")
    if api_key == "YOUR_SHODAN_API_KEY":
        print_error("Shodan API key not configured. Edit config in Settings [99].")
        return
    try:
        r = requests.get(f"https://api.shodan.io/shodan/host/{target}?key={api_key}", timeout=15)
        data = r.json()
        if "error" in data:
            print_error(data["error"])
            return
        separator()
        print(Fore.GREEN + f"  IP          : " + Fore.WHITE + str(data.get("ip_str","")))
        print(Fore.GREEN + f"  Org         : " + Fore.WHITE + str(data.get("org","")))
        print(Fore.GREEN + f"  ISP         : " + Fore.WHITE + str(data.get("isp","")))
        print(Fore.GREEN + f"  Country     : " + Fore.WHITE + str(data.get("country_name","")))
        print(Fore.GREEN + f"  City        : " + Fore.WHITE + str(data.get("city","")))
        print(Fore.GREEN + f"  OS          : " + Fore.WHITE + str(data.get("os","")))
        print(Fore.GREEN + f"  Last Update : " + Fore.WHITE + str(data.get("last_update","")))
        print(Fore.YELLOW + f"\n  Open Ports:")
        for port_data in data.get("data", [])[:10]:
            port = port_data.get("port","")
            transport = port_data.get("transport","")
            product = port_data.get("product","")
            print(Fore.WHITE + f"    • {port}/{transport}  {product}")
        print(Fore.YELLOW + f"\n  Vulnerabilities:")
        vulns = data.get("vulns", {})
        if vulns:
            for v in list(vulns.keys())[:10]:
                print(Fore.RED + f"    ⚠ {v}")
        else:
            print(Fore.WHITE + "    None found")
        separator()
    except Exception as e:
        print_error(str(e))

# ── 05: Censys IP Search ──────────────────────────────────────────────────────
def censys_search():
    print_info("Censys IP Search")
    target = input(Fore.CYAN + "  Enter IP address: ").strip()
    api_id     = get_cfg("censys_api_id")
    api_secret = get_cfg("censys_api_secret")
    if api_id == "YOUR_CENSYS_API_ID":
        print_error("Censys API credentials not configured.")
        return
    try:
        r = requests.get(
            f"https://search.censys.io/api/v2/hosts/{target}",
            auth=(api_id, api_secret), timeout=15
        )
        data = r.json()
        result = data.get("result", {})
        separator()
        print(Fore.GREEN + "  IP       : " + Fore.WHITE + str(result.get("ip","")))
        print(Fore.GREEN + "  Country  : " + Fore.WHITE + str(result.get("location",{}).get("country","")))
        print(Fore.GREEN + "  ASN      : " + Fore.WHITE + str(result.get("autonomous_system",{}).get("asn","")))
        print(Fore.GREEN + "  AS Name  : " + Fore.WHITE + str(result.get("autonomous_system",{}).get("name","")))
        print(Fore.YELLOW + "\n  Services:")
        for svc in result.get("services", [])[:10]:
            print(Fore.WHITE + f"    • {svc.get('port','')}/{svc.get('transport_protocol','')}  {svc.get('service_name','')}")
        separator()
    except Exception as e:
        print_error(str(e))

# ── 06: GreyNoise IP Reputation ───────────────────────────────────────────────
def greynoise_check():
    print_info("GreyNoise IP Reputation")
    target = input(Fore.CYAN + "  Enter IP address: ").strip()
    api_key = get_cfg("greynoise_key")
    headers = {"key": api_key} if api_key != "YOUR_GREYNOISE_KEY" else {}
    try:
        r = requests.get(f"https://api.greynoise.io/v3/community/{target}", headers=headers, timeout=10)
        data = r.json()
        separator()
        print(Fore.GREEN + "  IP          : " + Fore.WHITE + str(data.get("ip","")))
        noise = data.get("noise", False)
        riot  = data.get("riot", False)
        classification = data.get("classification","unknown")
        print(Fore.GREEN + "  Noise       : " + (Fore.RED if noise else Fore.WHITE) + str(noise))
        print(Fore.GREEN + "  RIOT        : " + (Fore.GREEN if riot else Fore.WHITE) + str(riot))
        print(Fore.GREEN + "  Class       : " + Fore.YELLOW + classification)
        print(Fore.GREEN + "  Name        : " + Fore.WHITE + str(data.get("name","")))
        print(Fore.GREEN + "  Message     : " + Fore.WHITE + str(data.get("message","")))
        separator()
    except Exception as e:
        print_error(str(e))

# ── 07: AbuseIPDB Check ───────────────────────────────────────────────────────
def abuseipdb_check():
    print_info("AbuseIPDB Check")
    target = input(Fore.CYAN + "  Enter IP address: ").strip()
    api_key = get_cfg("abuseipdb_api_key")
    if api_key == "YOUR_ABUSEIPDB_API_KEY":
        print_error("AbuseIPDB API key not configured.")
        return
    try:
        headers = {"Accept": "application/json", "Key": api_key}
        params  = {"ipAddress": target, "maxAgeInDays": "90", "verbose": ""}
        r = requests.get("https://api.abuseipdb.com/api/v2/check", headers=headers, params=params, timeout=10)
        data = r.json().get("data", {})
        separator()
        score = data.get("abuseConfidenceScore", 0)
        color = Fore.RED if score > 50 else (Fore.YELLOW if score > 10 else Fore.GREEN)
        print(Fore.GREEN + "  IP              : " + Fore.WHITE + str(data.get("ipAddress","")))
        print(Fore.GREEN + "  Abuse Score     : " + color + f"{score}%")
        print(Fore.GREEN + "  Total Reports   : " + Fore.WHITE + str(data.get("totalReports","")))
        print(Fore.GREEN + "  Country         : " + Fore.WHITE + str(data.get("countryCode","")))
        print(Fore.GREEN + "  ISP             : " + Fore.WHITE + str(data.get("isp","")))
        print(Fore.GREEN + "  Domain          : " + Fore.WHITE + str(data.get("domain","")))
        print(Fore.GREEN + "  Whitelisted     : " + Fore.WHITE + str(data.get("isWhitelisted","")))
        print(Fore.GREEN + "  Last Reported   : " + Fore.WHITE + str(data.get("lastReportedAt","")))
        separator()
    except Exception as e:
        print_error(str(e))

# ── 08: Traceroute Visualizer ─────────────────────────────────────────────────
def traceroute():
    print_info("Traceroute Visualizer")
    target = input(Fore.CYAN + "  Enter IP or hostname: ").strip()
    separator()
    print(Fore.YELLOW + f"  Running traceroute to {target}...\n")
    try:
        cmd = ["tracert", "-d", "-h", "20", target] if __import__("os").name == "nt" else ["traceroute", "-n", "-m", "20", target]
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        hop = 0
        for line in proc.stdout:
            line = line.strip()
            if line:
                hop += 1
                print(Fore.GREEN + f"  [{hop:02d}] " + Fore.WHITE + line)
        separator()
    except Exception as e:
        print_error(str(e))

# ── 09: BGP / ASN Lookup ──────────────────────────────────────────────────────
def asn_lookup():
    print_info("BGP / ASN Lookup")
    target = input(Fore.CYAN + "  Enter IP, ASN (e.g. AS15169) or domain: ").strip()
    try:
        r = requests.get(f"https://api.hackertarget.com/aslookup/?q={target}", timeout=10)
        separator()
        print(Fore.GREEN + "  Result:")
        for line in r.text.strip().split("\n"):
            print(Fore.WHITE + f"    {line}")
        separator()
    except Exception as e:
        print_error(str(e))

# ── 10: SSL Certificate Inspector ────────────────────────────────────────────
def ssl_inspector():
    print_info("SSL Certificate Inspector")
    target = input(Fore.CYAN + "  Enter domain (e.g. google.com): ").strip()
    port   = int(input(Fore.CYAN + "  Port (default 443): ").strip() or "443")
    try:
        ctx = ssl.create_default_context()
        with ctx.wrap_socket(socket.socket(), server_hostname=target) as s:
            s.settimeout(10)
            s.connect((target, port))
            cert = s.getpeercert()
        separator()
        print(Fore.GREEN + "  Subject     : " + Fore.WHITE + str(dict(x[0] for x in cert.get("subject",[]))))
        print(Fore.GREEN + "  Issuer      : " + Fore.WHITE + str(dict(x[0] for x in cert.get("issuer",[]))))
        print(Fore.GREEN + "  Valid From  : " + Fore.WHITE + str(cert.get("notBefore","")))
        print(Fore.GREEN + "  Valid Until : " + Fore.WHITE + str(cert.get("notAfter","")))
        print(Fore.GREEN + "  Version     : " + Fore.WHITE + str(cert.get("version","")))
        sans = cert.get("subjectAltName", [])
        if sans:
            print(Fore.YELLOW + "\n  Subject Alt Names:")
            for t, v in sans[:15]:
                print(Fore.WHITE + f"    • {v}")
        separator()
    except Exception as e:
        print_error(str(e))
