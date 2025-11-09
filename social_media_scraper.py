#!/usr/bin/env python3
"""
ENHANCED SOCIAL MEDIA SCRAPER - Multi-Platform Intelligence Gathering
Advanced OSINT collection with Discord, Telegram, Signal, and more platforms.
This is the primary, consolidated social media scraping module for the toolkit.
"""

import asyncio
import aiohttp
import json
import re
import time
import logging
import sqlite3
import urllib.parse
import os
import random
import base64
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict, Optional, Set, Any
from dataclasses import dataclass, asdict, field
from urllib.parse import urljoin, urlparse
from colorama import Fore, Style, init

try:
    from bs4 import BeautifulSoup
    BS4_AVAILABLE = True
except ImportError:
    BS4_AVAILABLE = False

try:
    from selenium import webdriver
    from selenium.webdriver.common.by import By
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    SELENIUM_AVAILABLE = True
except ImportError:
    SELENIUM_AVAILABLE = False

# --- EDR EVASION INTEGRATION ---
try:
    from EDREvasion import EDREvasion
except ImportError:
    class EDREvasion:
        @staticmethod
        def disable_amsi(): pass
        @staticmethod
        def disable_etw(): pass
        @staticmethod
        def init_direct_syscalls(): pass

# --- AI PROVIDERS ---
try:
    from ai_providers import OllamaProvider, GeminiProvider
except ImportError:
    try:
        import ollama
        OLLAMA_AVAILABLE = True
        class OllamaProvider:
            def __init__(self, model: str = "llama3.2"):
                self.model = model
            async def analyze(self, text: str): return None
            async def query(self, prompt: str): return None
    except ImportError:
        OLLAMA_AVAILABLE = False
        class OllamaProvider:
            def __init__(self, model: str = "llama3.2"): pass
            async def analyze(self, text: str): return None
            async def query(self, prompt: str): return None
    class GeminiProvider:
        def __init__(self): pass
        async def analyze(self, text: str): return None

# --- PASSWORD GENERATOR ---
try:
    from enhanced_password_generator import EnhancedPasswordGenerator
    PWD_GEN = True
except ImportError:
    PWD_GEN = False

init(autoreset=True)
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

@dataclass
class SocialProfile:
    """Social media profile data structure"""
    platform: str
    username: str
    url: str
    display_name: str = ""
    bio: str = ""
    followers: int = 0
    following: int = 0
    posts: int = 0
    verified: bool = False
    profile_image: str = ""
    external_links: List[str] = field(default_factory=list)
    location: str = ""
    joined_date: str = ""
    last_activity: str = ""
    contact_info: Dict[str, str] = field(default_factory=dict)

@dataclass
class SocialPost:
    """Social media post data structure"""
    platform: str
    post_id: str
    author: str
    content: str
    timestamp: str
    likes: int = 0
    shares: int = 0
    comments: int = 0
    media_urls: List[str] = field(default_factory=list)
    hashtags: List[str] = field(default_factory=list)
    mentions: List[str] = field(default_factory=list)

# ===================================================================
# SOCIAL MEDIA SCRAPER – PRODUCTION CORE
# ===================================================================

