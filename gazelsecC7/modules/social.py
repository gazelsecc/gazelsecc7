#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Social Media Modules - Çalışan modüller"""

import requests
import json
import re
from colorama import Fore, Style
from utils.helpers import print_error, print_info, separator

# Sites for username OSINT
USERNAME_SITES = {
    "GitHub":       "https://github.com/{}",
    "Twitter/X":    "https://twitter.com/{}",
    "Instagram":    "https://www.instagram.com/{}",
    "Reddit":       "https://www.reddit.com/user/{}",
    "TikTok":       "https://www.tiktok.com/@{}",
    "YouTube":      "https://www.youtube.com/@{}",
    "LinkedIn":     "https://www.linkedin.com/in/{}",
    "Pinterest":    "https://www.pinterest.com/{}",
    "Tumblr":       "https://{}.tumblr.com",
    "Medium":       "https://medium.com/@{}",
    "DevTo":        "https://dev.to/{}",
    "Twitch":       "https://www.twitch.tv/{}",
    "Steam":        "https://steamcommunity.com/id/{}",
    "Pastebin":     "https://pastebin.com/u/{}",
    "Keybase":      "https://keybase.io/{}",
    "HackerNews":   "https://news.ycombinator.com/user?id={}",
    "ProductHunt":  "https://www.producthunt.com/@{}",
    "Gitlab":       "https://gitlab.com/{}",
    "Bitbucket":    "https://bitbucket.org/{}",
    "Replit":       "https://replit.com/@{}",
    "Codepen":      "https://codepen.io/{}",
    "Behance":      "https://www.behance.net/{}",
    "Dribbble":     "https://dribbble.com/{}",
    "Flickr":       "https://www.flickr.com/people/{}",
    "Vimeo":        "https://vimeo.com/{}",
    "SoundCloud":   "https://soundcloud.com/{}",
    "Spotify":      "https://open.spotify.com/user/{}",
    "Fiverr":       "https://www.fiverr.com/{}",
    "Upwork":       "https://www.upwork.com/freelancers/~{}",
    "HackTheBox":   "https://app.hackthebox.com/profile/{}",
    "TryHackMe":    "https://tryhackme.com/p/{}",
}

# ── 32: Username OSINT ────────────────────────────────────────────────────────
def username_osint():
    print_info("Username OSINT (30+ sites)")
    username = input(Fore.CYAN + "  Enter username: ").strip()
    separator()
    print(Fore.YELLOW + f"  Searching for '{username}' across {len(USERNAME_SITES)} platforms...\n")
    found = []
    not_found = []
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
    for site, url_template in USERNAME_SITES.items():
        url = url_template.format(username)
        try:
            r = requests.get(url, headers=headers, timeout=8, allow_redirects=True)
            if r.status_code == 200 and username.lower() in r.url.lower():
                print(Fore.GREEN + f"  [✔] {site:<20}" + Fore.CYAN + f" {url}")
                found.append((site, url))
            else:
                print(Fore.RED + f"  [✘] {site:<20}" + Fore.WHITE + " Not found")
                not_found.append(site)
        except:
            print(Fore.YELLOW + f"  [?] {site:<20}" + Fore.WHITE + " Timeout/Error")
    separator()
    print(Fore.GREEN + f"  Found on {len(found)} platforms, not found on {len(not_found)}.")
    separator()

