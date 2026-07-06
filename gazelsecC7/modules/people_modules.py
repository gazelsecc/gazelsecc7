#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""People Modules - Çalışan modüller"""

import requests
from colorama import Fore, Style
from utils.helpers import print_error, print_info, separator

# ── 42: Reverse Image Search ──────────────────────────────────────────────────
def reverse_image_search():
    print_info("Reverse Image Search")
    image_url = input(Fore.CYAN + "  Resim URL'si gir: ").strip()
    separator()
    encoded = requests.utils.quote(image_url)
    print(Fore.YELLOW + "  Arama motorları:\n")
    engines = [
        ("Google Images",  f"https://www.google.com/searchbyimage?image_url={encoded}"),
        ("TinEye",         f"https://tineye.com/search?url={encoded}"),
        ("Bing Visual",    f"https://www.bing.com/images/search?view=detailv2&iss=sbi&q=imgurl:{encoded}"),
        ("Yandex Images",  f"https://yandex.com/images/search?url={encoded}&rpt=imageview"),
        ("PimEyes",        "https://pimeyes.com/en"),
        ("FaceCheck.ID",   "https://facecheck.id"),
    ]
    for name, url in engines:
        print(Fore.GREEN + f"  {name:<20}" + Fore.CYAN + f" {url}")
    separator()

# ── 43: Public Records Search ─────────────────────────────────────────────────
def public_records():
    print_info("Public Records Search")
    name = input(Fore.CYAN + "  Tam isim gir: ").strip()
    separator()
    encoded = requests.utils.quote(name)
    print(Fore.YELLOW + "  Arama linkleri:\n")
    sources = [
        ("Google",        f"https://www.google.com/search?q=\"{name}\""),
        ("Bing",          f"https://www.bing.com/search?q=\"{name}\""),
        ("LinkedIn",      f"https://www.linkedin.com/search/results/people/?keywords={encoded}"),
        ("Twitter/X",     f"https://twitter.com/search?q={encoded}&f=user"),
        ("Facebook",      f"https://www.facebook.com/search/people/?q={encoded}"),
        ("Google Scholar",f"https://scholar.google.com/scholar?q={encoded}"),
        ("Pipl",          f"https://pipl.com/search/?q={encoded}"),
        ("Spokeo",        f"https://www.spokeo.com/{name.replace(' ','+')}"),
        ("WhitePages",    f"https://www.whitepages.com/name/{name.replace(' ','+')}"),
    ]
    for label, url in sources:
        print(Fore.GREEN + f"  {label:<20}" + Fore.CYAN + f" {url}")
    separator()
