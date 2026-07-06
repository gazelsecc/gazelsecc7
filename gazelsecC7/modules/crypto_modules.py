#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Crypto & Darkweb Modules"""

import requests
from colorama import Fore, Style
from utils.helpers import print_error, print_info, separator

# ── 46: Bitcoin Address Lookup ────────────────────────────────────────────────
def bitcoin_lookup():
    print_info("Bitcoin Address Lookup")
    address = input(Fore.CYAN + "  Enter Bitcoin address: ").strip()
    try:
        r = requests.get(f"https://blockchain.info/rawaddr/{address}?limit=5", timeout=15)
        data = r.json()
        separator()
        balance_btc = data.get("final_balance", 0) / 1e8
        total_recv  = data.get("total_received", 0) / 1e8
        total_sent  = data.get("total_sent", 0) / 1e8
        n_tx        = data.get("n_tx", 0)
        print(Fore.GREEN + "  Address       : " + Fore.WHITE + address)
        print(Fore.GREEN + "  Balance       : " + Fore.YELLOW + f"{balance_btc:.8f} BTC")
        print(Fore.GREEN + "  Total Received: " + Fore.WHITE + f"{total_recv:.8f} BTC")
        print(Fore.GREEN + "  Total Sent    : " + Fore.WHITE + f"{total_sent:.8f} BTC")
        print(Fore.GREEN + "  Transactions  : " + Fore.WHITE + str(n_tx))
        txs = data.get("txs",[])
        if txs:
            print(Fore.YELLOW + "\n  Recent Transactions:")
            for tx in txs[:5]:
                txid = tx.get("hash","")[:32]
                time_val = tx.get("time","")
                result = tx.get("result",0) / 1e8
                color = Fore.GREEN if result > 0 else Fore.RED
                print(color + f"    • {txid}...  {result:+.8f} BTC  {time_val}")
        separator()
    except Exception as e:
        print_error(str(e))

# ── 47: Ethereum Address Lookup ───────────────────────────────────────────────
def ethereum_lookup():
    print_info("Ethereum Address Lookup")
    address = input(Fore.CYAN + "  Enter Ethereum address (0x...): ").strip()
    try:
        # Etherscan free API
        r = requests.get(
            f"https://api.etherscan.io/api?module=account&action=balance&address={address}&tag=latest&apikey=YourApiKeyToken",
            timeout=10
        )
        data = r.json()
        balance_wei = int(data.get("result","0"))
        balance_eth = balance_wei / 1e18

        # Get transactions
        r2 = requests.get(
            f"https://api.etherscan.io/api?module=account&action=txlist&address={address}&startblock=0&endblock=99999999&page=1&offset=5&sort=desc&apikey=YourApiKeyToken",
            timeout=10
        )
        txs = r2.json().get("result",[])
        separator()
        print(Fore.GREEN + "  Address     : " + Fore.WHITE + address)
        print(Fore.GREEN + "  Balance     : " + Fore.YELLOW + f"{balance_eth:.6f} ETH")
        if isinstance(txs, list) and txs:
            print(Fore.YELLOW + "\n  Recent Transactions:")
            for tx in txs[:5]:
                val = int(tx.get("value","0")) / 1e18
                frm = tx.get("from","")[:20]
                to  = tx.get("to","")[:20]
                print(Fore.WHITE + f"    • From: {frm}... To: {to}...  {val:.6f} ETH")
        separator()
    except Exception as e:
        print_error(str(e))

# ── 48: Blockchain TX Analyzer ────────────────────────────────────────────────
def blockchain_tx():
    print_info("Blockchain Transaction Analyzer")
    print(Fore.YELLOW + "  [1] Bitcoin  [2] Ethereum")
    choice = input(Fore.CYAN + "  Choose chain: ").strip()
    txid   = input(Fore.CYAN + "  Enter transaction ID/hash: ").strip()
    try:
        separator()
        if choice == "1":
            r = requests.get(f"https://blockchain.info/rawtx/{txid}", timeout=15)
            data = r.json()
            print(Fore.GREEN + "  TX Hash     : " + Fore.WHITE + str(data.get("hash","")))
            print(Fore.GREEN + "  Block Height: " + Fore.WHITE + str(data.get("block_height","")))
            print(Fore.GREEN + "  Time        : " + Fore.WHITE + str(data.get("time","")))
            print(Fore.GREEN + "  Size        : " + Fore.WHITE + str(data.get("size","")) + " bytes")
            print(Fore.GREEN + "  Fee         : " + Fore.WHITE + str(data.get("fee",0)/1e8) + " BTC")
            inputs  = data.get("inputs",[])
            outputs = data.get("out",[])
            print(Fore.YELLOW + f"\n  Inputs ({len(inputs)}):")
            for inp in inputs[:5]:
                addr = inp.get("prev_out",{}).get("addr","")
                val  = inp.get("prev_out",{}).get("value",0)/1e8
                print(Fore.WHITE + f"    • {addr}  {val:.8f} BTC")
            print(Fore.YELLOW + f"\n  Outputs ({len(outputs)}):")
            for out in outputs[:5]:
                addr = out.get("addr","")
                val  = out.get("value",0)/1e8
                print(Fore.WHITE + f"    • {addr}  {val:.8f} BTC")
        else:
            r = requests.get(
                f"https://api.etherscan.io/api?module=proxy&action=eth_getTransactionByHash&txhash={txid}&apikey=YourApiKeyToken",
                timeout=10
            )
            data = r.json().get("result",{})
            val = int(data.get("value","0x0"),16) / 1e18
            gas = int(data.get("gas","0x0"),16)
            print(Fore.GREEN + "  TX Hash     : " + Fore.WHITE + str(data.get("hash","")))
            print(Fore.GREEN + "  From        : " + Fore.WHITE + str(data.get("from","")))
            print(Fore.GREEN + "  To          : " + Fore.WHITE + str(data.get("to","")))
            print(Fore.GREEN + "  Value       : " + Fore.YELLOW + f"{val:.6f} ETH")
            print(Fore.GREEN + "  Gas         : " + Fore.WHITE + str(gas))
            print(Fore.GREEN + "  Block       : " + Fore.WHITE + str(int(data.get("blockNumber","0x0"),16)))
        separator()
    except Exception as e:
        print_error(str(e))

# ── 49: Darkweb Domain Check ──────────────────────────────────────────────────
def darkweb_check():
    print_info("Darkweb Domain Check")
    domain = input(Fore.CYAN + "  Enter domain or keyword to check: ").strip()
    separator()
    print(Fore.YELLOW + "  Checking darkweb intelligence sources...\n")
    try:
        # Ahmia.fi - public Tor search engine index
        r = requests.get(
            f"https://ahmia.fi/search/?q={requests.utils.quote(domain)}",
            headers={"User-Agent": "Mozilla/5.0"},
            timeout=15
        )
        import re
        onion_links = re.findall(r'[a-z2-7]{16,56}\.onion', r.text)
        onion_links = list(set(onion_links))
        if onion_links:
            print(Fore.RED + Style.BRIGHT + f"  ⚠ Found {len(onion_links)} .onion references:\n")
            for link in onion_links[:15]:
                print(Fore.WHITE + f"    • {link}")
        else:
            print(Fore.GREEN + "  No .onion references found in Ahmia index.")
        print(Fore.YELLOW + "\n  Search URLs:")
        print(Fore.CYAN + f"  https://ahmia.fi/search/?q={requests.utils.quote(domain)}")
        print(Fore.CYAN + f"  https://www.google.com/search?q=site:ahmia.fi+\"{domain}\"")
        separator()
    except Exception as e:
        print_error(str(e))