# ── 33: Twitter/X Profile Lookup ─────────────────────────────────────────────
def twitter_lookup():
    print_info("Twitter/X Profile Lookup")
    username = input(Fore.CYAN + "  Enter Twitter/X username (without @): ").strip()
    try:
        # Using nitter (public scraping)
        headers = {"User-Agent": "Mozilla/5.0"}
        r = requests.get(f"https://nitter.net/{username}", headers=headers, timeout=10)
        separator()
        if r.status_code == 200:
            text = r.text
            # Extract basic info
            name_m    = re.search(r'<a class="profile-card-fullname"[^>]*>([^<]+)', text)
            bio_m     = re.search(r'<p class="profile-bio"[^>]*>(.*?)</p>', text, re.DOTALL)
            tweets_m  = re.search(r'Tweets</span>\s*<span[^>]*>([^<]+)', text)
            follow_m  = re.search(r'Following</span>\s*<span[^>]*>([^<]+)', text)
            follower_m= re.search(r'Followers</span>\s*<span[^>]*>([^<]+)', text)
            joined_m  = re.search(r'Joined</span>\s*<span[^>]*>([^<]+)', text)

            print(Fore.GREEN + "  Username    : " + Fore.WHITE + f"@{username}")
            if name_m:     print(Fore.GREEN + "  Name        : " + Fore.WHITE + name_m.group(1).strip())
            if bio_m:
                bio = re.sub(r'<[^>]+>', '', bio_m.group(1)).strip()
                print(Fore.GREEN + "  Bio         : " + Fore.WHITE + bio)
            if tweets_m:   print(Fore.GREEN + "  Tweets      : " + Fore.WHITE + tweets_m.group(1).strip())
            if follow_m:   print(Fore.GREEN + "  Following   : " + Fore.WHITE + follow_m.group(1).strip())
            if follower_m: print(Fore.GREEN + "  Followers   : " + Fore.WHITE + follower_m.group(1).strip())
            if joined_m:   print(Fore.GREEN + "  Joined      : " + Fore.WHITE + joined_m.group(1).strip())
            print(Fore.GREEN + "  Profile URL : " + Fore.CYAN + f"https://twitter.com/{username}")
        else:
            print(Fore.RED + f"  Profile not found or private.")
        separator()
    except Exception as e:
        print_error(str(e))

# ── 34: Instagram Profile Analyzer ───────────────────────────────────────────
def instagram_lookup():
    print_info("Instagram Profile Analyzer")
    username = input(Fore.CYAN + "  Enter Instagram username: ").strip()
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 12_3_1 like Mac OS X) AppleWebKit/605.1.15",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        }
        r = requests.get(f"https://www.instagram.com/{username}/?__a=1&__d=dis", headers=headers, timeout=10)
        separator()
        if r.status_code == 200:
            try:
                data = r.json()
                user = data.get("graphql",{}).get("user",{})
                print(Fore.GREEN + "  Username    : " + Fore.WHITE + str(user.get("username","")))
                print(Fore.GREEN + "  Full Name   : " + Fore.WHITE + str(user.get("full_name","")))
                print(Fore.GREEN + "  Bio         : " + Fore.WHITE + str(user.get("biography","")))
                print(Fore.GREEN + "  Followers   : " + Fore.WHITE + str(user.get("edge_followed_by",{}).get("count","")))
                print(Fore.GREEN + "  Following   : " + Fore.WHITE + str(user.get("edge_follow",{}).get("count","")))
                print(Fore.GREEN + "  Posts       : " + Fore.WHITE + str(user.get("edge_owner_to_timeline_media",{}).get("count","")))
                print(Fore.GREEN + "  Private     : " + Fore.WHITE + str(user.get("is_private","")))
                print(Fore.GREEN + "  Verified    : " + Fore.WHITE + str(user.get("is_verified","")))
                print(Fore.GREEN + "  Website     : " + Fore.WHITE + str(user.get("external_url","")))
            except:
                print(Fore.YELLOW + "  JSON parse failed. Instagram may require login.")
                print(Fore.WHITE  + f"  Profile URL : https://www.instagram.com/{username}/")
        else:
            print(Fore.RED + f"  Status: {r.status_code} - Profile may be private or not found.")
        separator()
    except Exception as e:
        print_error(str(e))

# ── 35: LinkedIn Recon ────────────────────────────────────────────────────────
def linkedin_recon():
    print_info("LinkedIn Recon")
    query = input(Fore.CYAN + "  Enter name or company to search: ").strip()
    separator()
    print(Fore.YELLOW + "  LinkedIn requires authentication for API access.")
    print(Fore.WHITE  + "  Generating search URLs:\n")
    encoded = requests.utils.quote(query)
    print(Fore.GREEN + "  People Search  : " + Fore.CYAN + f"https://www.linkedin.com/search/results/people/?keywords={encoded}")
    print(Fore.GREEN + "  Company Search : " + Fore.CYAN + f"https://www.linkedin.com/search/results/companies/?keywords={encoded}")
    print(Fore.GREEN + "  Google Dork    : " + Fore.CYAN + f"https://www.google.com/search?q=site:linkedin.com+\"{query}\"")
    separator()

