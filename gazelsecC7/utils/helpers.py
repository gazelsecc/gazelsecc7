#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Helper utilities"""

import os
import json
from colorama import Fore, Style

CONFIG_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "config.json")

def get_cfg(key):
    """Load API key from config.json"""
    try:
        if os.path.isfile(CONFIG_FILE):
            with open(CONFIG_FILE, "r") as f:
                cfg = json.load(f)
            return cfg.get(key, f"YOUR_{key.upper()}")
    except:
        pass
    return f"YOUR_{key.upper()}"

def save_cfg(cfg):
    with open(CONFIG_FILE, "w") as f:
        json.dump(cfg, f, indent=2)

def load_cfg():
    if os.path.isfile(CONFIG_FILE):
        with open(CONFIG_FILE, "r") as f:
            return json.load(f)
    return {}

def separator():
    cols = os.get_terminal_size().columns
    print(Fore.GREEN + "  " + "─" * (cols - 4))

def print_info(title):
    cols = os.get_terminal_size().columns
    print()
    print(Fore.GREEN + "═" * cols)
    print(Fore.GREEN + Style.BRIGHT + f"  ◈  {title}")
    print(Fore.GREEN + "═" * cols)
    print()

def print_error(msg):
    print(Fore.RED + Style.BRIGHT + f"\n  [ERROR] {msg}\n")

def print_result(label, value, color=Fore.WHITE):
    print(Fore.GREEN + f"  {label:<20}" + color + str(value))
