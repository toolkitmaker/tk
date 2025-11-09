#!/usr/bin/env python3
"""
ENHANCED SOCIAL MEDIA SCRAPER - Multi-Platform Intelligence Gathering
Advanced OSINT collection with Discord, Telegram, Signal, and more platforms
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
import hashlib
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict, Optional, Set, Any
from urllib.parse import urljoin, urlparse, quote
from dataclasses import dataclass, asdict
import concurrent.futures

try:
    from bs4 import BeautifulSoup
    BS4_AVAILABLE = True
except ImportError:
    BS4_AVAILABLE = False
    print("[!] BeautifulSoup4 not available. Install with: pip install beautifulsoup4")

try:
    from selenium import webdriver
    from selenium.webdriver.common.by import By
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    SELENIUM_AVAILABLE = True
except ImportError:
    SELENIUM_AVAILABLE = False
    print("[!] Selenium not available. Install with: pip install selenium")

try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False
    print("[!] Requests not available. Install with: pip install requests")

@dataclass
class SocialProfile:
    """Social media profile data structure"""
    platform: str
    username: str
    display_name: str = ""
    bio: str = ""
    followers: int = 0
    following: int = 0
    posts: int = 0
    verified: bool = False
    profile_image: str = ""
    external_links: List[str] = None
    location: str = ""
    joined_date: str = ""
    last_activity: str = ""
    contact_info: Dict[str, str] = None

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
    media_urls: List[str] = None
    hashtags: List[str] = None
    mentions: List[str] = None
    location: str = ""

class EnhancedSocialScraper:
    """Enhanced multi-platform social media scraper"""
    
    def __init__(self, headless: bool = True, proxy: str = None):
        self.headless = headless
        self.proxy = proxy
        self.session = None
        self.driver = None
        self.results = {
            'profiles': [],
            'posts': [],
            'contacts': [],
            'media': [],
            'connections': [],
            'metadata': {}
        }
        
        # Platform configurations
        self.platforms = {
            'twitter': {
                'base_url': 'https://twitter.com',
                'search_url': 'https://twitter.com/search?q={query}&src=typed_query',
                'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            },
            'instagram': {
                'base_url': 'https://www.instagram.com',
                'search_url': 'https://www.instagram.com/explore/tags/{query}/',
                'user_agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 14_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.0 Mobile/15E148 Safari/604.1'
            },
            'facebook': {
                'base_url': 'https://www.facebook.com',
                'search_url': 'https://www.facebook.com/search/top/?q={query}',
                'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            },
            'linkedin': {
                'base_url': 'https://www.linkedin.com',
                'search_url': 'https://www.linkedin.com/search/results/people/?keywords={query}',
                'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            },
            'discord': {
                'base_url': 'https://discord.com',
                'api_base': 'https://discord.com/api/v10',
                'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) discord/1.0.9016 Chrome/108.0.5359.215 Electron/22.3.12 Safari/537.36'
            },
            'telegram': {
                'base_url': 'https://t.me',
                'search_url': 'https://t.me/s/{channel}',
                'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            },
            'signal': {
                'base_url': 'https://signal.org',
                'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            },
            'reddit': {
                'base_url': 'https://www.reddit.com',
                'search_url': 'https://www.reddit.com/search/?q={query}',
                'api_base': 'https://www.reddit.com/api',
                'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            },
            'tiktok': {
                'base_url': 'https://www.tiktok.com',
                'search_url': 'https://www.tiktok.com/search?q={query}',
                'user_agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 14_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.0 Mobile/15E148 Safari/604.1'
            },
            'youtube': {
                'base_url': 'https://www.youtube.com',
                'search_url': 'https://www.youtube.com/results?search_query={query}',
                'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            },
            'snapchat': {
                'base_url': 'https://www.snapchat.com',
                'search_url': 'https://www.snapchat.com/add/{username}',
                'user_agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 14_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.0 Mobile/15E148 Safari/604.1'
            },
            'twitch': {
                'base_url': 'https://www.twitch.tv',
                'search_url': 'https://www.twitch.tv/search?term={query}',
                'api_base': 'https://api.twitch.tv/helix',
                'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            },
            'github': {
                'base_url': 'https://github.com',
                'search_url': 'https://github.com/search?q={query}&type=users',
                'api_base': 'https://api.github.com',
                'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            },
            'mastodon': {
                'base_url': 'https://mastodon.social',
                'search_url': 'https://mastodon.social/api/v2/search?q={query}',
                'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            }
        }
    
    async def initialize_session(self):
        """Initialize HTTP session with proper headers and proxy"""
        connector = aiohttp.TCPConnector(ssl=False)
        if self.proxy:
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
            options.add_argument('--disable-javascript')
            options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
            
            if self.proxy:
                options.add_argument(f'--proxy-server={self.proxy}')
            
            self.driver = webdriver.Chrome(options=options)
            return True
        except Exception as e:
            print(f"[!] Failed to initialize WebDriver: {e}")
            return False
    
    async def search_all_platforms(self, query: str, platforms: List[str] = None) -> Dict:
        """Search across multiple social media platforms"""
        if not platforms:
            platforms = list(self.platforms.keys())
        
        print(f"[*] Searching for '{query}' across {len(platforms)} platforms")
        
        await self.initialize_session()
        
        tasks = []
        for platform in platforms:
            if platform in self.platforms:
                task = self._search_platform(platform, query)
                tasks.append(task)
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Process results
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                print(f"[!] Error searching {platforms[i]}: {result}")
            elif result:
                self._merge_results(result)
        
        await self.session.close()
        
        return self.results
    
    async def _search_platform(self, platform: str, query: str) -> Dict:
        """Search a specific platform"""
        platform_config = self.platforms[platform]
        
        try:
            if platform == 'twitter':
                return await self._search_twitter(query)
            elif platform == 'instagram':
                return await self._search_instagram(query)
            elif platform == 'facebook':
                return await self._search_facebook(query)
            elif platform == 'linkedin':
                return await self._search_linkedin(query)
            elif platform == 'discord':
                return await self._search_discord(query)
            elif platform == 'telegram':
                return await self._search_telegram(query)
            elif platform == 'reddit':
                return await self._search_reddit(query)
            elif platform == 'tiktok':
                return await self._search_tiktok(query)
            elif platform == 'youtube':
                return await self._search_youtube(query)
            elif platform == 'github':
                return await self._search_github(query)
            elif platform == 'twitch':
                return await self._search_twitch(query)
            elif platform == 'mastodon':
                return await self._search_mastodon(query)
            else:
                return await self._generic_search(platform, query)
        
        except Exception as e:
            print(f"[!] Error searching {platform}: {e}")
            return {}
    
    async def _search_twitter(self, query: str) -> Dict:
        """Search Twitter/X for profiles and posts"""
        results = {'profiles': [], 'posts': []}
        
        search_url = self.platforms['twitter']['search_url'].format(query=quote(query))
        headers = {'User-Agent': self.platforms['twitter']['user_agent']}
        
        try:
            async with self.session.get(search_url, headers=headers) as response:
                if response.status == 200:
                    html = await response.text()
                    
                    if BS4_AVAILABLE:
                        soup = BeautifulSoup(html, 'html.parser')
                        
                        # Extract user profiles
                        user_elements = soup.find_all('div', {'data-testid': 'UserCell'})
                        for user_elem in user_elements:
                            profile = self._extract_twitter_profile(user_elem)
                            if profile:
                                results['profiles'].append(profile)
                        
                        # Extract tweets
                        tweet_elements = soup.find_all('article', {'data-testid': 'tweet'})
                        for tweet_elem in tweet_elements:
                            post = self._extract_twitter_post(tweet_elem)
                            if post:
                                results['posts'].append(post)
        
        except Exception as e:
            print(f"[!] Twitter search error: {e}")
        
        return results
    
    async def _search_instagram(self, query: str) -> Dict:
        """Search Instagram for profiles and posts"""
        results = {'profiles': [], 'posts': []}
        
        # Instagram requires more sophisticated scraping due to anti-bot measures
        if not self.driver and not self.initialize_driver():
            return results
        
        try:
            search_url = f"https://www.instagram.com/explore/tags/{quote(query)}/"
            self.driver.get(search_url)
            
            # Wait for content to load
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "article"))
            )
            
            # Extract posts from hashtag page
            post_elements = self.driver.find_elements(By.CSS_SELECTOR, "article a")
            for post_elem in post_elements[:20]:  # Limit to first 20 posts
                try:
                    post_url = post_elem.get_attribute('href')
                    if post_url:
                        post_data = await self._extract_instagram_post(post_url)
                        if post_data:
                            results['posts'].append(post_data)
                except Exception as e:
                    continue
        
        except Exception as e:
            print(f"[!] Instagram search error: {e}")
        
        return results
    
    async def _search_discord(self, query: str) -> Dict:
        """Search Discord for servers and users"""
        results = {'profiles': [], 'servers': []}
        
        # Discord search requires authentication, so we'll search public servers
        try:
            # Search Discord server lists
            server_list_urls = [
                f"https://disboard.org/search?keyword={quote(query)}",
                f"https://discord.me/servers/search?term={quote(query)}",
                f"https://top.gg/search?q={quote(query)}"
            ]
            
            for url in server_list_urls:
                try:
                    headers = {'User-Agent': self.platforms['discord']['user_agent']}
                    async with self.session.get(url, headers=headers) as response:
                        if response.status == 200:
                            html = await response.text()
                            servers = self._extract_discord_servers(html, url)
                            results['servers'].extend(servers)
                except Exception as e:
                    continue
        
        except Exception as e:
            print(f"[!] Discord search error: {e}")
        
        return results
    
    async def _search_telegram(self, query: str) -> Dict:
        """Search Telegram for channels and groups"""
        results = {'channels': [], 'posts': []}
        
        try:
            # Search Telegram directory sites
            directory_urls = [
                f"https://t.me/s/{query}",  # Direct channel access
                f"https://tlgrm.eu/search/{quote(query)}",
                f"https://tgstat.com/search?q={quote(query)}"
            ]
            
            for url in directory_urls:
                try:
                    headers = {'User-Agent': self.platforms['telegram']['user_agent']}
                    async with self.session.get(url, headers=headers) as response:
                        if response.status == 200:
                            html = await response.text()
                            
                            if 't.me/s/' in url:
                                # Extract posts from channel
                                posts = self._extract_telegram_posts(html)
                                results['posts'].extend(posts)
                            else:
                                # Extract channel information
                                channels = self._extract_telegram_channels(html)
                                results['channels'].extend(channels)
                except Exception as e:
                    continue
        
        except Exception as e:
            print(f"[!] Telegram search error: {e}")
        
        return results
    
    async def _search_reddit(self, query: str) -> Dict:
        """Search Reddit for users and posts"""
        results = {'profiles': [], 'posts': [], 'subreddits': []}
        
        try:
            # Use Reddit's JSON API
            search_urls = [
                f"https://www.reddit.com/search.json?q={quote(query)}&type=user&limit=25",
                f"https://www.reddit.com/search.json?q={quote(query)}&type=sr&limit=25",
                f"https://www.reddit.com/search.json?q={quote(query)}&limit=50"
            ]
            
            headers = {'User-Agent': self.platforms['reddit']['user_agent']}
            
            for i, url in enumerate(search_urls):
                try:
                    async with self.session.get(url, headers=headers) as response:
                        if response.status == 200:
                            data = await response.json()
                            
                            if i == 0:  # User search
                                users = self._extract_reddit_users(data)
                                results['profiles'].extend(users)
                            elif i == 1:  # Subreddit search
                                subreddits = self._extract_reddit_subreddits(data)
                                results['subreddits'].extend(subreddits)
                            else:  # Post search
                                posts = self._extract_reddit_posts(data)
                                results['posts'].extend(posts)
                except Exception as e:
                    continue
        
        except Exception as e:
            print(f"[!] Reddit search error: {e}")
        
        return results
    
    async def _search_github(self, query: str) -> Dict:
        """Search GitHub for users and repositories"""
        results = {'profiles': [], 'repositories': []}
        
        try:
            # Use GitHub's API
            api_urls = [
                f"https://api.github.com/search/users?q={quote(query)}&per_page=30",
                f"https://api.github.com/search/repositories?q={quote(query)}&per_page=30"
            ]
            
            headers = {
                'User-Agent': self.platforms['github']['user_agent'],
                'Accept': 'application/vnd.github.v3+json'
            }
            
            for i, url in enumerate(api_urls):
                try:
                    async with self.session.get(url, headers=headers) as response:
                        if response.status == 200:
                            data = await response.json()
                            
                            if i == 0:  # User search
                                users = self._extract_github_users(data)
                                results['profiles'].extend(users)
                            else:  # Repository search
                                repos = self._extract_github_repositories(data)
                                results['repositories'].extend(repos)
                except Exception as e:
                    continue
        
        except Exception as e:
            print(f"[!] GitHub search error: {e}")
        
        return results
    
    async def _search_tiktok(self, query: str) -> Dict:
        """Search TikTok for users and videos"""
        results = {'profiles': [], 'videos': []}
        
        # TikTok requires sophisticated anti-bot evasion
        if not self.driver and not self.initialize_driver():
            return results
        
        try:
            search_url = self.platforms['tiktok']['search_url'].format(query=quote(query))
            self.driver.get(search_url)
            
            # Wait for content to load
            time.sleep(5)
            
            # Extract user profiles
            user_elements = self.driver.find_elements(By.CSS_SELECTOR, "[data-e2e='search-user-item']")
            for user_elem in user_elements:
                profile = self._extract_tiktok_profile(user_elem)
                if profile:
                    results['profiles'].append(profile)
            
            # Extract videos
            video_elements = self.driver.find_elements(By.CSS_SELECTOR, "[data-e2e='search-video-item']")
            for video_elem in video_elements:
                video = self._extract_tiktok_video(video_elem)
                if video:
                    results['videos'].append(video)
        
        except Exception as e:
            print(f"[!] TikTok search error: {e}")
        
        return results
    
    async def _search_youtube(self, query: str) -> Dict:
        """Search YouTube for channels and videos"""
        results = {'channels': [], 'videos': []}
        
        try:
            search_url = self.platforms['youtube']['search_url'].format(query=quote(query))
            headers = {'User-Agent': self.platforms['youtube']['user_agent']}
            
            async with self.session.get(search_url, headers=headers) as response:
                if response.status == 200:
                    html = await response.text()
                    
                    # Extract JSON data from YouTube's initial data
                    json_match = re.search(r'var ytInitialData = ({.*?});', html)
                    if json_match:
                        try:
                            yt_data = json.loads(json_match.group(1))
                            
                            # Extract channels and videos from search results
                            contents = yt_data.get('contents', {}).get('twoColumnSearchResultsRenderer', {}).get('primaryContents', {}).get('sectionListRenderer', {}).get('contents', [])
                            
                            for section in contents:
                                items = section.get('itemSectionRenderer', {}).get('contents', [])
                                for item in items:
                                    if 'channelRenderer' in item:
                                        channel = self._extract_youtube_channel(item['channelRenderer'])
                                        if channel:
                                            results['channels'].append(channel)
                                    elif 'videoRenderer' in item:
                                        video = self._extract_youtube_video(item['videoRenderer'])
                                        if video:
                                            results['videos'].append(video)
                        except json.JSONDecodeError:
                            pass
        
        except Exception as e:
            print(f"[!] YouTube search error: {e}")
        
        return results
    
    async def _search_twitch(self, query: str) -> Dict:
        """Search Twitch for streamers and clips"""
        results = {'streamers': [], 'clips': []}
        
        try:
            # Use Twitch's search API (requires client ID)
            search_url = f"https://api.twitch.tv/helix/search/channels?query={quote(query)}"
            
            # Note: Real implementation would need Twitch API credentials
            # For now, we'll scrape the web interface
            web_search_url = self.platforms['twitch']['search_url'].format(query=quote(query))
            headers = {'User-Agent': self.platforms['twitch']['user_agent']}
            
            async with self.session.get(web_search_url, headers=headers) as response:
                if response.status == 200:
                    html = await response.text()
                    streamers = self._extract_twitch_streamers(html)
                    results['streamers'].extend(streamers)
        
        except Exception as e:
            print(f"[!] Twitch search error: {e}")
        
        return results
    
    async def _search_mastodon(self, query: str) -> Dict:
        """Search Mastodon for users and posts"""
        results = {'profiles': [], 'posts': []}
        
        try:
            # Search multiple Mastodon instances
            instances = [
                'mastodon.social',
                'mastodon.online',
                'mstdn.social',
                'fosstodon.org'
            ]
            
            for instance in instances:
                try:
                    search_url = f"https://{instance}/api/v2/search?q={quote(query)}&resolve=true"
                    headers = {'User-Agent': self.platforms['mastodon']['user_agent']}
                    
                    async with self.session.get(search_url, headers=headers) as response:
                        if response.status == 200:
                            data = await response.json()
                            
                            # Extract accounts
                            accounts = data.get('accounts', [])
                            for account in accounts:
                                profile = self._extract_mastodon_profile(account)
                                if profile:
                                    results['profiles'].append(profile)
                            
                            # Extract statuses (posts)
                            statuses = data.get('statuses', [])
                            for status in statuses:
                                post = self._extract_mastodon_post(status)
                                if post:
                                    results['posts'].append(post)
                except Exception as e:
                    continue
        
        except Exception as e:
            print(f"[!] Mastodon search error: {e}")
        
        return results
    
    async def _generic_search(self, platform: str, query: str) -> Dict:
        """Generic search for platforms without specific implementations"""
        results = {'profiles': [], 'posts': []}
        
        try:
            platform_config = self.platforms.get(platform, {})
            search_url = platform_config.get('search_url', '').format(query=quote(query))
            
            if search_url:
                headers = {'User-Agent': platform_config.get('user_agent', 'Mozilla/5.0')}
                
                async with self.session.get(search_url, headers=headers) as response:
                    if response.status == 200:
                        html = await response.text()
                        
                        # Generic extraction based on common patterns
                        if BS4_AVAILABLE:
                            soup = BeautifulSoup(html, 'html.parser')
                            
                            # Look for profile links
                            profile_patterns = [
                                f'{platform}.com/user/',
                                f'{platform}.com/profile/',
                                f'{platform}.com/@',
                                f'{platform}.com/u/'
                            ]
                            
                            for pattern in profile_patterns:
                                links = soup.find_all('a', href=re.compile(pattern))
                                for link in links:
                                    profile_url = link.get('href')
                                    if profile_url:
                                        results['profiles'].append({
                                            'platform': platform,
                                            'url': profile_url,
                                            'text': link.get_text(strip=True)
                                        })
        
        except Exception as e:
            print(f"[!] Generic search error for {platform}: {e}")
        
        return results
    
    def _extract_twitter_profile(self, element) -> Optional[SocialProfile]:
        """Extract Twitter profile from HTML element"""
        try:
            username_elem = element.find('span', string=re.compile(r'^@'))
            display_name_elem = element.find('span', {'dir': 'ltr'})
            
            if username_elem and display_name_elem:
                username = username_elem.get_text(strip=True).replace('@', '')
                display_name = display_name_elem.get_text(strip=True)
                
                return SocialProfile(
                    platform='twitter',
                    username=username,
                    display_name=display_name
                )
        except Exception:
            pass
        return None
    
    def _extract_twitter_post(self, element) -> Optional[SocialPost]:
        """Extract Twitter post from HTML element"""
        try:
            author_elem = element.find('span', string=re.compile(r'^@'))
            content_elem = element.find('div', {'data-testid': 'tweetText'})
            
            if author_elem and content_elem:
                author = author_elem.get_text(strip=True).replace('@', '')
                content = content_elem.get_text(strip=True)
                
                return SocialPost(
                    platform='twitter',
                    post_id=str(hash(content)),
                    author=author,
                    content=content,
                    timestamp=datetime.now().isoformat()
                )
        except Exception:
            pass
        return None
    
    def _extract_discord_servers(self, html: str, source_url: str) -> List[Dict]:
        """Extract Discord servers from directory HTML"""
        servers = []
        
        if not BS4_AVAILABLE:
            return servers
        
        try:
            soup = BeautifulSoup(html, 'html.parser')
            
            # Different extraction based on source
            if 'disboard.org' in source_url:
                server_elements = soup.find_all('div', class_='server-card')
                for elem in server_elements:
                    name_elem = elem.find('h3')
                    desc_elem = elem.find('p')
                    
                    if name_elem:
                        servers.append({
                            'name': name_elem.get_text(strip=True),
                            'description': desc_elem.get_text(strip=True) if desc_elem else '',
                            'source': 'disboard'
                        })
            
            elif 'discord.me' in source_url:
                server_elements = soup.find_all('div', class_='server')
                for elem in server_elements:
                    name_elem = elem.find('h4')
                    if name_elem:
                        servers.append({
                            'name': name_elem.get_text(strip=True),
                            'source': 'discord.me'
                        })
        
        except Exception as e:
            print(f"[!] Error extracting Discord servers: {e}")
        
        return servers
    
    def _extract_telegram_posts(self, html: str) -> List[SocialPost]:
        """Extract Telegram posts from channel HTML"""
        posts = []
        
        if not BS4_AVAILABLE:
            return posts
        
        try:
            soup = BeautifulSoup(html, 'html.parser')
            message_elements = soup.find_all('div', class_='tgme_widget_message')
            
            for elem in message_elements:
                content_elem = elem.find('div', class_='tgme_widget_message_text')
                author_elem = elem.find('span', class_='tgme_widget_message_from_author')
                date_elem = elem.find('time')
                
                if content_elem:
                    posts.append(SocialPost(
                        platform='telegram',
                        post_id=elem.get('data-post', ''),
                        author=author_elem.get_text(strip=True) if author_elem else 'Unknown',
                        content=content_elem.get_text(strip=True),
                        timestamp=date_elem.get('datetime', '') if date_elem else ''
                    ))
        
        except Exception as e:
            print(f"[!] Error extracting Telegram posts: {e}")
        
        return posts
    
    def _extract_telegram_channels(self, html: str) -> List[Dict]:
        """Extract Telegram channels from directory HTML"""
        channels = []
        
        if not BS4_AVAILABLE:
            return channels
        
        try:
            soup = BeautifulSoup(html, 'html.parser')
            
            # Extract channel information based on directory structure
            channel_elements = soup.find_all('div', class_='channel-card')
            for elem in channel_elements:
                name_elem = elem.find('h3')
                desc_elem = elem.find('p')
                
                if name_elem:
                    channels.append({
                        'name': name_elem.get_text(strip=True),
                        'description': desc_elem.get_text(strip=True) if desc_elem else '',
                        'platform': 'telegram'
                    })
        
        except Exception as e:
            print(f"[!] Error extracting Telegram channels: {e}")
        
        return channels
    
    def _extract_reddit_users(self, data: Dict) -> List[SocialProfile]:
        """Extract Reddit users from API response"""
        profiles = []
        
        try:
            children = data.get('data', {}).get('children', [])
            for child in children:
                user_data = child.get('data', {})
                
                profiles.append(SocialProfile(
                    platform='reddit',
                    username=user_data.get('name', ''),
                    display_name=user_data.get('subreddit', {}).get('display_name', ''),
                    bio=user_data.get('subreddit', {}).get('public_description', ''),
                    followers=user_data.get('subreddit', {}).get('subscribers', 0)
                ))
        
        except Exception as e:
            print(f"[!] Error extracting Reddit users: {e}")
        
        return profiles
    
    def _extract_reddit_posts(self, data: Dict) -> List[SocialPost]:
        """Extract Reddit posts from API response"""
        posts = []
        
        try:
            children = data.get('data', {}).get('children', [])
            for child in children:
                post_data = child.get('data', {})
                
                posts.append(SocialPost(
                    platform='reddit',
                    post_id=post_data.get('id', ''),
                    author=post_data.get('author', ''),
                    content=post_data.get('title', '') + '\n' + post_data.get('selftext', ''),
                    timestamp=datetime.fromtimestamp(post_data.get('created_utc', 0)).isoformat(),
                    likes=post_data.get('score', 0),
                    comments=post_data.get('num_comments', 0)
                ))
        
        except Exception as e:
            print(f"[!] Error extracting Reddit posts: {e}")
        
        return posts
    
    def _extract_reddit_subreddits(self, data: Dict) -> List[Dict]:
        """Extract Reddit subreddits from API response"""
        subreddits = []
        
        try:
            children = data.get('data', {}).get('children', [])
            for child in children:
                sub_data = child.get('data', {})
                
                subreddits.append({
                    'name': sub_data.get('display_name', ''),
                    'title': sub_data.get('title', ''),
                    'description': sub_data.get('public_description', ''),
                    'subscribers': sub_data.get('subscribers', 0),
                    'platform': 'reddit'
                })
        
        except Exception as e:
            print(f"[!] Error extracting Reddit subreddits: {e}")
        
        return subreddits
    
    def _extract_github_users(self, data: Dict) -> List[SocialProfile]:
        """Extract GitHub users from API response"""
        profiles = []
        
        try:
            items = data.get('items', [])
            for item in items:
                profiles.append(SocialProfile(
                    platform='github',
                    username=item.get('login', ''),
                    display_name=item.get('name', ''),
                    bio=item.get('bio', ''),
                    followers=item.get('followers', 0),
                    following=item.get('following', 0),
                    profile_image=item.get('avatar_url', ''),
                    location=item.get('location', ''),
                    external_links=[item.get('blog', '')] if item.get('blog') else []
                ))
        
        except Exception as e:
            print(f"[!] Error extracting GitHub users: {e}")
        
        return profiles
    
    def _extract_github_repositories(self, data: Dict) -> List[Dict]:
        """Extract GitHub repositories from API response"""
        repositories = []
        
        try:
            items = data.get('items', [])
            for item in items:
                repositories.append({
                    'name': item.get('name', ''),
                    'full_name': item.get('full_name', ''),
                    'description': item.get('description', ''),
                    'owner': item.get('owner', {}).get('login', ''),
                    'stars': item.get('stargazers_count', 0),
                    'forks': item.get('forks_count', 0),
                    'language': item.get('language', ''),
                    'created_at': item.get('created_at', ''),
                    'updated_at': item.get('updated_at', ''),
                    'platform': 'github'
                })
        
        except Exception as e:
            print(f"[!] Error extracting GitHub repositories: {e}")
        
        return repositories
    
    def _extract_mastodon_profile(self, account_data: Dict) -> Optional[SocialProfile]:
        """Extract Mastodon profile from API response"""
        try:
            return SocialProfile(
                platform='mastodon',
                username=account_data.get('username', ''),
                display_name=account_data.get('display_name', ''),
                bio=account_data.get('note', ''),
                followers=account_data.get('followers_count', 0),
                following=account_data.get('following_count', 0),
                posts=account_data.get('statuses_count', 0),
                verified=account_data.get('verified', False),
                profile_image=account_data.get('avatar', ''),
                joined_date=account_data.get('created_at', '')
            )
        except Exception:
            return None
    
    def _extract_mastodon_post(self, status_data: Dict) -> Optional[SocialPost]:
        """Extract Mastodon post from API response"""
        try:
            return SocialPost(
                platform='mastodon',
                post_id=status_data.get('id', ''),
                author=status_data.get('account', {}).get('username', ''),
                content=status_data.get('content', ''),
                timestamp=status_data.get('created_at', ''),
                likes=status_data.get('favourites_count', 0),
                shares=status_data.get('reblogs_count', 0)
            )
        except Exception:
            return None
    
    def _merge_results(self, platform_results: Dict):
        """Merge platform-specific results into main results"""
        for key, value in platform_results.items():
            if key in self.results:
                if isinstance(value, list):
                    self.results[key].extend(value)
                elif isinstance(value, dict):
                    self.results[key].update(value)
    
    def save_results(self, output_file: str = None) -> str:
        """Save results to JSON file"""
        if not output_file:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = f"social_scraper_results_{timestamp}.json"
        
        # Convert dataclass objects to dictionaries
        serializable_results = {}
        for key, value in self.results.items():
            if isinstance(value, list):
                serializable_results[key] = []
                for item in value:
                    if hasattr(item, '__dict__'):
                        serializable_results[key].append(asdict(item))
                    else:
                        serializable_results[key].append(item)
            else:
                serializable_results[key] = value
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(serializable_results, f, indent=2, ensure_ascii=False)
        
        print(f"[+] Results saved to: {output_file}")
        return output_file
    
    def get_summary(self) -> Dict:
        """Get summary of scraped data"""
        summary = {
            'total_profiles': len(self.results['profiles']),
            'total_posts': len(self.results['posts']),
            'platforms_found': set(),
            'top_users': [],
            'keywords_found': set()
        }
        
        # Count platforms
        for profile in self.results['profiles']:
            if hasattr(profile, 'platform'):
                summary['platforms_found'].add(profile.platform)
            elif isinstance(profile, dict):
                summary['platforms_found'].add(profile.get('platform', 'unknown'))
        
        for post in self.results['posts']:
            if hasattr(post, 'platform'):
                summary['platforms_found'].add(post.platform)
            elif isinstance(post, dict):
                summary['platforms_found'].add(post.get('platform', 'unknown'))
        
        summary['platforms_found'] = list(summary['platforms_found'])
        
        return summary
    
    def cleanup(self):
        """Cleanup resources"""
        if self.session and not self.session.closed:
            asyncio.create_task(self.session.close())
        
        if self.driver:
            try:
                self.driver.quit()
            except:
                pass

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Enhanced Social Media Scraper")
    parser.add_argument("--query", required=True, help="Search query")
    parser.add_argument("--platforms", nargs='+', 
                       choices=['twitter', 'instagram', 'facebook', 'linkedin', 'discord', 
                               'telegram', 'reddit', 'tiktok', 'youtube', 'github', 'twitch', 'mastodon'],
                       help="Platforms to search (default: all)")
    parser.add_argument("--output", help="Output file for results")
    parser.add_argument("--headless", action="store_true", default=True, help="Run in headless mode")
    parser.add_argument("--proxy", help="Proxy server (format: http://proxy:port)")
    parser.add_argument("--summary", action="store_true", help="Show summary only")
    
    args = parser.parse_args()
    
    async def main():
        scraper = EnhancedSocialScraper(headless=args.headless, proxy=args.proxy)
        
        try:
            results = await scraper.search_all_platforms(args.query, args.platforms)
            
            if args.summary:
                summary = scraper.get_summary()
                print(json.dumps(summary, indent=2))
            else:
                output_file = scraper.save_results(args.output)
                print(f"[+] Scraping completed. Results saved to: {output_file}")
        
        finally:
            scraper.cleanup()
    
    asyncio.run(main())