# ── 36: GitHub User Recon ─────────────────────────────────────────────────────
def github_recon():
    print_info("GitHub User Recon")
    username = input(Fore.CYAN + "  Enter GitHub username: ").strip()
    try:
        r = requests.get(f"https://api.github.com/users/{username}", timeout=10)
        data = r.json()
        if "message" in data:
            print_error(data["message"])
            return
        separator()
        print(Fore.GREEN + "  Username    : " + Fore.WHITE + str(data.get("login","")))
        print(Fore.GREEN + "  Name        : " + Fore.WHITE + str(data.get("name","")))
        print(Fore.GREEN + "  Bio         : " + Fore.WHITE + str(data.get("bio","")))
        print(Fore.GREEN + "  Company     : " + Fore.WHITE + str(data.get("company","")))
        print(Fore.GREEN + "  Location    : " + Fore.WHITE + str(data.get("location","")))
        print(Fore.GREEN + "  Email       : " + Fore.WHITE + str(data.get("email","")))
        print(Fore.GREEN + "  Blog        : " + Fore.WHITE + str(data.get("blog","")))
        print(Fore.GREEN + "  Twitter     : " + Fore.WHITE + str(data.get("twitter_username","")))
        print(Fore.GREEN + "  Repos       : " + Fore.WHITE + str(data.get("public_repos","")))
        print(Fore.GREEN + "  Gists       : " + Fore.WHITE + str(data.get("public_gists","")))
        print(Fore.GREEN + "  Followers   : " + Fore.WHITE + str(data.get("followers","")))
        print(Fore.GREEN + "  Following   : " + Fore.WHITE + str(data.get("following","")))
        print(Fore.GREEN + "  Created     : " + Fore.WHITE + str(data.get("created_at","")))
        print(Fore.GREEN + "  Updated     : " + Fore.WHITE + str(data.get("updated_at","")))
        print(Fore.GREEN + "  Profile URL : " + Fore.CYAN  + str(data.get("html_url","")))

        # Repos
        r2 = requests.get(f"https://api.github.com/users/{username}/repos?per_page=10&sort=updated", timeout=10)
        repos = r2.json()
        if isinstance(repos, list) and repos:
            print(Fore.YELLOW + "\n  Recent Repositories:")
            for repo in repos[:10]:
                stars = repo.get("stargazers_count",0)
                lang  = repo.get("language","")
                print(Fore.WHITE + f"    • {repo.get('name',''):<35} ⭐{stars:<5} {lang}")
        separator()
    except Exception as e:
        print_error(str(e))

# ── 37: Reddit User Analyzer ──────────────────────────────────────────────────
def reddit_analyzer():
    print_info("Reddit User Analyzer")
    username = input(Fore.CYAN + "  Enter Reddit username: ").strip()
    try:
        headers = {"User-Agent": "BLACKOUT-OSINT/1.0"}
        r = requests.get(f"https://www.reddit.com/user/{username}/about.json", headers=headers, timeout=10)
        data = r.json().get("data",{})
        separator()
        print(Fore.GREEN + "  Username    : " + Fore.WHITE + str(data.get("name","")))
        print(Fore.GREEN + "  Karma (Post): " + Fore.WHITE + str(data.get("link_karma","")))
        print(Fore.GREEN + "  Karma (Cmnt): " + Fore.WHITE + str(data.get("comment_karma","")))
        print(Fore.GREEN + "  Total Karma : " + Fore.WHITE + str(data.get("total_karma","")))
        created = data.get("created_utc","")
        if created:
            from datetime import datetime
            dt = datetime.utcfromtimestamp(float(created)).strftime("%Y-%m-%d")
            print(Fore.GREEN + "  Created     : " + Fore.WHITE + dt)
        print(Fore.GREEN + "  Verified    : " + Fore.WHITE + str(data.get("verified","")))
        print(Fore.GREEN + "  Gold        : " + Fore.WHITE + str(data.get("is_gold","")))
        print(Fore.GREEN + "  Mod         : " + Fore.WHITE + str(data.get("is_mod","")))
        print(Fore.GREEN + "  Profile URL : " + Fore.CYAN  + f"https://www.reddit.com/user/{username}")

        # Recent posts
        r2 = requests.get(f"https://www.reddit.com/user/{username}/submitted.json?limit=5", headers=headers, timeout=10)
        posts = r2.json().get("data",{}).get("children",[])
        if posts:
            print(Fore.YELLOW + "\n  Recent Posts:")
            for p in posts[:5]:
                pd = p.get("data",{})
                print(Fore.WHITE + f"    • r/{pd.get('subreddit','')} - {pd.get('title','')[:60]}")
        separator()
    except Exception as e:
        print_error(str(e))