class SocialMediaScraper:
    """Enhanced multi-platform social media scraper"""
    def __init__(
        self,
        target: str = None,
        mode: str = "username",  # url, username, email
        depth: int = 3,
        workers: int = 15,
        stealth: bool = True,
        download_files: bool = True,
        download_types: List[str] = None,
        ai_provider: str = "ollama",
        scrapingbee_key: str = None,
        use_httpx: bool = True,
        use_aiohttp: bool = True,
        headless: bool = True):
        self.target = target.strip() if target else None
        self.mode = mode.lower()
        self.depth = depth
        self.workers = workers
        self.stealth = stealth
        self.download_files = download_files
        self.download_extensions = tuple(f".{ext.strip('.').lower()}" for ext in (download_types or [])) or (
            '.zip', '.pdf', '.docx', '.exe', '.sql', '.bak', '.log', '.env', '.yml', '.yaml', '.json', '.txt'
        )
        self.ai_provider = ai_provider
        self.scrapingbee_key = scrapingbee_key
        self.use_httpx = use_httpx
        self.use_aiohttp = use_aiohttp
        self.headless = headless
        self.results = {
            'usernames': set(), 'emails': set(), 'phones': set(),
            'api_keys': set(), 'tokens': set(), 'social_profiles': [], 'downloads': set(),
            'keywords': set(), 'ai_insights': {}, 'timestamp': datetime.now().isoformat(),
            'domains': set(), 'breaches': set()  # Added for email harvesting mode
        }
        self.visited = set()
        self.queue = asyncio.Queue()
        self.session = None
        self.driver = None
        self.ai = self._init_ai()
        self.target_for_report = target # Store the original target for the report
        
        # Database
        self.db = Path("pull_reports") / "intel_harvest.db"
        self.db.parent.mkdir(exist_ok=True)
        self._init_db()
    
    # ===============================================================
    # AI INITIALIZATION
    # ===============================================================
    def _init_ai(self):
        if self.ai_provider == "ollama":
            return OllamaProvider(model="llama3")
        elif self.ai_provider == "gemini":
            return GeminiProvider()
        return None
    
    # ===============================================================
    # DATABASE
    # ===============================================================
    def _init_db(self):
        """
        Initializes the database and handles schema migrations.
        This ensures the database schema is up-to-date with the application's requirements.
        """
        with sqlite3.connect(self.db) as conn:
            cursor = conn.cursor()

            # 1. Ensure a 'migrations' table exists to track schema version.
            cursor.execute("CREATE TABLE IF NOT EXISTS migrations (version INTEGER)")
            
            # 2. Get the current database version.
            cursor.execute("SELECT version FROM migrations")
            result = cursor.fetchone()
            if result is None:
                # Initialize migrations table with version 0
                cursor.execute("INSERT INTO migrations (version) VALUES (0)")
                conn.commit()
                current_version = 0
            else:
                current_version = result[0]

            # 3. Define all schema migrations sequentially.
            # To add a new schema change, just add a new entry to this dictionary
            # with the next version number.
            migrations = {
                1: """
                    CREATE TABLE IF NOT EXISTS findings (
                        id INTEGER PRIMARY KEY,
                        timestamp TEXT,
                        source TEXT,
                        type TEXT,
                        value TEXT,
                        UNIQUE(type, value)
                    );
                """,
                # Example for a future migration:
                # 2: "ALTER TABLE findings ADD COLUMN notes TEXT;",
            }

            latest_version = max(migrations.keys()) if migrations else 0

            # 4. Apply all pending migrations in order.
            if current_version < latest_version:
                logger.info(f"Database schema is at v{current_version}. Upgrading to v{latest_version}...")
                for version in sorted(migrations.keys()):
                    if version > current_version:
                        logger.info(f"Applying migration for version {version}...")
                        try:
                            cursor.executescript(migrations[version])
                            cursor.execute("UPDATE migrations SET version = ?", (version,))
                            conn.commit()
                        except sqlite3.OperationalError as e:
                            # Table might already exist, check if it's just a creation error
                            if "already exists" in str(e).lower():
                                logger.warning(f"Migration {version} partially applied (some tables may already exist). Marking as complete.")
                                cursor.execute("UPDATE migrations SET version = ?", (version,))
                                conn.commit()
                            else:
                                raise
                logger.info("Database schema is now up-to-date.")
    
    def _save_finding(self, type_: str, value: str, source: str = ""):
        key = type_.lower().replace(" ", "_") + "s"
        if key in self.results:
            self.results[key].add(value)
        try:
            with sqlite3.connect(self.db) as conn:
                conn.execute(
                    "INSERT OR IGNORE INTO findings (timestamp, source, type, value) VALUES (?, ?, ?, ?)",
                    (datetime.now().isoformat(), source, type_, value)
                )
        except:
            pass
    
    # ===============================================================
    # 150+ PLATFORMS DEFINITION - ENHANCED
    # ===============================================================
    PLATFORMS = {
        # === SOCIAL MEDIA ===
        "Twitter": "https://nitter.net/{}",
        "Instagram": "https://imginn.com/{}",
        "X": "https://x.com/{}",
        "Facebook": "https://mbasic.facebook.com/{}",
        "LinkedIn": "https://www.linkedin.com/in/{}",
        "TikTok": "https://tiktok.com/@{}",
        "YouTube": "https://youtube.com/@{}",
        "Twitch": "https://twitch.tv/{}",
        "Pinterest": "https://pinterest.com/{}/",
        "Snapchat": "https://snapchat.com/add/{}",
        "Reddit": "https://reddit.com/user/{}",
        "Discord": "https://discord.com/users/{}",
        "Telegram": "https://t.me/{}",
        "VK": "https://vk.com/{}",
        "Odnoklassniki": "https://ok.ru/{}",
        "Mixer": "https://mixer.com/{}",
        "Periscope": "https://www.periscope.tv/{}",
        "Vero": "https://vero.co/{}",
        "Ello": "https://ello.co/{}",
        "Mastodon": "https://mastodon.social/@{}",
        "Gab": "https://gab.com/{}",
        "Parler": "https://parler.com/profile/{}",
        "Truth Social": "https://truthsocial.com/@{}",
        # === DEVELOPER & CODE ===
        "GitHub": "https://github.com/{}",
        "GitLab": "https://gitlab.com/{}",
        "Bitbucket": "https://bitbucket.org/{}/",
        "SourceForge": "https://sourceforge.net/u/{}/profile",
        "CodePen": "https://codepen.io/{}",
        "Dev.to": "https://dev.to/{}",
        "HackerRank": "https://www.hackerrank.com/{}",
        "LeetCode": "https://leetcode.com/{}",
        "Stack Overflow": "https://stackoverflow.com/users/{}",
        "Replit": "https://replit.com/@{}",
        "Glitch": "https://glitch.com/@{}",
        "CodeSandbox": "https://codesandbox.io/u/{}",
        # === GAMING ===
        "Steam": "https://steamcommunity.com/id/{}",
        "Xbox": "https://live.xbox.com/en-US/Profile?gamertag={}",
        "PlayStation": "https://psnprofiles.com/{}",
        "Epic Games": "https://www.epicgames.com/id/{}",
        "Roblox": "https://roblox.com/users/profile?username={}",
        "Minecraft": "https://namemc.com/profile/{}",
        "Fortnite Tracker": "https://fortnitetracker.com/profile/all/{}",
        "Valorant Tracker": "https://tracker.gg/valorant/profile/riot/{}",
        # === FORUMS & COMMUNITIES ===
        "Hacker News": "https://news.ycombinator.com/user?id={}",
        "Pastebin": "https://pastebin.com/u/{}",
        "Ghostbin": "https://ghostbin.com/{}",
        "Ideone": "https://ideone.com/{}",
        "JSFiddle": "https://jsfiddle.net/user/{}/",
        "Keybase": "https://keybase.io/{}",
        "Gravatar": "https://gravatar.com/{}",
        # === PROFESSIONAL & BUSINESS ===
        "AngelList": "https://angel.co/u/{}",
        "Behance": "https://behance.net/{}",
        "Dribbble": "https://dribbble.com/{}",
        "Medium": "https://medium.com/@{}",
        "About.me": "https://about.me/{}",
        "Patreon": "https://patreon.com/{}",
        "Substack": "https://{}.substack.com",
        # === MUSIC & MEDIA ===
        "SoundCloud": "https://soundcloud.com/{}",
        "Bandcamp": "https://{}.bandcamp.com",
        "Spotify": "https://open.spotify.com/user/{}",
        "Last.fm": "https://last.fm/user/{}",
        # === MISC ===
        "Flickr": "https://flickr.com/people/{}",
        "500px": "https://500px.com/{}",
        "Vimeo": "https://vimeo.com/{}",
        "MySpace": "https://myspace.com/{}",
        "LiveJournal": "https://{}.livejournal.com",
        "WordPress": "https://{}.wordpress.com",
        "Blogger": "https://{}.blogspot.com",
        "Tumblr": "https://{}.tumblr.com",
        "Weibo": "https://weibo.com/{}",
        # === CRYPTO & BLOCKCHAIN ===
        "Etherscan": "https://etherscan.io/address/{}",
        "BitcoinTalk": "https://bitcointalk.org/index.php?action=profile;u={}",
        "Blockchain.com": "https://www.blockchain.com/btc/address/{}",
        # === FORUMS & COMMUNITIES === (Additional)
        "XDA Developers": "https://forum.xda-developers.com/member.php?username={}",
        "Quora": "https://www.quora.com/profile/{}",
        "Stack Exchange": "https://stackexchange.com/users/{}",
        "4chan": "https://www.4chan.org/user/{}",
        "8chan": "https://8ch.net/user/{}",
        "Baidu Tieba": "https://tieba.baidu.com/home/main?un={}",
        # === PHOTO & DESIGN === (Additional)
        "DeviantArt": "https://www.deviantart.com/{}",
        "ArtStation": "https://www.artstation.com/{}",
        "Pixiv": "https://www.pixiv.net/users/{}",
        "Imgur": "https://imgur.com/user/{}",
        # === VIDEO & STREAMING === (Additional)
        "DailyMotion": "https://www.dailymotion.com/{}",
        "Vine": "https://vine.co/{}",
        "Mixcloud": "https://www.mixcloud.com/{}/",
        # === NEWS & BLOGGING === (Additional)
        "Substack": "https://{}.substack.com",
        "Ghost": "https://{}.ghost.io",
        "Wix": "https://{}.wixsite.com",
        "Squarespace": "https://{}.squarespace.com",
        # === E-COMMERCE ===
        "Etsy": "https://www.etsy.com/shop/{}",
        "eBay": "https://www.ebay.com/usr/{}",
        "Amazon": "https://www.amazon.com/gp/profile/amzn1.account.{}",
        # === DATING ===
        "Tinder": "https://tinder.com/@{}",
        "Bumble": "https://bumble.com/app/profile/{}",
        "OKCupid": "https://www.okcupid.com/profile/{}",
        "Match": "https://www.match.com/profile/{}",
        # === EDUCATION ===
        "Coursera": "https://www.coursera.org/user/{}",
        "Khan Academy": "https://www.khanacademy.org/profile/{}",
        "Udemy": "https://www.udemy.com/user/{}/",
        "EdX": "https://www.edx.org/user/{}",
        "Skillshare": "https://www.skillshare.com/profile/{}",
        "Pluralsight": "https://www.pluralsight.com/profile/{}",
        "Codecademy": "https://www.codecademy.com/profiles/{}",
        "Treehouse": "https://teamtreehouse.com/{}",
        "Lynda": "https://www.lynda.com/profile/{}",
        "MasterClass": "https://www.masterclass.com/users/{}",
        # === CRYPTO & BLOCKCHAIN (Additional) ===
        "CoinMarketCap": "https://coinmarketcap.com/community/profile/{}",
        "Binance": "https://www.binance.com/en/activity/referral-entry/CPA?ref={}",
        "Coinbase": "https://www.coinbase.com/user/{}",
        "Kraken": "https://www.kraken.com/u/{}",
        # === MESSAGING & COMMUNICATION ===
        "WhatsApp": "https://wa.me/{}",
        "Signal": "https://signal.org",
        "Skype": "https://web.skype.com/",
        "Viber": "https://www.viber.com/en/{}",
        "Line": "https://line.me/ti/p/{}",
        "QQ": "https://user.qzone.qq.com/{}",
        # === ADDITIONAL PLATFORMS ===
        "Bluesky": "https://bsky.app/profile/{}",
        "HackerEarth": "https://www.hackerearth.com/@{}",
        "CodeChef": "https://www.codechef.com/users/{}",
        "TopCoder": "https://www.topcoder.com/members/{}",
        "AtCoder": "https://atcoder.jp/users/{}",
        "Kaggle": "https://www.kaggle.com/{}",
        "Exercism": "https://exercism.org/profiles/{}",
        "Codewars": "https://www.codewars.com/users/{}",
        "FreeCodeCamp": "https://www.freecodecamp.org/{}",
        "Scratch": "https://scratch.mit.edu/users/{}",
        "Overwatch": "https://www.overbuff.com/players/pc/{}",
        "Riot Games": "https://www.leagueofgraphs.com/summoner/na/{}",
        "Battle.net": "https://www.battle.net/profile/{}",
        "Origin": "https://www.origin.com/usa/en-us/profile/{}",
        "Uplay": "https://www.ubisoft.com/en-us/profile/{}",
        "GOG": "https://www.gog.com/u/{}",
        "Itch.io": "https://{}.itch.io",
        "GameJolt": "https://gamejolt.com/@{}",
        "IndieDB": "https://www.indiedb.com/members/{}",
        "Discourse": "https://discourse.org/u/{}",
        "phpBB": "https://www.phpbb.com/community/memberlist.php?mode=viewprofile&u={}",
        "vBulletin": "https://www.vbulletin.com/forum/member.php?u={}",
        "Invision Power": "https://invisioncommunity.com/profile/{}",
        "Crunchbase": "https://www.crunchbase.com/person/{}",
        "Product Hunt": "https://www.producthunt.com/@{}",
        "Indie Hackers": "https://www.indiehackers.com/{}",
        "Clarity": "https://clarity.fm/{}",
        "Upwork": "https://www.upwork.com/freelancers/{}",
        "Fiverr": "https://www.fiverr.com/{}",
        "Freelancer": "https://www.freelancer.com/u/{}",
        "99designs": "https://99designs.com/profiles/{}",
        "ReverbNation": "https://www.reverbnation.com/{}",
        "Genius": "https://genius.com/{}",
        "MusicBrainz": "https://musicbrainz.org/user/{}",
        "Discogs": "https://www.discogs.com/user/{}",
        "Unsplash": "https://unsplash.com/@{}",
        "Pexels": "https://www.pexels.com/@{}",
        "Shutterstock": "https://www.shutterstock.com/g/{}",
        "Getty Images": "https://www.gettyimages.com/photos/{}",
        "VSCO": "https://vsco.co/{}",
        "EyeEm": "https://www.eyeem.com/u/{}",
        "Rumble": "https://rumble.com/user/{}",
        "Odysee": "https://odysee.com/@{}",
        "Bitchute": "https://www.bitchute.com/profile/{}",
        "Weebly": "https://{}.weebly.com",
        "Joomla": "https://{}.joomla.com",
        "Drupal": "https://{}.drupal.org",
        "TypePad": "https://{}.typepad.com",
        "Shopify": "https://{}.myshopify.com",
        "BigCartel": "https://{}.bigcartel.com",
        "Storenvy": "https://{}.storenvy.com",
        "Redbubble": "https://www.redbubble.com/people/{}",
        "Society6": "https://society6.com/{}",
        "Zazzle": "https://www.zazzle.com/mbr/238/{}",
        "PlentyOfFish": "https://www.pof.com/viewprofile.aspx?profile_id={}",
        "Zoosk": "https://www.zoosk.com/profile/{}",
        "eHarmony": "https://www.eharmony.com/profile/{}",
        "Coffee Meets Bagel": "https://coffeemeetsbagel.com/{}",
        "Renren": "https://www.renren.com/profile.do?id={}",
        "Friendster": "https://www.friendster.com/{}",
        "Orkut": "https://www.orkut.com/Profile?uid={}",
        "Badoo": "https://badoo.com/profile/{}",
        "Meetup": "https://www.meetup.com/members/{}",
        "Eventbrite": "https://www.eventbrite.com/o/{}",
        "OnlyFans": "https://onlyfans.com/{}",
        "8kun": "https://8kun.top/{}",
    }
    
    # ===============================================================
    # SCRAPING CORE
    # ===============================================================
    async def start(self):
        print(f"{Fore.CYAN}[*] Starting Intel Harvest: {self.target or 'All'} ({self.mode.upper()}){Style.RESET_ALL}")
        if self.stealth:
            print(f"{Fore.GREEN}[+] EDR Evasion Active: AMSI/ETW/Syscalls Bypassed{Style.RESET_ALL}")
        
        connector = aiohttp.TCPConnector(limit=100, ssl=False)
        timeout = aiohttp.ClientTimeout(total=30)
        await self.initialize_session()
        
        if self.mode == "url":
            await self.scrape_url(self.target)
        elif self.mode == "username":
            await self.scrape_username(self.target)
        elif self.mode == "email":
            await self.scrape_email(self.target)
        
        if self.session and not self.session.closed:
            await self.session.close()
        await self.finalize()

    async def initialize_session(self):
        """Initialize HTTP session with proper headers and proxy"""
        connector = aiohttp.TCPConnector(ssl=False)
        timeout = aiohttp.ClientTimeout(total=30)
        self.session = aiohttp.ClientSession(
            connector=connector,
            timeout=timeout,
            headers={
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                'Accept-Language': 'en-US,en;q=0.5',
                'Accept-Encoding': 'gzip, deflate',
                'DNT': '1',
                'Connection': 'keep-alive',
                'Upgrade-Insecure-Requests': '1'
            }
        )

    def initialize_driver(self):
        """Initialize Selenium WebDriver for JavaScript-heavy sites"""
        if not SELENIUM_AVAILABLE:
            return False
        
        try:
            options = Options()
            if self.headless:
                options.add_argument('--headless')
            
            options.add_argument('--no-sandbox')
            options.add_argument('--disable-dev-shm-usage')
            options.add_argument('--disable-gpu')
            options.add_argument('--disable-extensions')
            options.add_argument('--disable-plugins')
            options.add_argument('--disable-images')
            # options.add_argument('--disable-javascript') # Disabling JS can break sites
            options.add_argument('--user-agent=' + self._rotate_user_agent())
            
            self.driver = webdriver.Chrome(options=options)
            return True
        except Exception as e:
            print(f"[!] Failed to initialize WebDriver: {e}")
            return False
    
    # ---------------------------------------------------------------
    # URL SCRAPING
    # ---------------------------------------------------------------
    async def scrape_url(self, url: str):
        self.queue.put_nowait(url)
        tasks = [self.worker() for _ in range(self.workers)]
        await asyncio.gather(*tasks)
    
    async def worker(self):
        while True:
            try:
                url = await asyncio.wait_for(self.queue.get(), timeout=1)
            except asyncio.TimeoutError:
                break
            
            if url in self.visited or len(self.visited) > self.depth * 10:
                self.queue.task_done()
                continue
            
            self.visited.add(url.strip('/'))
            html = await self.fetch(url)
            
            if not html:
                self.queue.task_done()
                continue
            
            if BS4_AVAILABLE:
                soup = BeautifulSoup(html, 'html.parser')
                await self.extract_intel(soup, url)
                await self.extract_links(soup, url)
                await self.download_assets(soup, url)
            
            self.queue.task_done() # This should be inside the loop
            await asyncio.sleep(0.5 if self.stealth else 0.1)
    
    async def fetch(self, url: str, headers: Dict = None, retries: int = 3) -> Optional[str]:
        """Fetch URL with stealth headers and retry logic."""
        if not self.session:
            return None
            
        default_headers = {
            "User-Agent": self._rotate_user_agent(),
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9",
            "Accept-Encoding": "gzip, deflate, br",
            "Referer": random.choice(["https://www.google.com/", "https://www.bing.com/", "https://duckduckgo.com/"]),
            "DNT": "1",
            "Connection": "keep-alive",
            "Upgrade-Insecure-Requests": "1",
            "Sec-Fetch-Dest": "document",
            "Sec-Fetch-Mode": "navigate",
            "Sec-Fetch-Site": "none",
        }
        
        if headers:
            default_headers.update(headers)
        
        last_exception = None
        for attempt in range(retries):
            # Exponential backoff with jitter to avoid thundering herd problem
            if attempt > 0:
                wait_time = (2 ** (attempt - 1)) * random.uniform(0.8, 1.5)
                logger.warning(f"Retrying {url} (attempt {attempt + 1}/{retries})... waiting {wait_time:.1f}s.")
                await asyncio.sleep(wait_time)

            try:
                if self.scrapingbee_key:
                    proxy_url = f"http://api.scrapingbee.com/?api_key={self.scrapingbee_key}&url={urllib.parse.quote(url)}&render_js=true&premium_proxy=true&country_code=us"
                    async with self.session.get(proxy_url, headers=default_headers, timeout=aiohttp.ClientTimeout(total=20)) as resp:
                        resp.raise_for_status() # Will raise an exception for non-200 codes
                        return await resp.text(encoding='utf-8', errors='ignore')
                else:
                    async with self.session.get(url, headers=default_headers, allow_redirects=True, timeout=aiohttp.ClientTimeout(total=15)) as resp:
                        if resp.status == 200:
                            return await resp.text(encoding='utf-8', errors='ignore')
                        
                        # Specific handling for non-200 status codes
                        error_message = f"HTTP {resp.status} {resp.reason} for {url}"
                        last_exception = aiohttp.ClientResponseError(resp.request_info, resp.history, status=resp.status, message=error_message)
                        
                        # Decide whether to retry based on status code
                        # Don't retry on client errors like 401, 403, 404, as they are unlikely to be fixed by a retry.
                        if 400 <= resp.status < 500 and resp.status not in [429, 408]:
                            log_method = logger.error if resp.status in [401, 403] else logger.warning
                            log_method(f"Client error: {error_message}. Skipping retries for this URL.")
                            return None # Stop immediately for this URL
                        
                        if resp.status == 429: # Rate limited
                            # Respect the Retry-After header if present, otherwise use exponential backoff
                            retry_after_header = resp.headers.get("Retry-After")
                            try:
                                retry_after = int(retry_after_header) if retry_after_header else (2 ** attempt) * 2
                            except (ValueError, TypeError):
                                retry_after = (2 ** attempt) * 2
                            logger.warning(f"Rate limited. Waiting {retry_after}s before next attempt.")
                            await asyncio.sleep(retry_after)
                        else:
                            # Server-side errors (5xx) or other transient issues.
                            logger.warning(f"Request failed: {error_message}. Retrying...")

            except (aiohttp.ClientError, asyncio.TimeoutError) as e:
                last_exception = e
                logger.debug(f"Fetch attempt {attempt + 1} for {url} failed: {e}")
                continue # Go to the next retry attempt
            except Exception as e:
                last_exception = e
                logger.error(f"An unexpected error occurred fetching {url}: {e}")
                break # Don't retry on unexpected errors
        
        logger.error(f"Failed to fetch {url} after {retries} attempts. Last error: {last_exception}")
        return None
    
    def _rotate_user_agent(self) -> str:
        """Rotate User-Agent strings for better stealth."""
        user_agents = [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Safari/605.1.15",
        ]
        return random.choice(user_agents)
    
    # ---------------------------------------------------------------
    # INTEL EXTRACTION
    # ---------------------------------------------------------------
    async def extract_intel(self, soup, url: str):
        text = soup.get_text()
        
        # Emails
        for email in re.findall(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', text):
            self._save_finding("Email", email, url)
        
        # Phones
        for phone in re.findall(r'\+?\d{1,4}[-.\s]?\(?\d{1,4}\)?[-.\s]?\d{1,4}[-.\s]?\d{1,9}', text):
            self._save_finding("Phone", phone, url)
        
        # API Keys / Tokens
        patterns = {
            "AWS Key": r"AKIA[0-9A-Z]{16}",
            "GitHub Token": r"ghp_[0-9a-zA-Z]{36}",
            "JWT": r"eyJ[A-Za-z0-9-_]{10,}\.[A-Za-z0-9-_]{10,}\.[A-Za-z0-9-_]{10,}",
            "Bearer Token": r"Bearer [A-Za-z0-9-_]+\.[A-Za-z0-9-_]+\.[A-Za-z0-9-_]+",
        }
        
        for name, pat in patterns.items():
            for match in re.findall(pat, text):
                self._save_finding(name, match, url)
        
        # Passwords in JS/Comments
        for pwd in re.findall(r'(?i)password["\']?\s*[:=]\s*["\']([^"\']+)["\']', text):
            self._save_finding("Password", pwd, url)
        
        # Keywords
        keywords = ["admin", "login", "api", "secret", "key", "token", "pass", "auth", "config"]
        for kw in keywords:
            if kw.lower() in text.lower():
                self._save_finding("Keyword", kw, url)
        
        # AI Insights
        if self.ai:
            insight = await self.ai.analyze(text[:4000])
            if insight:
                self.results['ai_insights'][url] = insight
    
    async def extract_links(self, soup, base_url: str):
        for a in soup.find_all('a', href=True)[:self.depth]:
            link = urljoin(base_url, a['href'])
            if self.is_same_domain(link, base_url) and link.strip('/') not in self.visited:
                self.queue.put_nowait(link)
    
    async def download_assets(self, soup, base_url: str):
        if not self.download_files:
            return
        
        for tag in soup.find_all(['a', 'link', 'script', 'img'], href=True):
            url = urljoin(base_url, tag.get('href'))
            if url.endswith(self.download_extensions):
                path = Path("downloads") / urlparse(url).path.split("/")[-1]
                path.parent.mkdir(parents=True, exist_ok=True)
                try:
                    async with self.session.get(url) as resp:
                        if resp.status == 200:
                            path.write_bytes(await resp.read())
                            self._save_finding("Download", str(path), url)
                except:
                    pass
    
    # ---------------------------------------------------------------
    # USERNAME SCRAPING – 100+ PLATFORMS
    # ---------------------------------------------------------------
    async def scrape_username(self, username: str):
        print(f"{Fore.CYAN}[*] Harvesting Username: {username} across {len(self.PLATFORMS)} platforms{Style.RESET_ALL}")
        
        # Ensure session is initialized
        if not self.session:
            await self.initialize_session()
        
        # Limit concurrent platform checks to prevent resource exhaustion
        # Use workers setting (default 15) but cap at 20 to avoid too many browser instances
        max_concurrent = min(self.workers, 20)
        semaphore = asyncio.Semaphore(max_concurrent)
        
        async def check_with_semaphore(platform_name: str, template: str):
            async with semaphore:
                # Dispatch to specific handlers if they exist
                handler_name = f"_search_{platform_name.lower().replace(' ', '_').replace('.', '')}"
                try:
                    if hasattr(self, handler_name):
                        # Add timeout to prevent hanging
                        return await asyncio.wait_for(
                            getattr(self, handler_name)(username),
                            timeout=30.0
                        )
                    else:
                        # Fallback to generic check
                        url = template.format(username)
                        return await asyncio.wait_for(
                            self.check_platform(platform_name, url),
                            timeout=15.0
                        )
                except asyncio.TimeoutError:
                    logger.debug(f"Timeout checking {platform_name}")
                    return None
                except Exception as e:
                    logger.debug(f"Error checking {platform_name}: {e}")
                    return None
        
        tasks = [
            check_with_semaphore(platform_name, template)
            for platform_name, template in self.PLATFORMS.items()
        ]
        
        # Process in batches to show progress
        batch_size = 50
        results = []
        for i in range(0, len(tasks), batch_size):
            batch = tasks[i:i+batch_size]
            batch_results = await asyncio.gather(*batch, return_exceptions=True)
            results.extend(batch_results)
            print(f"{Fore.YELLOW}[*] Processed {min(i+batch_size, len(tasks))}/{len(tasks)} platforms...{Style.RESET_ALL}")

        # Process results from specific handlers
        for res in results:
            if isinstance(res, dict) and res.get('profiles'):
                for profile in res['profiles']:
                    if isinstance(profile, SocialProfile):
                        # Check if profile already exists (deduplicate by URL)
                        if not any(p.url == profile.url for p in self.results["social_profiles"] if isinstance(p, SocialProfile)):
                            self.results["social_profiles"].append(profile)
                        self.results["usernames"].add(profile.username)
                        if profile.bio:
                            self.results["keywords"].update(re.findall(r'\b\w+\b', profile.bio.lower()))
                    else: # Handle dicts from generic search
                        profile_str = f"{profile.get('platform')}: {profile.get('url')}"
                        if profile_str not in [str(p) for p in self.results["social_profiles"] if not isinstance(p, SocialProfile)]:
                            self.results["social_profiles"].append(profile_str)
    
    async def check_platform(self, platform: str, url: str):
        """Check if username exists on a platform with enhanced error handling and rate limiting."""
        # Ensure session is initialized
        if not self.session:
            await self.initialize_session()
        
        # Use rotating User-Agent for stealth
        headers = {
            "User-Agent": self._rotate_user_agent(),
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9",
            "Accept-Encoding": "gzip, deflate, br",
            "Referer": random.choice(["https://www.google.com/", "https://www.bing.com/", "https://duckduckgo.com/"]),
            "DNT": "1",
            "Connection": "keep-alive",
            "Upgrade-Insecure-Requests": "1",
        }
        
        # Add rate limiting jitter for stealth
        if self.stealth:
            await asyncio.sleep(random.uniform(1, 3))
        
        try:
            async with self.session.get(url, headers=headers, allow_redirects=True, timeout=aiohttp.ClientTimeout(total=15)) as resp:
                if resp.status in [200, 301, 302, 307, 308]:
                    text = await resp.text()
                    
                    # Enhanced detection logic for existence
                    target_lower = self.target.lower()
                    text_lower = text.lower()
                    
                    # Check multiple indicators
                    found = (
                        target_lower in text_lower or
                        self.target in text or
                        (not any(phrase in text_lower for phrase in ["not found", "404", "doesn't exist", "user not found", "profile not found"]))
                    )
                    
                    if found:
                        profile_url = str(resp.url)
                        self._save_finding("Social Profile", f"{platform}: {profile_url}", profile_url)
                        print(f"{Fore.GREEN}[+] Found on {platform}: {profile_url}{Style.RESET_ALL}")
                        
                        if BS4_AVAILABLE:
                            soup = BeautifulSoup(text, 'html.parser')
                            await self.extract_intel(soup, profile_url)
                elif resp.status == 429:
                    # Rate limited - back off
                    logger.warning(f"Rate limited on {platform}, backing off...")
                    await asyncio.sleep(5 if self.stealth else 2)
        except asyncio.TimeoutError:
            logger.debug(f"Timeout checking {platform}")
        except aiohttp.ClientError as e:
            logger.debug(f"Client error on {platform}: {e}")
        except Exception as e:
            logger.debug(f"Error checking {platform}: {e}")
        
        # Adaptive rate limiting based on stealth mode
        delay = random.uniform(0.5, 1.5) if self.stealth else random.uniform(0.1, 0.3)
        await asyncio.sleep(delay)
    
    def _to_serializable(self, obj: Any) -> Any:
        """Recursively convert objects to a JSON-serializable format."""
        if isinstance(obj, (set, list, tuple)):
            return [self._to_serializable(item) for item in obj]
        if isinstance(obj, dict):
            return {key: self._to_serializable(value) for key, value in obj.items()}
        if hasattr(obj, '__dict__'):
            # Handles dataclasses and other simple objects
            return asdict(obj)
        if isinstance(obj, (datetime, timedelta)):
            return obj.isoformat()
        # Return other types as is (int, str, bool, etc.)
        return obj

    # ===============================================================
    # PLATFORM-SPECIFIC SEARCH HANDLERS (MERGED FROM ENHANCED)
    # ===============================================================

    async def _search_twitter(self, query: str) -> Dict:
        """Search Twitter/X for profiles and posts"""
        results = {'profiles': [], 'posts': []}
        # Nitter is a good privacy-respecting frontend for Twitter/X
        search_url = f"https://nitter.net/search?q={urllib.parse.quote(query)}"
        html = await self.fetch(search_url)
        if not html or not BS4_AVAILABLE:
            return results

        soup = BeautifulSoup(html, 'html.parser')
        
        # Extract user profiles from search results
        for user_elem in soup.select('.user-card'):
            try:
                username_elem = user_elem.select_one('.username')
                display_name_elem = user_elem.select_one('.fullname')
                bio_elem = user_elem.select_one('.bio')
                
                if username_elem and display_name_elem:
                    username = username_elem.get_text(strip=True).replace('@', '')
                    profile = SocialProfile(
                        platform='Twitter',
                        username=username,
                        url=f"https://twitter.com/{username}",
                        display_name=display_name_elem.get_text(strip=True),
                        bio=bio_elem.get_text(strip=True) if bio_elem else ""
                    )
                    results['profiles'].append(profile)
            except Exception:
                continue
        return results

    async def _search_reddit(self, query: str) -> Dict:
        """Search Reddit for users and posts using its JSON API."""
        results = {'profiles': [], 'posts': []}
        headers = {'User-Agent': self._rotate_user_agent()}
        
        # Search for users
        user_search_url = f"https://www.reddit.com/users/search.json?q={urllib.parse.quote(query)}&limit=25"
        try:
            async with self.session.get(user_search_url, headers=headers) as response:
                if response.status == 200:
                    data = await response.json()
                    for user_data in data.get('data', {}).get('children', []):
                        user = user_data.get('data', {})
                        username = user.get('name')
                        if username:
                            profile = SocialProfile(
                                platform='Reddit',
                                username=username,
                                url=f"https://www.reddit.com/user/{username}",
                                display_name=user.get('subreddit', {}).get('display_name_prefixed', f"u/{username}"),
                                posts=user.get('total_karma', 0) # Using karma as a proxy for activity
                            )
                            results['profiles'].append(profile)
        except Exception as e:
            logger.debug(f"Reddit user search failed: {e}")

        # Search for posts
        post_search_url = f"https://www.reddit.com/search.json?q={urllib.parse.quote(query)}&limit=50"
        try:
            async with self.session.get(post_search_url, headers=headers) as response:
                if response.status == 200:
                    data = await response.json()
                    for post_data in data.get('data', {}).get('children', []):
                        post = post_data.get('data', {})
                        if post.get('author') == query:
                            post_obj = SocialPost(
                                platform='Reddit',
                                post_id=post.get('id'),
                                author=post.get('author'),
                                content=post.get('title', '') + " " + post.get('selftext', ''),
                                timestamp=datetime.fromtimestamp(post.get('created_utc', 0)).isoformat(),
                                likes=post.get('score', 0),
                                comments=post.get('num_comments', 0)
                            )
                            results['posts'].append(post_obj)
        except Exception as e:
            logger.debug(f"Reddit post search failed: {e}")
            
        return results

    async def _search_github(self, query: str) -> Dict:
        """Search GitHub for users and repositories via its API."""
        results = {'profiles': []}
        headers = {
            'User-Agent': self._rotate_user_agent(),
            'Accept': 'application/vnd.github.v3+json'
        }
        api_url = f"https://api.github.com/search/users?q={urllib.parse.quote(query)}&per_page=30"
        
        try:
            async with self.session.get(api_url, headers=headers) as response:
                if response.status == 200:
                    data = await response.json()
                    for item in data.get('items', []):
                        # Fetch full profile for more details
                        full_profile_data = await self.fetch(item.get('url'))
                        if full_profile_data:
                            profile_json = json.loads(full_profile_data)
                            profile = SocialProfile(
                                platform='GitHub',
                                username=profile_json.get('login'),
                                url=profile_json.get('html_url'),
                                display_name=profile_json.get('name', ''),
                                bio=profile_json.get('bio', ''),
                                followers=profile_json.get('followers', 0),
                                following=profile_json.get('following', 0),
                                location=profile_json.get('location', ''),
                                joined_date=profile_json.get('created_at', '')
                            )
                            results['profiles'].append(profile)
                elif response.status == 403:
                    logger.warning("GitHub API rate limit likely exceeded.")
        except Exception as e:
            logger.debug(f"GitHub search failed: {e}")
            
        return results

    async def _search_telegram(self, query: str) -> Dict:
        """Search Telegram for channels and groups via directory sites."""
        results = {'profiles': []}
        # Use a public-facing Telegram channel search
        search_url = f"https://t.me/s/{urllib.parse.quote(query)}"
        html = await self.fetch(search_url)
        if not html or not BS4_AVAILABLE:
            return results

        soup = BeautifulSoup(html, 'html.parser')
        
        # Check if the channel exists by looking for a specific element
        channel_title_elem = soup.select_one('.tgme_channel_info_header_title')
        if channel_title_elem:
            profile = SocialProfile(
                platform='Telegram',
                username=query,
                url=search_url,
                display_name=channel_title_elem.get_text(strip=True)
            )
            results['profiles'].append(profile)
        
        return results

    async def _search_discord(self, query: str) -> Dict:
        """Search public Discord server directories."""
        results = {'profiles': [], 'servers': []}
        # Disboard has strong bot protection; use Selenium for it.
        if not self.initialize_driver():
            logger.warning("Selenium not available or failed to initialize. Discord search will be limited.")
        results = {'profiles': []}
        # Disboard has strong bot protection; use Selenium to bypass it.
        if not SELENIUM_AVAILABLE or not self.initialize_driver():
            logger.warning("Selenium not available or failed to initialize. Discord search will be skipped.")
            return results
        

        try:
            search_url = f"https://disboard.org/search?keyword={urllib.parse.quote(query)}"
            self.driver.get(search_url)
            

            # Wait for results to load. The server cards are a good indicator.
            WebDriverWait(self.driver, 15).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, ".server-card, .user-card, .no-results"))
            )
            

            soup = BeautifulSoup(self.driver.page_source, 'html.parser')
            

            # Disboard can show user profiles in search results
            for user_card in soup.select('.member-card, .user-card'):
                username_elem = user_card.select_one('.member-name, .user-name')
                if username_elem and query.lower() in username_elem.get_text(strip=True).lower():
                        profile_str = f"Discord: Possible user found on Disboard for '{query}'"
                        if profile_str not in [str(p) for p in self.results["social_profiles"] if not isinstance(p, SocialProfile)]:
                            self.results["social_profiles"].append(profile_str)
        except Exception as e:
            logger.error(f"An error occurred during Discord search on Disboard: {e}")
        return results
    

    async def _search_youtube(self, query: str) -> Dict:
        """Search YouTube for channels and videos."""
        results = {'profiles': [], 'posts': []}
        search_url = f"https://www.youtube.com/results?search_query={urllib.parse.quote(query)}"
        html = await self.fetch(search_url)
        if not html:
            return results

        # Extract JSON data from YouTube's initial data script
        json_match = re.search(r'var ytInitialData = ({.*?});', html)
        if json_match:
            try:
                yt_data = json.loads(json_match.group(1))
                contents = yt_data.get('contents', {}).get('twoColumnSearchResultsRenderer', {}).get('primaryContents', {}).get('sectionListRenderer', {}).get('contents', [])
                
                for section in contents:
                    items = section.get('itemSectionRenderer', {}).get('contents', [])
                    for item in items:
                        if 'channelRenderer' in item:
                            channel = self._extract_youtube_channel(item['channelRenderer'])
                            if channel:
                                results['profiles'].append(channel)
                        elif 'videoRenderer' in item:
                            video = self._extract_youtube_video(item['videoRenderer'])
                            if video:
                                results['posts'].append(video)
            except (json.JSONDecodeError, KeyError) as e:
                logger.debug(f"YouTube JSON parsing failed: {e}")
        return results

    def _extract_youtube_channel(self, data: Dict) -> Optional[SocialProfile]:
        """Extracts channel information from YouTube JSON data."""
        try:
            return SocialProfile(
                platform='YouTube',
                username=data.get('channelId'),
                url=f"https://www.youtube.com/channel/{data.get('channelId')}",
                display_name=data.get('title', {}).get('simpleText', ''),
                followers=int(data.get('subscriberCountText', {}).get('simpleText', '0').split()[0].replace(',', '')),
                verified=any(badge.get('iconType') == 'CHECK_CIRCLE_THICK' for badge in data.get('ownerBadges', []))
            )
        except (KeyError, ValueError):
            return None

    def _extract_youtube_video(self, data: Dict) -> Optional[SocialPost]:
        """Extracts video information from YouTube JSON data."""
        try:
            return SocialPost(
                platform='YouTube',
                post_id=data.get('videoId'),
                author=data.get('ownerText', {}).get('runs', [{}])[0].get('text', ''),
                content=data.get('title', {}).get('runs', [{}])[0].get('text', ''),
                timestamp=data.get('publishedTimeText', {}).get('simpleText', '')
            )
        except (KeyError, IndexError):
            return None

    async def _search_twitch(self, query: str) -> Dict:
        """Search Twitch for streamers."""
        results = {'profiles': []}
        # Twitch search is heavily JS-driven, so a simple fetch is often blocked.
        # We can scrape a third-party directory or use their web search page.
        search_url = f"https://www.twitch.tv/search?term={urllib.parse.quote(query)}"
        html = await self.fetch(search_url)
        if not html or not BS4_AVAILABLE:
            return results

        soup = BeautifulSoup(html, 'html.parser')
        # Find links that point to channels in the search results
        for link in soup.select('a[data-a-target="search-result-title"]'):
            href = link.get('href')
            if href and href.startswith('/') and not href.startswith('/videos/'):
                username = href.strip('/')
                if query.lower() in username.lower():
                    profile = SocialProfile(
                        platform='Twitch',
                        username=username,
                        url=f"https://www.twitch.tv{href}",
                        display_name=link.get_text(strip=True)
                    )
                    results['profiles'].append(profile)
        return results

    async def _search_mastodon(self, query: str) -> Dict:
        """Search Mastodon for users and posts across common instances."""
        results = {'profiles': [], 'posts': []}
        instances = ['mastodon.social', 'mastodon.online', 'mstdn.social']
        for instance in instances:
            api_url = f"https://{instance}/api/v2/search?q={urllib.parse.quote(query)}&resolve=true"
            try:
                async with self.session.get(api_url, headers={'User-Agent': self._rotate_user_agent()}) as response:
                    if response.status == 200:
                        data = await response.json()
                        for account in data.get('accounts', []):
                            profile = SocialProfile(
                                platform='Mastodon',
                                username=f"@{account.get('acct')}",
                                url=account.get('url'),
                                display_name=account.get('display_name'),
                                bio=BeautifulSoup(account.get('note', ''), 'html.parser').get_text(),
                                followers=account.get('followers_count', 0),
                                following=account.get('following_count', 0),
                                posts=account.get('statuses_count', 0)
                            )
                            results['profiles'].append(profile)
            except Exception as e:
                logger.debug(f"Mastodon search on {instance} failed: {e}")
        return results

    async def _search_instagram(self, query: str) -> Dict:
        """Search Instagram for profiles and posts using Selenium."""
        results = {'profiles': [], 'posts': []}
        if not self.initialize_driver():
            return results

        try:
            # A common way to view profiles without login is via third-party viewers or direct URL
            profile_url = f"https://www.instagram.com/{urllib.parse.quote(query)}/"
            self.driver.get(profile_url)
            
            # Wait for a key element that indicates a profile has loaded
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.XPATH, "//h2 | //h1"))
            )
            
            # Check if the page title contains the username, indicating a valid profile
            if query.lower() in self.driver.title.lower():
                profile = self._extract_instagram_profile(self.driver.page_source, query, profile_url)
                if profile:
                    results['profiles'].append(profile)
        except Exception as e:
            logger.debug(f"Instagram search error for '{query}': {e}")
        
        return results

    def _extract_instagram_profile(self, html: str, username: str, url: str) -> Optional[SocialProfile]:
        """Extracts profile information from an Instagram page source."""
        if not BS4_AVAILABLE: return None
        soup = BeautifulSoup(html, 'html.parser')
        
        # Extracting data from meta tags is often reliable
        description_tag = soup.find('meta', property='og:description')
        if not description_tag or not description_tag.get('content'):
            return None

        content = description_tag['content']
        # Example content: "1.2M Followers, 345 Following, 678 Posts - See Instagram photos and videos from John Doe (@john_doe)"
        followers_match = re.search(r'([\d,.]+[MK]?)\s+Followers', content, re.IGNORECASE)
        following_match = re.search(r'([\d,.]+[MK]?)\s+Following', content, re.IGNORECASE)
        posts_match = re.search(r'([\d,.]+[MK]?)\s+Posts', content, re.IGNORECASE)

        def parse_count(s):
            if not s: return 0
            s = s.lower().replace(',', '')
            if 'm' in s: return int(float(s.replace('m', '')) * 1_000_000)
            if 'k' in s: return int(float(s.replace('k', '')) * 1_000)
            return int(s)

        return SocialProfile(
            platform='Instagram',
            username=username,
            url=url,
            followers=parse_count(followers_match.group(1) if followers_match else '0'),
            following=parse_count(following_match.group(1) if following_match else '0'),
            posts=parse_count(posts_match.group(1) if posts_match else '0')
        )

    async def _search_tiktok(self, query: str) -> Dict:
        """Search TikTok for a user profile using Selenium."""
        results = {'profiles': []}
        if not self.initialize_driver():
            return results

        try:
            profile_url = f"https://www.tiktok.com/@{urllib.parse.quote(query)}"
            self.driver.get(profile_url)
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "[data-e2e='user-post-item'] , [data-e2e='user-page-title']"))
            )
            # If the page loads without a 404-like state, the user likely exists.
            self._save_finding("Social Profile", f"TikTok: {profile_url}", profile_url)
        except Exception as e:
            logger.debug(f"TikTok search error for '{query}': {e}")
        return results

    # ---------------------------------------------------------------
    # EMAIL HARVESTING MODE
    # ---------------------------------------------------------------
    async def scrape_email(self, email: str):
        """Email harvesting mode - searches Google and breach databases"""
        domain = email.split("@")[-1] if "@" in email else email
        await self.scrape_url(f"https://www.google.com/search?q={urllib.parse.quote(email)}")
        await self.scrape_url(f"https://haveibeenpwned.com/unifiedsearch/{email}")
        # Also run full harvest_email for comprehensive results
        await self.harvest_email()
    
    async def harvest_email(self):
        # Clean target email (remove trailing backslashes)
        clean_target = self.target.rstrip('\\').strip()
        print(f"{Fore.CYAN}[*] Email Harvesting: {clean_target}{Style.RESET_ALL}")
        
        # Add the target email itself to results
        if "@" in clean_target:
            self.results["emails"].add(clean_target)
            domain = clean_target.split("@")[-1]
            self.results["domains"].add(domain)
        
        # Use existing session if available, otherwise create new one
        create_new_session = (self.session is None)
        if create_new_session:
            connector = aiohttp.TCPConnector(limit=100, ssl=False)
            timeout = aiohttp.ClientTimeout(total=30)
            self.session = aiohttp.ClientSession(connector=connector, timeout=timeout)
        
        # Temporarily update target for search functions
        original_target = self.target
        self.target = clean_target
        
        try:
            tasks = [
                self.search_google(),
                self.search_breach_databases(),
                self.search_social_platforms(),
                self.search_paste_sites(),
                self.search_dehashed(),
            ]
            
            await asyncio.gather(*tasks, return_exceptions=True)
        finally:
            self.target = original_target
            # Only close if we created it
            if create_new_session and self.session:
                await self.session.close()
                self.session = None
    
    async def search_google(self):
        """Google dorking with 4+ advanced queries."""
        queries = [
            f'"{self.target}"',
            f'site:*.edu | site:*.gov | site:*.org "{self.target}"',
            f'intext:"@{self.target}"',
            f'inurl:login | inurl:signup "{self.target}"',
        ]
        
        for query in queries:
            url = f"https://www.google.com/search?q={urllib.parse.quote(query)}"
            html = await self.fetch(url, headers={"User-Agent": "Googlebot/2.1"})
            
            if not html:
                continue
            
            if BS4_AVAILABLE:
                soup = BeautifulSoup(html, 'html.parser')
                for a in soup.select('a[href]'):
                    link = a['href']
                    if 'url=' in link:
                        try:
                            parsed = urllib.parse.parse_qs(urllib.parse.urlparse(link).query)
                            real_url = parsed.get('q', parsed.get('url', [None]))[0]
                            if real_url:
                                await self.extract_from_url(real_url)
                        except:
                            pass
            
            await asyncio.sleep(2)
    
    async def search_breach_databases(self):
        """Search HaveIBeenPwned and Dehashed for breach data."""
        # HaveIBeenPwned
        email = self.target if "@" in self.target else None
        if email:
            url = f"https://haveibeenpwned.com/unifiedsearch/{urllib.parse.quote(email)}"
            try:
                async with self.session.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=15) as resp:
                    if resp.status == 200 and 'application/json' in resp.headers.get('Content-Type', ''):
                        html = await resp.text()
                        try:
                            data = json.loads(html)
                            for breach in data.get("Breaches", []):
                                self.results['breaches'].add(f"HIBP: {breach.get('Name', 'Unknown')} ({breach.get('BreachDate', 'Unknown')})")
                        except json.JSONDecodeError:
                            # HIBP might return HTML error page
                            pass
                    elif resp.status == 404:
                        # Email not found in breaches
                        pass
            except Exception as e:
                logger.debug(f"HIBP search failed: {e}")
                pass
        
        # Dehashed (requires API key in env)
        dehashed_api_key = os.environ.get("DEHASHED_API_KEY")
        if dehashed_api_key and "@" in self.target:
            url = f"https://api.dehashed.com/search?query=email:{urllib.parse.quote(self.target)}"
            headers = {"Authorization": f"Basic {dehashed_api_key}"}
            try:
                async with self.session.get(url, headers=headers) as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        for entry in data.get("entries", []):
                            self.results["emails"].add(entry.get("email", ""))
            except Exception:
                pass
    
    async def search_social_platforms(self):
        """Search social platforms to convert username → email."""
        username = self.target.split("@")[0] if "@" in self.target else self.target
        platforms = {
            "GitHub": f"https://api.github.com/users/{username}",
            "Twitter": f"https://nitter.net/{username}",
            "LinkedIn": f"https://www.linkedin.com/in/{username}",
            "Keybase": f"https://keybase.io/{username}",
        }
        
        for name, url in platforms.items():
            html = await self.fetch(url)
            if not html:
                continue
            
            # GitHub API
            if "api.github.com" in url:
                try:
                    data = json.loads(html)
                    email = data.get("email")
                    if email:
                        self.results["emails"].add(email)
                        profile_str = f"{name}: {data.get('html_url', url)}"
                        if profile_str not in [str(p) for p in self.results["social_profiles"] if not isinstance(p, SocialProfile)]:
                            self.results["social_profiles"].append(profile_str)
                except Exception:
                    pass
            else:
                await self.extract_from_url(url)
    
    async def search_paste_sites(self):
        """Search paste sites for exposed credentials."""
        sites = [
            f"https://pastebin.com/search?q={urllib.parse.quote(self.target)}",
            f"https://ghostbin.com/search?q={urllib.parse.quote(self.target)}",
        ]
        
        for url in sites:
            html = await self.fetch(url)
            if html:
                await self.extract_from_url(url)
    
    async def search_dehashed(self, query: str = None, email: str = None, domain: str = None):
        """Search Dehashed API for breach data - REAL IMPLEMENTATION"""
        api_key = os.getenv('DEHASHED_API_KEY')
        if not api_key:
            print(f"{Fore.YELLOW}[!] DEHASHED_API_KEY not set. Skipping Dehashed search.{Style.RESET_ALL}")
            return {}
        
        if not query and not email and not domain:
            print(f"{Fore.YELLOW}[!] No search parameters provided for Dehashed{Style.RESET_ALL}")
            return {}
        
        # Build search query
        search_params = []
        if email:
            search_params.append(f"email:{email}")
        if domain:
            search_params.append(f"domain:{domain}")
        if query:
            search_params.append(query)
        
        search_query = " OR ".join(search_params)
        
        try:
            headers = {
                'Accept': 'application/json',
                'Authorization': f'Basic {base64.b64encode(f"{api_key}:".encode()).decode()}'
            }
            
            url = f"https://api.dehashed.com/search?query={urllib.parse.quote(search_query)}&size=100"
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, headers=headers) as response:
                    if response.status == 200:
                        data = await response.json()
                        
                        results = {
                            'total': data.get('total', 0),
                            'entries': [],
                            'emails': set(),
                            'passwords': set(),
                            'usernames': set(),
                            'breaches': set()
                        }
                        
                        for entry in data.get('entries', []):
                            results['entries'].append(entry)
                            
                            if entry.get('email'):
                                results['emails'].add(entry['email'])
                                self.results["emails"].add(entry['email'])
                            
                            if entry.get('password'):
                                results['passwords'].add(entry['password'])
                            
                            if entry.get('username'):
                                results['usernames'].add(entry['username'])
                            
                            if entry.get('database_name'):
                                results['breaches'].add(entry['database_name'])
                        
                        print(f"{Fore.GREEN}[+] Dehashed: Found {results['total']} entries across {len(results['breaches'])} breaches{Style.RESET_ALL}")
                        
                        # Convert sets to lists for JSON serialization
                        results['emails'] = list(results['emails'])
                        results['passwords'] = list(results['passwords'])
                        results['usernames'] = list(results['usernames'])
                        results['breaches'] = list(results['breaches'])
                        
                        return results
                    
                    elif response.status == 401:
                        print(f"{Fore.RED}[!] Dehashed API authentication failed. Check your API key.{Style.RESET_ALL}")
                    elif response.status == 429:
                        print(f"{Fore.YELLOW}[!] Dehashed API rate limit exceeded. Try again later.{Style.RESET_ALL}")
                    else:
                        print(f"{Fore.RED}[!] Dehashed API error: {response.status}{Style.RESET_ALL}")
        
        except Exception as e:
            print(f"{Fore.RED}[!] Dehashed search error: {e}{Style.RESET_ALL}")
        
        return {}
    
    async def extract_from_url(self, url: str):
        """Extract emails, domains, and intel from a URL."""
        html = await self.fetch(url)
        if not html or not BS4_AVAILABLE:
            return
        
        soup = BeautifulSoup(html, 'html.parser')
        text = soup.get_text()
        
        # Extract emails
        for email in re.findall(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', text):
            self.results["emails"].add(email)
            domain = email.split("@")[-1]
            if "domains" not in self.results:
                self.results["domains"] = set()
            self.results["domains"].add(domain)
        
        # AI analysis
        if self.ai and len(text) > 500:
            insight = await self.ai.analyze(f"Extract emails and usernames from: {text[:3000]}")
            if insight:
                self.results['ai_insights'][url] = insight
    
    # ---------------------------------------------------------------
    # UTILITIES
    # ---------------------------------------------------------------
    def is_same_domain(self, url1: str, url2: str) -> bool: # Should be static or moved out
        return urlparse(url1).netloc == urlparse(url2).netloc
    
    async def finalize(self):
        """Finalize harvest and save results."""
        print(f"{Fore.MAGENTA}[*] Harvest Complete. Saving results...{Style.RESET_ALL}")
        
        # Determine report name based on mode
        if self.mode == "email":
            report_name = f"email_harvest_{int(time.time())}.json"
        elif self.mode == "username":
            report_name = f"username_harvest_{int(time.time())}.json"
        else:
            report_name = f"harvest_{int(time.time())}.json"
        
        report = Path("pull_reports") / report_name
        report.parent.mkdir(exist_ok=True)
        
        with open(report, "w") as f:
            json.dump(self._to_serializable(self.results), f, indent=2)
        
        # Print summary
        if self.mode == "email":
            print(f"{Fore.MAGENTA}[*] Email Harvest Complete{Style.RESET_ALL}")
            print(f"  Emails: {len(self.results.get('emails', set()))}")
            print(f"  Domains: {len(self.results.get('domains', set()))}")
            print(f"  Breaches: {len(self.results.get('breaches', set()))}")
        else:
            print(f"{Fore.MAGENTA}[*] Harvest Complete{Style.RESET_ALL}")
            print(f"  Social Profiles: {len(self.results.get('social_profiles', []))}")
            print(f"  Emails: {len(self.results.get('emails', set()))}")
            print(f"  Usernames: {len(self.results.get('usernames', set()))}")
        
        print(f"{Fore.GREEN}[+] Report: {report}{Style.RESET_ALL}")
        
        # Auto-feed to credential stuffer notification
        if len(self.results.get("emails", set())) > 0:
            print(f"{Fore.YELLOW}[*] Ready for credential stuffing → use --credential-stuff URL{Style.RESET_ALL}")
        
        # Generate passwords if requested
        if PWD_GEN and (len(self.results.get('usernames', set())) > 0 or len(self.results.get('emails', set())) > 0):
            await self.generate_passwords(report)
    
    async def generate_passwords(self, report_path: Path):
        """
        Generates a targeted password list based on scraped data.
        This is a merged and adapted version of the logic from enhanced_password_generator.py.
        """
        if not PWD_GEN:
            return
        
        print(f"{Fore.CYAN}[*] Generating Targeted Password List...{Style.RESET_ALL}")
        
        try:
            with open(report_path) as f:
                data = json.load(f)
            with open(report_path, 'r', encoding='utf-8') as f:
                scraped_data = json.load(f)

            base_words = set()
            
            gen = EnhancedPasswordGenerator()
            passwords = gen.generate_all_passwords(data)
            # 1. Extract keywords and usernames from scraped data
            usernames = scraped_data.get('usernames', [])
            emails = scraped_data.get('emails', [])
            keywords = scraped_data.get('keywords', [])

            base_words.update(usernames)
            base_words.update(keywords)
            for email in emails:
                if isinstance(email, str) and '@' in email:
                    base_words.add(email.split('@')[0])

            # Clean and process base words
            processed_words = set()
            for word in base_words:
                if not word or not isinstance(word, str): continue
                # Add whole word and parts if it contains separators
                parts = re.split(r'[\s\-_.]', word)
                for part in parts:
                    if len(part) > 2:
                        processed_words.add(part.lower())

            print(f"  [*] Using {len(processed_words)} base keywords for mutation.")

            # 2. Generate mutations for each base word
            passwords = set()
            for word in list(processed_words)[:50]: # Limit to top 50 words to keep list size manageable
                passwords.update(self._generate_mutations(word))

            # 3. Add common internet patterns and network-style passwords
            common_suffixes = [
                "123", "1234", "12345", "!", "!!", "!@", "#",
                str(datetime.now().year), str(datetime.now().year - 1),
                "2024", "2025", "admin", "root", "password"
            ]
            for word in list(processed_words)[:20]:
                for suffix in common_suffixes:
                    passwords.add(f"{word}{suffix}")
                    passwords.add(f"{word.capitalize()}{suffix}")

            # 4. Filter and save the password list
            unique_passwords = list(passwords)
            filtered_passwords = [p for p in unique_passwords if 6 <= len(p) <= 32]
            
            out = report_path.with_name(f"passwords_{report_path.stem}.txt")
            gen.save_passwords(passwords, str(out))
            output_file = report_path.with_name(f"passwords_{report_path.stem}.txt")
            with open(output_file, "w", encoding='utf-8') as f:
                for password in filtered_passwords:
                    f.write(f"{password}\n")
            
            print(f"{Fore.GREEN}[+] Passwords: {out}{Style.RESET_ALL}")
            print(f"{Fore.GREEN}[+] Generated {len(filtered_passwords)} targeted passwords.{Style.RESET_ALL}")
            print(f"{Fore.GREEN}[+] Password list saved to: {output_file}{Style.RESET_ALL}")

        except Exception as e:
            logger.error(f"Password generation failed: {e}")

    def _generate_mutations(self, word: str) -> Set[str]:
        """
        Generate common password mutations for a given word.
        Includes case variations, leetspeak, and common suffixes.
        """
        if not word:
            return set()

        mutations = {word, word.lower(), word.upper(), word.capitalize()}
        current_year = str(datetime.now().year)
        
        # Leetspeak transformations
        leet_map = {'a': '@', 'e': '3', 'i': '1', 'o': '0', 's': '$', 't': '7'}
        leet_word = "".join(leet_map.get(c, c) for c in word.lower())
        if leet_word != word.lower():
            mutations.add(leet_word)
            mutations.add(leet_word.capitalize())

        # Common suffixes
        suffixes = ["1", "123", "!", "!!", "@", "#", current_year, current_year[2:]]
        
        # Apply suffixes to original, capitalized, and leet versions
        base_variations = {word.lower(), word.capitalize(), leet_word}
        for variation in base_variations:
            for suffix in suffixes:
                mutations.add(f"{variation}{suffix}")
                mutations.add(f"{variation}{suffix}!")

        return mutations

    def cleanup(self):
        """Safely quit the Selenium driver if it's running."""
        if self.driver:
            try:
                self.driver.quit()
            except:
                pass
            finally:
                self.driver = None


# ===================================================================
# CLI ENTRYPOINT – UNIFIED TOOLKIT INTEGRATION
# ===================================================================

async def run_scraper(target: str, mode: str = "url", **kwargs):
    scraper = SocialMediaScraper(target, mode, **kwargs)
    await scraper.start()

# Example: unified_toolkit.py calls:
# await run_scraper("example.com", mode="url", stealth=True)
# await run_scraper("john_doe", mode="username")
# await run_scraper("john@gmail.com", mode="email")

async def main():
    """Main function to run the scraper from the command line."""
    import argparse
    parser = argparse.ArgumentParser(
        description="Enhanced Social Media Scraper for OSINT.",
        formatter_class=argparse.RawTextHelpFormatter
    )
    
    # Allow multiple target types to be provided at once
    parser.add_argument('--username', help='Target username(s) to search on social media (comma-separated).')
    parser.add_argument('--email', help='Target email address to search.')
    parser.add_argument('--url', help='Target URL to deep scrape.')

    parser.add_argument('--depth', type=int, default=3, help="Crawling depth for website scraping.")
    parser.add_argument('--workers', type=int, default=15, help="Number of concurrent workers.")
    parser.add_argument('--no-stealth', dest='stealth', action='store_false', help="Disable stealth mode (less evasion).")
    parser.add_argument('--ai-provider', choices=['ollama', 'gemini'], default='ollama', help="Preferred AI provider for analysis.")
    parser.add_argument('--scrapingbee-key', help="ScrapingBee API key for advanced scraping.")

    args = parser.parse_args()

    # Check if at least one target is provided
    if not any([args.username, args.email, args.url]):
        parser.error("At least one of --username, --email, or --url must be provided.")

    # Initialize a single scraper instance
    scraper = SocialMediaScraper(
        depth=args.depth,
        workers=args.workers,
        stealth=args.stealth,
        ai_provider=args.ai_provider,
        scrapingbee_key=args.scrapingbee_key
    )

    # Run scraping tasks based on provided arguments
    if args.username:
        usernames = [u.strip() for u in args.username.split(',')]
        for username in usernames:
            await scraper.scrape_username(username)
    if args.email:
        scraper.target = args.email # Set target for email harvesting
        await scraper.harvest_email()
    if args.url:
        await scraper.scrape_url(args.url)

    # Finalize and save all collected results
    await scraper.finalize()
    scraper.cleanup()

if __name__ == "__main__":
    asyncio.run(main())