# ── 38: TikTok Profile Lookup ─────────────────────────────────────────────────
def tiktok_lookup():
    print_info("TikTok Profile Lookup")
    username = input(Fore.CYAN + "  Enter TikTok username (without @): ").strip()
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Accept-Language": "en-US,en;q=0.9",
        }
        r = requests.get(f"https://www.tiktok.com/@{username}", headers=headers, timeout=10)
        separator()
        if r.status_code == 200:
            text = r.text
            # Extract JSON data
            m = re.search(r'<script id="__UNIVERSAL_DATA_FOR_REHYDRATION__"[^>]*>(.*?)</script>', text, re.DOTALL)
            if m:
                try:
                    jdata = json.loads(m.group(1))
                    user_info = jdata.get("__DEFAULT_SCOPE__",{}).get("webapp.user-detail",{}).get("userInfo",{})
                    user  = user_info.get("user",{})
                    stats = user_info.get("stats",{})
                    print(Fore.GREEN + "  Username    : " + Fore.WHITE + str(user.get("uniqueId","")))
                    print(Fore.GREEN + "  Nickname    : " + Fore.WHITE + str(user.get("nickname","")))
                    print(Fore.GREEN + "  Bio         : " + Fore.WHITE + str(user.get("signature","")))
                    print(Fore.GREEN + "  Verified    : " + Fore.WHITE + str(user.get("verified","")))
                    print(Fore.GREEN + "  Followers   : " + Fore.WHITE + str(stats.get("followerCount","")))
                    print(Fore.GREEN + "  Following   : " + Fore.WHITE + str(stats.get("followingCount","")))
                    print(Fore.GREEN + "  Likes       : " + Fore.WHITE + str(stats.get("heartCount","")))
                    print(Fore.GREEN + "  Videos      : " + Fore.WHITE + str(stats.get("videoCount","")))
                except:
                    print(Fore.YELLOW + "  Could not parse profile data.")
            else:
                print(Fore.YELLOW + "  Could not extract profile data (may require login).")
            print(Fore.GREEN + "  Profile URL : " + Fore.CYAN + f"https://www.tiktok.com/@{username}")
        else:
            print(Fore.RED + f"  Status: {r.status_code}")
        separator()
    except Exception as e:
        print_error(str(e))

# ── 39: Pastebin Search ───────────────────────────────────────────────────────
def pastebin_search():
    print_info("Pastebin Search")
    query = input(Fore.CYAN + "  Enter search query (email, username, domain, etc.): ").strip()
    separator()
    print(Fore.YELLOW + "  Generating search URLs for Pastebin & paste sites:\n")
    encoded = requests.utils.quote(query)
    sources = [
        ("Google Dork - Pastebin",  f"https://www.google.com/search?q=site:pastebin.com+\"{query}\""),
        ("Google Dork - Ghostbin",  f"https://www.google.com/search?q=site:ghostbin.com+\"{query}\""),
        ("Google Dork - Hastebin",  f"https://www.google.com/search?q=site:hastebin.com+\"{query}\""),
        ("Google Dork - Rentry",    f"https://www.google.com/search?q=site:rentry.co+\"{query}\""),
        ("Psbdmp Search",           f"https://psbdmp.ws/api/search/{encoded}"),
    ]
    for label, url in sources:
        print(Fore.GREEN + f"  {label:<30}" + Fore.CYAN + f" {url}")

    # Try psbdmp API
    try:
        r = requests.get(f"https://psbdmp.ws/api/search/{encoded}", timeout=10)
        if r.status_code == 200:
            data = r.json()
            pastes = data.get("data",[])
            if pastes:
                print(Fore.RED + Style.BRIGHT + f"\n  ⚠ Found {len(pastes)} paste(s) on psbdmp:\n")
                for p in pastes[:10]:
                    print(Fore.WHITE + f"    • https://pastebin.com/{p.get('id','')}  {p.get('time','')}")
    except:
        pass
    separator()
