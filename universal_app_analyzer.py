#!/usr/bin/env python3
"""
UNIVERSAL APP ANALYZER
Scans local application directories for licenses and certificates,
generates a structural blueprint, performs online license searches,
and produces an HTML report. Also handles opening URLs.
"""

import os
import json
import sys
import ssl
import certifi

import hashlib
import re
import argparse
import webbrowser
from pathlib import Path
from datetime import datetime
import time
import logging
import shutil
import random
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
import ollama
try:
    from bs4 import BeautifulSoup
except ImportError:
    BeautifulSoup = None

# --- NEW: Import truststore for system certificate integration ---
try:
    import truststore
    TRUSTSTORE_AVAILABLE = True
except ImportError:
    TRUSTSTORE_AVAILABLE = False


# --- NEW: Import SSLInterceptionEngine for local proxy ---
try:
    from ssl_interception_engine import SSLInterceptionEngine
except ImportError:
    SSLInterceptionEngine = None

from typing import Optional, List, Dict, Any

class UniversalAppAnalyzer:
    """A tool to analyze local applications and generate reports."""

    def __init__(self, target_path: str, output_dir: str = "analysis_report", args=None):
        # Check if target_path is a URL before converting to Path
        self.is_target_url = re.match(r'^(http|https)://', target_path) is not None
        if self.is_target_url:
            self.target_path = target_path
            self.target_path_obj = None
            self.is_exe_file = False
        else:
            self.target_path_obj = Path(target_path)
            self.target_path = str(target_path)
            # Check if it's an executable file
            self.is_exe_file = self.target_path_obj.is_file() and self.target_path_obj.suffix.lower() in ['.exe', '.app', '.dmg', '.pkg', '.deb', '.rpm', '.msi']
        
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.args = args
        self.start_time = time.time()
        self.timeout = 600 if args and hasattr(args, 'deep') and args.deep else 300  # 10 minutes for deep scan
        self.model_name = "llama3"
        if args and hasattr(args, 'model') and args.model:
            self.model_name = args.model

        logging.basicConfig(level=logging.INFO,
                            format='[%(asctime)s] [%(levelname)s] %(message)s',
                            datefmt='%Y-%m-%d %H:%M:%S')
        self.logger = logging.getLogger(__name__)

        self.results = {
            "scan_info": {
                "target": str(self.target_path),
                "timestamp": datetime.now().isoformat(),
            },
            "licenses": [],
            "certificates": [],
            "blueprint": {},
            "dependencies": [],
            "online_searches": [],
            "ai_insights": [],
            "copied_licenses": [],
            "errors": []
        }

        self.local_proxy_info = {
            "process": None, "port": None, "active": False
        }

        # Load proxies if a proxy list file is provided
        self.proxies = []
        if args and hasattr(args, 'proxy_list') and args.proxy_list:
            try:
                with open(args.proxy_list, 'r') as f:
                    self.proxies = [line.strip() for line in f if line.strip()]
                if self.proxies:
                    self.logger.info(f"Loaded {len(self.proxies)} proxies from {args.proxy_list}")
            except Exception as e:
                self.logger.error(f"Failed to load proxy list: {e}")
        
        # Initialize dynamic proxy rotator (if available)
        self.proxy_rotator = None
        if args and hasattr(args, 'use_proxy_rotator') and args.use_proxy_rotator:
            try:
                from dynamic_proxy_rotator import DynamicProxyRotator
                api_key = getattr(args, 'proxy_api_key', None)
                api_provider = getattr(args, 'proxy_api_provider', 'smartproxy')
                self.proxy_rotator = DynamicProxyRotator(api_key=api_key, api_provider=api_provider)
                
                # Add static proxies to rotator if provided
                if self.proxies:
                    self.proxy_rotator.add_proxies(self.proxies, pool_type="datacenter")
                
                self.logger.info("Dynamic proxy rotator enabled")
            except ImportError:
                self.logger.warning("DynamicProxyRotator not available")
            except Exception as e:
                self.logger.error(f"Failed to initialize proxy rotator: {e}")
        
        # Initialize Ollama connection
        self.ollama_available = False
        try:
            ollama.list()  # Test connection
            self.ollama_available = True
            self.logger.info("Ollama AI integration available")
        except Exception as e:
            self.logger.warning(f"Ollama not available: {e}")
        
        # Test requests library for online connections
        try:
            requests.get("https://www.google.com", timeout=5, proxies=self._get_proxy())
            self.online_available = True
            self.logger.info("Online connections available")
        except Exception:
            self.online_available = False
            self.logger.warning("Online connections not available")
        
        # Standard User-Agent to mimic a browser for web fetching
        # Enhanced headers to better mimic a real browser and avoid 403 errors
        self.DEFAULT_HEADERS = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br, zstd',
            'Accept-Charset': 'UTF-8',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Sec-Fetch-User': '?1',
            'Cache-Control': 'max-age=0',
            'sec-ch-ua': '"Not_A Brand";v="8", "Chromium";v="120", "Google Chrome";v="120"',
            'sec-ch-ua-mobile': '?0',
            'sec-ch-ua-platform': '"Windows"',
            'sec-ch-ua-platform-version': '"15.0.0"',
            'sec-ch-ua-arch': '"x86"',
            'sec-ch-ua-bitness': '"64"',
            'sec-ch-ua-model': '""',
            'sec-ch-ua-full-version-list': '"Not_A Brand";v="8.0.0.0", "Chromium";v="120.0.6099.109", "Google Chrome";v="120.0.6099.109"',
            'Referer': 'https://www.google.com/',
            'Origin': 'https://www.google.com'
        }
        
        # Create session with retry logic to handle 403/429 errors
        self.session = requests.Session()
        
        # Retry strategy (don't retry on 403 - it means bot detection blocked us)
        retry_strategy = Retry(
            total=3,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],  # Retry server errors, NOT 403
            allowed_methods=["HEAD", "GET", "OPTIONS"]
        )
        
        adapter = HTTPAdapter(max_retries=retry_strategy)
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)
        self.session.headers.update(self.DEFAULT_HEADERS)

        # --- NEW: Inject system trust store for SSL validation ---
        if TRUSTSTORE_AVAILABLE:
            truststore.inject_into_ssl()
            self.logger.info("System trust store injected for SSL validation.")
        
        # Add cookies to session
        self.session.cookies.set('cookie_consent', 'true')
        self.session.cookies.set('session_id', 'fake_session_id')

        self.LICENSE_PATTERNS = {
            'generic_key': [
                r'[A-Z0-9]{4,6}-[A-Z0-9]{4,6}-[A-Z0-9]{4,6}-[A-Z0-9]{4,6}',
                r'license[_-]?key["\']?\s*[:=]\s*["\']([^"\']+)["\']?',
                r'product[_-]?key["\']?\s*[:=]\s*["\']([^"\']+)["\']?',
                r'activation[_-]?key["\']?\s*[:=]\s*["\']([^"\']+)["\']?',
            ],
            'api_keys': [
                r'AIza[0-9A-Za-z-_]{35}',
                r'sk_live_[0-9a-zA-Z]{24}',
                r'[A-Za-z0-9_]{16,}',
                r'api[_-]?key["\']?\s*[:=]\s*["\']([^"\']+)["\']?',
                r'auth[_-]?token["\']?\s*[:=]\s*["\']([^"\']+)["\']?',
            ],
            'licenses': [
                r'Custom License|\.dat|\.key|\.lic|\.txt|\.xml',
                r'Apache License, Version 2\.0',
                r'GNU General Public License v3\.0',
                r'GNU General Public License v2\.0',
                r'BSD License',
                r'Mozilla Public License Version 2\.0',
            ],
            'serial_keys': [
                r'[0-9]{5}-[0-9]{5}-[0-9]{5}-[0-9]{5}',
                r'[A-Z0-9]{5}-[A-Z0-9]{5}-[A-Z0-9]{5}-[A-Z0-9]{5}-[A-Z0-9]{5}',
                r'[A-Z0-9]{4}-[A-Z0-9]{4}-[A-Z0-9]{4}-[A-Z0-9]{4}',
            ],
        }
        self.CERTIFICATE_EXTENSIONS = ['.pem', '.crt', '.cer', '.der', '.p7b', '.p7c', '.p12', '.pfx', '.key', '.sig', '.cert']
        self.LICENSE_FILENAMES = [
            'LICENSE', 'LICENSE.md', 'LICENSE.txt', 'COPYING', 'EULA', 'EULA.txt',
            'activation.key', 'product.key', 'serial.key', 'license.dat', 'license.txt',
            'license.json', 'auth.key', 'validation.key', 'trial.key', 'demo.key',
            'product.dat', 'serial.dat', 'auth.dat', 'validation.dat', 'activation.dat',
            'license.lic', 'product.lic', 'activation.lic', 'key.lic'
        ]
        self.DEPENDENCY_FILES = ['requirements.txt', 'package.json', 'package-lock.json', 'pom.xml', 'build.gradle']
        self.LICENSE_EXTENSIONS = [
            '.lic', '.license', '.key', '.serial', '.reg', '.cfg', '.conf', '.ini',
            '.steam', '.steamid', '.steamkey', '.epic', '.origin', '.uplay',
            '.gog', '.battlenet', '.humble', '.itch', '.activation', '.product',
            '.dat', '.token', '.auth', '.validation', '.cert', '.certificate',
            '.keystore', '.truststore', '.p12', '.pfx', '.jks'
        ]

    def is_url(self, path: str) -> bool:
        """Check if the given path is a URL."""
        return re.match(r'^(http|https)://', path) is not None
    
    def search_drives_for_app(self, exe_name: str, drives: Optional[List[str]] = None) -> List[Path]:
        """Search specified drives for an executable file."""
        if drives is None:
            drives = ['C:', 'D:']
        
        self.logger.info(f"Searching drives {drives} for: {exe_name}")
        found_paths = []
        
        for drive in drives:
            self.logger.info(f"Scanning drive {drive}...")
            try:
                drive_path = Path(drive + "\\")
                if not drive_path.exists():
                    self.logger.warning(f"Drive {drive} does not exist")
                    continue
                
                # Search Program Files, Program Files (x86), and common app locations
                search_paths = [
                    drive_path / "Program Files",
                    drive_path / "Program Files (x86)",
                    drive_path / "ProgramData",
                ]
                
                # Add User AppData paths
                for user_dir in (drive_path / "Users").iterdir() if (drive_path / "Users").exists() else []:
                    if user_dir.is_dir():
                        search_paths.append(user_dir / "AppData" / "Local")
                        search_paths.append(user_dir / "AppData" / "Roaming")
                
                for search_dir in search_paths:
                    if not search_dir.exists():
                        continue
                    try:
                        self.logger.debug(f"Scanning: {search_dir}")
                        for root, dirs, files in os.walk(search_dir, onerror=lambda e: None):
                            if time.time() - self.start_time > self.timeout:
                                break
                            
                            # Check current directory
                            for file in files:
                                if file.lower() == exe_name.lower():
                                    full_path = Path(root) / file
                                    found_paths.append(full_path)
                                    self.logger.info(f"Found: {full_path}")
                            
                            # Limit depth to avoid scanning forever
                            if len(Path(root).parts) - len(search_dir.parts) > 10:
                                dirs[:] = []  # Don't recurse deeper
                    except (PermissionError, OSError) as e:
                        self.logger.debug(f"Permission denied: {search_dir}")
                        continue
                    except Exception as e:
                        self.logger.debug(f"Error searching {search_dir}: {e}")
                        continue
            except Exception as e:
                self.logger.warning(f"Error scanning drive {drive}: {e}")
        
        self.logger.info(f"Found {len(found_paths)} instances of {exe_name}")
        return found_paths
    
    def find_app_installation_dir(self, exe_path: Path) -> Optional[Path]:
        """Find the installation directory for an executable."""
        # Get the directory containing the executable
        app_dir = exe_path.parent
        
        # Common patterns: look for application files (dll, config, resources, etc.)
        # in the same directory or immediate subdirectories
        self.logger.info(f"Analyzing app directory: {app_dir}")
        
        # Check if this looks like an app directory
        app_files = list(app_dir.glob("*.dll")) + list(app_dir.glob("*.exe")) + list(app_dir.glob("*.config"))
        if len(app_files) > 0:
            return app_dir
        
        # Check parent directories
        for parent_dir in app_dir.parents:
            if any(parent_dir.glob("*.dll")) or any(parent_dir.glob("*.config")):
                return parent_dir
        
        return app_dir    
    
    def _get_proxy(self, task_type: str = "general") -> Optional[Dict[str, str]]:
        """
        Get a proxy. Prioritizes dynamic rotator, then local proxy, then static list.
        
        Args:
            task_type: Task type ('general', 'scraping', 'validation', 'heavy')
        
        Returns:
            Proxy dict for requests library
        """
        # Prioritize local proxy if it's running
        if self.local_proxy_info["active"] and self.local_proxy_info["port"]:
            proxy_url = f"http://127.0.0.1:{self.local_proxy_info['port']}"
            self.logger.info(f"Using local interception proxy: {proxy_url}")
            return {"http": proxy_url, "https": proxy_url}
        
        # Use dynamic proxy rotator if available
        if self.proxy_rotator:
            proxy_str = self.proxy_rotator.get_proxy(pool_type="datacenter", task_type=task_type)
            if proxy_str:
                self.logger.info(f"Using rotated proxy: {proxy_str[:30]}...")
                return {"http": proxy_str, "https": proxy_str}
        
        # Fallback to static proxy list
        if not self.proxies:
            return None
        
        import random
        proxy_url = random.choice(self.proxies)
        self.logger.info(f"Using static proxy: {proxy_url}")
        return {
            "http": proxy_url,
            "https": proxy_url,
        }
    
    def _mark_proxy_result(self, proxy: Dict[str, str], success: bool, status_code: int = None):
        """Report proxy performance to rotator."""
        if self.proxy_rotator and proxy:
            proxy_str = proxy.get('http') or proxy.get('https')
            if proxy_str:
                self.proxy_rotator.mark_proxy_result(proxy_str, success, status_code)

    def _start_local_proxy(self, target_domain: str):
        """Starts a local interception proxy if SSLInterceptionEngine is available."""
        if SSLInterceptionEngine:
            self.logger.info("Attempting to start local interception proxy...")
            self.ssl_engine = SSLInterceptionEngine()
            proxy_result = self.ssl_engine.start_mitm_proxy(target_domain)
            if proxy_result.get('success'):
                self.local_proxy_info['port'] = proxy_result.get('proxy_port')
                self.local_proxy_info['active'] = True
                self.logger.info(f"Local interception proxy started on port {self.local_proxy_info['port']}")
            else:
                self.logger.error(f"Failed to start local proxy: {proxy_result.get('details')}")
        else:
            self.logger.warning("SSLInterceptionEngine not available. Cannot start local proxy.")
    
    def copy_license_file(self, source_path: str, destination_dir: Optional[str] = None) -> Dict:
        """Copy a license file to a specified directory."""
        source = Path(source_path)
        if not source.exists():
            self.logger.error(f"License file not found: {source_path}")
            return {"success": False, "error": "File not found"}
        
        if destination_dir is None:
            destination_dir = self.output_dir / "copied_licenses"
        else:
            destination_dir = Path(destination_dir)
        
        destination_dir.mkdir(parents=True, exist_ok=True)
        
        destination = destination_dir / source.name
        try:
            shutil.copy2(source, destination)
            self.logger.info(f"Copied license: {source.name} -> {destination}")
            
            result = {
                "success": True,
                "source": str(source),
                "destination": str(destination),
                "size": source.stat().st_size
            }
            self.results["copied_licenses"].append(result)
            return result
        except Exception as e:
            self.logger.error(f"Failed to copy license: {e}")
            return {"success": False, "error": str(e)}
    
    def analyze_with_ai(self, text_content: str, prompt: str = "Analyze this license text and provide insights.") -> Optional[str]:
        """Use Ollama AI to analyze license content."""
        if not self.ollama_available:
            self.logger.warning("Ollama not available for AI analysis")
            return None
        
        try:
            self.logger.info(f"Using Ollama AI for license analysis with model '{self.model_name}'...")
            
            # For large files, process in chunks to avoid token limits
            # Most models have context limits, so we'll process intelligently
            content_length = len(text_content)
            max_content_length = 100000  # Keep full content for up to 100k chars
            
            if content_length > max_content_length:
                self.logger.info(f"Content is large ({content_length} chars), processing first {max_content_length} chars and last 1000 chars")
                # Get beginning and end of file for analysis
                content_to_analyze = text_content[:max_content_length] + f"\n\n[Truncated {content_length - max_content_length} characters]\n\n" + text_content[-1000:]
            else:
                # Use FULL content for smaller files
                content_to_analyze = text_content
                self.logger.info(f"Analyzing FULL content ({content_length} chars)")
            
            full_prompt = f"{prompt}\n\nContent:\n{content_to_analyze}"
            
            self.logger.info(f"Sending prompt to Ollama (content length: {len(content_to_analyze)} chars)")
            response = ollama.chat(
                model=self.model_name,
                messages=[{'role': 'user', 'content': full_prompt}]
            )
            
            ai_analysis = response['message']['content']
            self.logger.info(f"Received AI response ({len(ai_analysis)} chars)")
            
            self.logger.info("AI analysis complete")
            return ai_analysis
        except Exception as e:
            self.logger.error(f"AI analysis failed: {e}")
            import traceback
            self.logger.error(traceback.format_exc())
            return None
    
    def search_online_license_db(self, package_name: str) -> Dict:
        """Search online license databases for a package."""
        if not self.online_available:
            return {"error": "Online connections not available"}
        
        results = {
            "package": package_name,
            "sources": []
        }
        
        # Search multiple license databases
        databases = [
            f"https://pypi.org/pypi/{package_name}/json",
            f"https://registry.npmjs.org/{package_name}",
            f"https://github.com/search?q={package_name}+license&type=repositories"
        ]
        
        for db_url in databases:
            try:
                self.logger.info(f"Querying: {db_url}")
                response = requests.get(db_url, headers=self.DEFAULT_HEADERS, timeout=10, proxies=self._get_proxy())
                if response.status_code == 200:
                    results["sources"].append({
                        "url": db_url,
                        "status": "success",
                        "data": response.json() if 'json' in response.headers.get('content-type', '') else None
                    })
            except Exception as e:
                self.logger.warning(f"Failed to query {db_url}: {e}")
        
        return results
    
    def duplicate_and_research_license(self, license_file_path: str) -> Dict:
        """Copy a license file and perform online research about it."""
        # Copy the license
        copy_result = self.copy_license_file(license_file_path)
        
        if not copy_result.get("success"):
            return copy_result
        
        # Read the license content
        try:
            content = Path(license_file_path).read_text(encoding='utf-8', errors='ignore')
            
            # Analyze with AI if available
            if self.ollama_available:
                ai_analysis = self.analyze_with_ai(content)
                copy_result["ai_analysis"] = ai_analysis
            
            # Research online
            if self.online_available:
                research_result = self.search_online_license_db(
                    Path(license_file_path).stem
                )
                copy_result["online_research"] = research_result
            
            return copy_result
            
        except Exception as e:
            self.logger.error(f"Failed to analyze license: {e}")
            return copy_result

    def fetch_and_analyze_url(self, url: str) -> Dict:
        """Fetch URL content and download license/certificate files."""
        self.logger.info(f"Fetching URL: {url}")
        
        if not self.online_available:
            self.logger.warning("Cannot fetch URL - no internet connection")
            return {"error": "No internet connection"}
        
        try:
            # Add random delay to appear more human-like
            time.sleep(random.uniform(0.5, 2.0))
            
            self.logger.info("Attempting to fetch with session and enhanced headers...")
            response = self.session.get(url, timeout=30, proxies=self._get_proxy())
            
            # Check for 403 before raising
            if response.status_code == 403:
                helpful_msg = f"""
❌ 403 Forbidden: {url} has advanced bot protection

The site has Cloudflare or similar bot detection that blocks automated access.
This is NOT a bug - it's working as intended by the site's security.

💡 Alternative Solutions:
  1. Try analyzing less protected sites (GitHub repos, documentation sites, etc.)
  2. Use --proxy-list with residential proxies
  3. Manually browse the site and download files you need
  4. Check if the site has a public API or repository

Example working sites:
  - https://github.com/user/repo
  - https://docs.python.org
  - https://www.wikipedia.org
                """
                self.logger.error(helpful_msg.strip())
                raise requests.HTTPError(helpful_msg.strip())
            
            response.raise_for_status()
            content = response.text
            
            self.logger.info(f"Successfully fetched URL, {len(content)} bytes")

            # Use Ollama to analyze the raw page content for license info
            if self.ollama_available:
                self.logger.info("=" * 60)
                self.logger.info("STARTING AI ANALYSIS WITH OLLAMA")
                self.logger.info(f"Model: {self.model_name}")
                self.logger.info(f"Content size: {len(content)} bytes")
                self.logger.info("=" * 60)
                try:
                    page_text = ""
                    if BeautifulSoup:
                        self.logger.info("Parsing HTML with BeautifulSoup...")
                        soup = BeautifulSoup(content, 'html.parser')
                        page_text = soup.get_text(separator=' ', strip=True)
                        self.logger.info(f"Extracted {len(page_text)} characters of text from HTML")
                    else:
                        self.logger.warning("BeautifulSoup4 not installed. Analyzing raw HTML (less accurate). Run 'pip install beautifulsoup4' for better analysis.")
                        page_text = content
                    
                    ai_prompt = """You are analyzing a webpage for license information. Look for:
1. License keys, activation codes, serial numbers
2. Mentions of software licenses (MIT, GPL, Apache, proprietary, etc.)
3. Links to license files or documentation
4. Pricing, subscription, or trial information
5. Authentication or validation mechanisms

Provide a comprehensive analysis of what you find."""

                    self.logger.info("Sending content to Ollama AI for analysis...")
                    ai_analysis = self.analyze_with_ai(page_text, ai_prompt)

                    if ai_analysis:
                        self.results["ai_insights"].append({
                            "source_url": url,
                            "license_text": page_text[:500],
                            "analysis": ai_analysis,
                            "timestamp": datetime.now().isoformat()
                        })
                        self.logger.info(f"AI analysis SUCCESS: Returned {len(ai_analysis)} characters")
                        self.logger.info(f"AI Analysis Preview: {ai_analysis[:200]}...")
                    else:
                        self.logger.warning("AI analysis returned no results")
                except Exception as e:
                    self.logger.error(f"AI analysis failed: {e}")
                    import traceback
                    self.logger.error(traceback.format_exc())
                finally:
                    self.logger.info("=" * 60)
                    self.logger.info("AI ANALYSIS COMPLETE")
                    self.logger.info("=" * 60)
            else:
                self.logger.warning("Ollama not available - skipping AI analysis")
                self.logger.info("To enable AI analysis, install Ollama: https://ollama.ai")
            
            import re
            from urllib.parse import urljoin
            
            # Extract all links from page
            all_links = re.findall(r'href=["\']([^"\']+)["\']', content)
            all_links.extend(re.findall(r'src=["\']([^"\']+)["\']', content))
            
            # Find license and certificate file links
            license_cert_files = []
            license_keywords = ['license', 'certificate', 'cert', 'key', 'serial', 'auth', 'activation', 
                              'product', 'validation', 'token', 'credential', 'secret']
            
            for link in all_links:
                link_lower = link.lower()
                # Check for license files by extension
                if any(ext in link_lower for ext in self.LICENSE_EXTENSIONS):
                    license_cert_files.append(urljoin(url, link))
                # Check for certificate files by extension
                elif any(ext in link_lower for ext in self.CERTIFICATE_EXTENSIONS):
                    license_cert_files.append(urljoin(url, link))
                # Check for license filenames
                elif any(name in link_lower for name in self.LICENSE_FILENAMES):
                    license_cert_files.append(urljoin(url, link))
                # Check for license keywords in URL
                elif any(keyword in link_lower for keyword in license_keywords):
                    # Only add if it looks like a file (has an extension or ends without /)
                    if '.' in link.split('/')[-1] or link[-1] != '/':
                        license_cert_files.append(urljoin(url, link))
            
            self.logger.info(f"Found {len(license_cert_files)} potential license/certificate files")
            
            if len(license_cert_files) == 0:
                self.logger.warning("=" * 60)
                self.logger.warning("NO LICENSE FILES FOUND ON THIS PAGE")
                self.logger.warning("=" * 60)
                self.logger.info("This is normal for most modern websites. Most SaaS applications like Warp.dev don't host downloadable license files on their public pages.")
                self.logger.info("The AI analysis above will still analyze the page content for license mentions, pricing, etc.")
                self.logger.warning("=" * 60)
            
            # Download ALL the files (no limit)
            downloaded_files = []
            download_dir = self.output_dir / "downloaded_licenses"
            download_dir.mkdir(exist_ok=True)
            
            if len(license_cert_files) > 0:
                self.logger.info(f"Downloading ALL {len(license_cert_files)} license/certificate files...")
            
            for file_url in list(set(license_cert_files)):  # Download ALL files, no limit
                try:
                    self.logger.info(f"[{len(downloaded_files) + 1}/{len(license_cert_files)}] Downloading: {file_url}")
                    # Add delay between downloads
                    time.sleep(random.uniform(0.3, 1.0))
                    # Use session with same browser headers for file downloads
                    file_response = self.session.get(file_url, timeout=15, proxies=self._get_proxy())
                    file_response.raise_for_status()
                    
                    # Extract filename from URL
                    filename = file_url.split('/')[-1] or "unknown_file"
                    # Clean filename
                    filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
                    
                    file_path = download_dir / filename
                    # Save the FULL file content
                    file_path.write_bytes(file_response.content)
                    
                    self.logger.info(f"    Downloaded: {filename} ({len(file_response.content)} bytes)")
                    
                    file_info = {
                        "url": file_url,
                        "local_path": str(file_path),
                        "size": len(file_response.content),
                        "type": "license" if any(ext in filename.lower() for ext in self.LICENSE_EXTENSIONS + ['.license', '.key', '.dat']) else "certificate"
                    }
                    
                    # Analyze downloaded file with AI if available - use FULL file content
                    if self.ollama_available:
                        try:
                            # Try to read as text for analysis
                            try:
                                file_content = file_path.read_text(encoding='utf-8', errors='ignore')
                                self.logger.info(f"    Analyzing file with Ollama AI: {len(file_content)} characters")
                                ai_prompt = "Analyze this license/certificate file content and extract ALL key information, license keys, activation codes, certificates, serial numbers, and any security-sensitive data. Provide a comprehensive analysis."
                                ai_analysis = self.analyze_with_ai(file_content, ai_prompt)  # Pass FULL content, not truncated
                                file_info["ai_analysis"] = ai_analysis
                                self.logger.info(f"    AI analysis complete for {filename}")
                            except Exception:
                                # If text reading fails, try binary analysis
                                self.logger.warning(f"    Could not read {filename} as text, attempting binary analysis")
                                file_content = file_path.read_bytes()
                                ai_prompt = "This is a binary file. Analyze its structure and extract any readable information, certificate data, or license information you can find."
                                ai_analysis = self.analyze_with_ai(str(file_content[:5000]), ai_prompt)
                                file_info["ai_analysis"] = ai_analysis
                        except Exception as e:
                            self.logger.warning(f"Could not analyze file {filename} with AI: {e}")
                    
                    downloaded_files.append(file_info)
                    self.results["licenses"].append(file_info)
                    
                except Exception as e:
                    self.logger.warning(f"Failed to download {file_url}: {e}")
            
            if len(downloaded_files) > 0:
                self.logger.info(f"Successfully downloaded {len(downloaded_files)} files")
            
            # Create blueprint of found files
            blueprint = {
                "source_url": url,
                "files_found": len(license_cert_files),
                "files_downloaded": len(downloaded_files),
                "downloaded_files": [f["local_path"] for f in downloaded_files],
                "sample_urls": list(set(all_links))[:50]
            }
            
            self.results["blueprint"] = blueprint
            url_info = {
                "url": url,
                "files_found": len(license_cert_files),
                "files_downloaded": len(downloaded_files),
                "downloaded_files": downloaded_files
            }
            
            return url_info
            
        except Exception as e:
            error_str = str(e)
            self.logger.error(f"Failed to fetch URL: {error_str}")
            
            # Provide helpful message for 403 errors
            if "403" in error_str or "Forbidden" in error_str:
                helpful_msg = f"❌ Access Denied (403): {url} has advanced bot protection (likely Cloudflare) that blocks automated access.\n\n💡 Solutions:\n  1. Try a less protected site (GitHub, Wikipedia, etc.)\n  2. Use --proxy-list to route through a residential proxy\n  3. Manually download files from the site\n  4. Check if the site has a /robots.txt or public API"
                self.logger.warning(helpful_msg)
                self.results['errors'].append(f"403 Forbidden - {url} has advanced bot protection. Try a less protected site or use proxies.")
            else:
                self.results['errors'].append(f"Failed to fetch or analyze URL {url}: {error_str}")
            
            return {"error": error_str}
    
    def analyze(self):
        """Main analysis orchestrator."""
        if self.is_target_url:
            try:
                url = str(self.target_path)
                self.logger.info(f"Processing URL: {url}")
                
                # --- NEW: Start local proxy for URL analysis ---
                if self.args and hasattr(self.args, 'use_local_proxy') and self.args.use_local_proxy:
                    from urllib.parse import urlparse
                    domain = urlparse(url).netloc
                    self._start_local_proxy(domain)
    
                # Fetch and analyze URL (this includes AI analysis)
                url_info = self.fetch_and_analyze_url(url)
                
                # If there was an error fetching (like no internet), log it.
                if url_info and url_info.get("error"):
                    if "No internet connection" in url_info["error"]:
                        self.results['errors'].append(f"Cannot fetch URL '{url}': No internet connection.")
    
                # Wait a moment for any final processing
                self.logger.info("Processing complete, generating reports...")
                time.sleep(1)
                
                # Generate reports first
                self.generate_html_report()
                self.save_json_report()
                
                report_path = self.output_dir / "analysis_report.html"
                self.logger.info(f"URL analysis complete. Report: {report_path}")
                
                # Show notification
                files_found = url_info.get("files_downloaded", 0) if url_info else 0
                ai_insights_count = len(self.results.get("ai_insights", []))
                notification_msg = f"Analysis Complete! Found {files_found} downloadable files from {url}"
                if ai_insights_count > 0:
                    notification_msg += f" | AI analyzed {ai_insights_count} content sections"
                self.show_browser_notification(notification_msg)
                
                # Open the report in the browser
                try:
                    time.sleep(3)  # Give notification time to show
                    report_uri = report_path.resolve().as_uri()
                    self.logger.info(f"Opening report in browser: {report_uri}")
                    webbrowser.open_new_tab(report_uri)
                except Exception as e:
                    self.logger.error(f"Failed to open browser: {e}")
            finally:
                # --- NEW: Stop local proxy if it was started ---
                if self.local_proxy_info.get("active") and hasattr(self, 'ssl_engine'):
                    self.logger.info("Stopping local interception proxy...")
                    self.ssl_engine.stop()
                return

        # Check if it's an executable file - need to find the app directory
        if self.is_exe_file:
            self.logger.info("=" * 60)
            self.logger.info(f"EXECUTABLE FILE DETECTED: {self.target_path_obj.name}")
            self.logger.info("=" * 60)
            
            # Get the EXE name
            exe_name = self.target_path_obj.name
            
            # If the EXE already exists in a directory, check if it's part of an installation
            if self.target_path_obj.exists():
                potential_app_dir = self.find_app_installation_dir(self.target_path_obj)
                if potential_app_dir and any(potential_app_dir.glob("*.dll")) or any(potential_app_dir.glob("*.config")):
                    self.logger.info(f"Found application directory at: {potential_app_dir}")
                    self.target_path_obj = potential_app_dir
                    self.target_path = str(potential_app_dir)
                else:
                    # Search for installed instances across drives
                    drives_to_search = ['C:', 'D:']
                    if self.args and hasattr(self.args, 'drives'):
                        drives_to_search = self.args.drives
                    self.logger.info(f"Searching drives {drives_to_search} for installed application: {exe_name}")
                    found_apps = self.search_drives_for_app(exe_name, drives_to_search)
                    
                    if found_apps:
                        # Use the first found installation
                        app_path = found_apps[0]
                        self.logger.info(f"Found installation at: {app_path}")
                        
                        # Get the installation directory
                        app_dir = self.find_app_installation_dir(app_path)
                        self.logger.info(f"Using application directory: {app_dir}")
                        
                        # Update target path to the app directory
                        self.target_path_obj = app_dir
                        self.target_path = str(app_dir)
                    else:
                        self.logger.warning(f"No installed version found for {exe_name}")
                        self.logger.info(f"Using provided file's directory: {self.target_path_obj.parent}")
                        self.target_path_obj = self.target_path_obj.parent
                        self.target_path = str(self.target_path_obj)
            
            self.logger.info("=" * 60)
            self.logger.info(f"TARGET DIRECTORY: {self.target_path}")
            self.logger.info("=" * 60)
        
        if not self.target_path_obj.exists():
            self.logger.error(f"Path '{self.target_path}' does not exist.")
            return
        
        if not self.target_path_obj.is_dir():
            self.logger.error(f"Path '{self.target_path}' is not a valid directory.")
            return

        self.logger.info(f"Starting analysis of: {self.target_path}")

        # --- NEW: Start local proxy for local app analysis ---
        if self.args and hasattr(self.args, 'use_local_proxy') and self.args.use_local_proxy:
            # For local apps, we might not know the domain, so we start a generic proxy
            self._start_local_proxy("*")

        # Determine if any specific actions were requested, or default to all
        run_all = not (hasattr(self.args, 'license_blueprint') and self.args.license_blueprint or hasattr(self.args, 'ai_search') and self.args.ai_search)

        if run_all or (hasattr(self.args, 'license_blueprint') and self.args.license_blueprint):
            self.logger.info("Performing local scan and blueprint generation...")
            self.scan_directory()
            self.generate_blueprint()
        
        if run_all or (hasattr(self.args, 'ai_search') and self.args.ai_search):
            # If only --ai-search is specified, we need to scan for dependencies first.
            if not self.results['dependencies']:
                self.scan_directory(scan_only_dependencies=True)
            self.logger.info("Performing online license search for dependencies...")
            self.perform_online_license_search()

        self.generate_html_report()
        self.save_json_report()

        report_path = self.output_dir / "analysis_report.html"
        self.logger.info(f"Analysis complete. Report generated at: {report_path}")
        
        # Show browser notification
        licenses_found = len(self.results["licenses"])
        copied_count = len([c for c in self.results["copied_licenses"] if c.get("success")])
        self.show_browser_notification(
            f"✅ Scan Complete! Found {licenses_found} licenses, copied {copied_count} files."
        )
        
        # Open the report in browser
        try:
            time.sleep(2)  # Wait for notification to show
            report_uri = report_path.resolve().as_uri()
            self.logger.info(f"Opening report in browser: {report_uri}")
            webbrowser.open(report_uri)
        except Exception as e:
            self.logger.error(f"Failed to open browser: {e}")

    def scan_directory(self, scan_only_dependencies: bool = False):
        """Scan the directory for licenses, certificates, and dependencies."""
        if scan_only_dependencies:
            self.logger.info("Scanning for dependency files...")
        else:
            self.logger.info("Scanning for licenses, certificates, and dependency files...")

        for root, _, files in os.walk(self.target_path_obj):
            if time.time() - self.start_time > self.timeout:
                self.logger.warning("Scan timed out.")
                break

            for file in files:
                file_path = Path(root) / file
                
                # Skip system and cache directories
                if any(skip in str(file_path).lower() for skip in ['__pycache__', '.git', 'node_modules', 'cache', 'temp']):
                    continue
                
                if file_path.name in self.DEPENDENCY_FILES:
                    self.parse_dependency_file(file_path)
                
                if scan_only_dependencies:
                    continue

                # Check for certificate files
                if file_path.suffix.lower() in self.CERTIFICATE_EXTENSIONS:
                    self.results["certificates"].append({"file": str(file_path)})

                # Check for license extension files
                if file_path.suffix.lower() in self.LICENSE_EXTENSIONS or file_path.name in self.LICENSE_FILENAMES:
                    try:
                        content = file_path.read_text(encoding='utf-8', errors='ignore')
                        license_info = {
                            "file": str(file_path), 
                            "type": "License File",
                            "extension": file_path.suffix,
                            "content_excerpt": content[:500]
                        }
                        
                        # Copy the license file unless disabled
                        if not (self.args and hasattr(self.args, 'no_copy') and self.args.no_copy):
                            copy_result = self.copy_license_file(str(file_path))
                            license_info["copy_status"] = copy_result
                        
                        # Perform AI analysis if available
                        if self.ollama_available:
                            ai_analysis = self.analyze_with_ai(content)
                            license_info["ai_analysis"] = ai_analysis
                        
                        self.results["licenses"].append(license_info)
                    except (IOError, OSError) as e:
                        self.logger.warning(f"Could not read license file {file_path}: {e}")
                    continue

                # Analyze all text files for license patterns
                if file_path.suffix.lower() in ['.txt', '.json', '.xml', '.conf', '.cfg', '.ini', '.dat', '.reg']:
                    try:
                        content = file_path.read_text(encoding='utf-8', errors='ignore')
                        self.analyze_content_for_licenses(str(file_path), content)
                    except (IOError, OSError):
                        continue

    def parse_dependency_file(self, file_path: Path):
        """Parse dependency files to extract package names."""
        self.logger.info(f"Found dependency file: {file_path}")
        try:
            content = file_path.read_text(encoding='utf-8')
            if file_path.name == 'requirements.txt':
                dependencies = [line.split('==')[0].split('>')[0].split('<')[0].strip() for line in content.splitlines() if line.strip() and not line.startswith('#')]
                self.results['dependencies'].extend(dependencies)
            elif file_path.name == 'package.json':
                data = json.loads(content)
                deps = data.get('dependencies', {}).keys()
                dev_deps = data.get('devDependencies', {}).keys()
                self.results['dependencies'].extend(list(deps))
                self.results['dependencies'].extend(list(dev_deps))
        except Exception as e:
            self.logger.error(f"Could not parse {file_path}: {e}")

    def perform_online_license_search(self):
        """Open browser tabs to search for licenses of found dependencies."""
        if not self.results['dependencies']:
            return
        
        if not self.online_available:
            self.logger.warning("Online search skipped - no internet connection")
            return
        
        unique_deps = sorted(set(self.results['dependencies']))
        self.logger.info(f"Performing online license search for {len(unique_deps)} dependencies...")
        
        for dep in unique_deps:
            if dep:
                query = f'"{dep}" license'
                url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
                self.results['online_searches'].append({"dependency": dep, "search_url": url})
                
                # Open browser tab
                try:
                    webbrowser.open_new_tab(url)
                    self.logger.info(f"Opened browser tab for: {dep}")
                    time.sleep(0.5)  # Prevent overwhelming the browser
                except Exception as e:
                    self.logger.warning(f"Failed to open browser for {dep}: {e}")
    
    def show_browser_notification(self, message: str, duration: int = 10):
        """Display a browser notification (opens a simple HTML page)."""
        notification_html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <title>License Scanner Notification</title>
            <style>
                body {{ 
                    font-family: Arial, sans-serif; 
                    padding: 20px; 
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    color: white;
                    text-align: center;
                }}
                .notification {{ 
                    background: rgba(255,255,255,0.2);
                    padding: 30px;
                    border-radius: 10px;
                    margin: 50px auto;
                    max-width: 600px;
                }}
                h1 {{ margin-top: 0; }}
                .auto-close {{ font-size: 12px; opacity: 0.8; }}
            </style>
            <script>
                var timeLeft = {duration};
                function updateTimer() {{
                    var timerEl = document.getElementById('timer');
                    if (timerEl) {{
                        timerEl.textContent = 'Auto-closing in ' + timeLeft + ' seconds...';
                        timeLeft--;
                        if (timeLeft >= 0) {{
                            setTimeout(updateTimer, 1000);
                        }} else {{
                            window.close();
                        }}
                    }}
                }}
                setTimeout(updateTimer, 1000);
                setTimeout(() => window.close(), {duration * 1000});
            </script>
        </head>
        <body>
            <div class="notification">
                <h1>License Scanner</h1>
                <p style="font-size: 18px; font-weight: bold;">{message}</p>
                <p class="auto-close" id="timer">Auto-closing in {duration} seconds...</p>
            </div>
        </body>
        </html>
        """
        
        notification_path = self.output_dir / "notification.html"
        try:
            with open(notification_path, 'w', encoding='utf-8') as f:
                f.write(notification_html)
            webbrowser.open_new_tab(notification_path.resolve().as_uri())
            self.logger.info(f"Showing notification: {message}")
        except Exception as e:
            self.logger.warning(f"Failed to show notification: {e}")

    def analyze_content_for_licenses(self, file_path: str, content: str):
        """Analyze file content for license key patterns."""
        for key_type, patterns in self.LICENSE_PATTERNS.items():
            for pattern in patterns:
                try:
                    matches = re.findall(pattern, content, re.IGNORECASE)
                    if matches:
                        for match in matches:
                            self.results["licenses"].append({
                                "file": file_path, "type": key_type, "key_found": match
                            })
                except re.error:
                    continue
    
    def _infer_vendor_licensing_profile(self, smali_code: str, vendor_name: str) -> Dict[str, Any]:
        """
        Infers a company's specific license patterns and validation URLs from Smali/code.
        
        Args:
            smali_code: A large string containing decompiled code from the vendor's APK.
            vendor_name: The name of the vendor (e.g., 'Filmora', 'Wondershare').
        
        Returns:
            A dictionary of inferred patterns and URLs.
        """
        self.logger.info(f"Inferring license profile for {vendor_name} from code...")
        
        inferred_profile = {
            "validation_urls": set(),
            "key_prefixes": set(),
            "local_flag_patterns": set(),
            "certificate_types": set(),
            "api_endpoints": set()
        }
        
        # 1. Extract Hardcoded URLs (Validation/License Servers)
        # Target: invoke-virtual {v0}, Landroid/content/Context;->getString(I)Ljava/lang/String;
        # Target: const-string v0, "https://cbs.wondershare.com/api/v1/license/validate"
        url_pattern = r'const-string\s+v[0-9]{1,2},\s*"(https?://[^"]+)"'
        for match in re.findall(url_pattern, smali_code, re.IGNORECASE):
            # Filter for known license/validation terms
            if any(term in match.lower() for term in ['license', 'validate', 'activate', 'check', 'subscription', 'cbs', 'api', 'auth', 'verify']):
                inferred_profile["validation_urls"].add(match)
        
        # Also check for URL patterns in invoke-static calls
        url_pattern2 = r'"(https?://[a-zA-Z0-9.-]+(?:/[a-zA-Z0-9-._~:/?#\[\]@!$&\'()*+,;=%]*)?)"'
        for match in re.findall(url_pattern2, smali_code, re.IGNORECASE):
            if any(term in match.lower() for term in ['license', 'validate', 'activate', 'check', 'subscription', 'api']):
                inferred_profile["validation_urls"].add(match)
        
        # 2. Extract Hardcoded Key Patterns (Prefixes)
        # Target: const-string v0, "WS-"
        prefix_pattern = r'const-string\s+v[0-9]{1,2},\s*"([A-Z]{2,4}[-_][^"]*)"'
        for match in re.findall(prefix_pattern, smali_code, re.IGNORECASE):
            # Only accept patterns that look like keys
            if len(match.strip()) > 2 and len(match.strip()) < 20:
                inferred_profile["key_prefixes"].add(match.strip())
        
        # 3. Extract Local Flag Keys (For config file mods)
        # Target: .field public static final is_premium:I = 0x7f0e00f5
        # Target: const-string v0, "isActivated"
        flag_pattern = r'const-string\s+v[0-9]{1,2},\s*"(is[^"]*ed|is[^"]*ium|is[^"]*lid|trial[^"]*|premium|activated|validated)"'
        for match in re.findall(flag_pattern, smali_code, re.IGNORECASE):
            inferred_profile["local_flag_patterns"].add(match.strip())
        
        # Also check field definitions
        field_pattern = r'\.field\s+(?:public\s+)?(?:static\s+)?(?:final\s+)?([a-zA-Z_][a-zA-Z0-9_]*):[IZ]'
        for match in re.findall(field_pattern, smali_code, re.IGNORECASE):
            if any(term in match.lower() for term in ['premium', 'activated', 'trial', 'license', 'valid', 'expired']):
                inferred_profile["local_flag_patterns"].add(match)
        
        # 4. Certificate/DRM type (e.g., "BEGIN CERTIFICATE", ".pfx")
        cert_pattern = r'const-string\s+v[0-9]{1,2},\s*"(.*(?:pfx|cert|key|drm|denuvo|signature).*)"'
        for match in re.findall(cert_pattern, smali_code, re.IGNORECASE):
            inferred_profile["certificate_types"].add(match.strip())
        
        # 5. Extract API endpoint patterns
        api_pattern = r'(/api/v\d+/[a-zA-Z0-9/_]+|/api/[a-zA-Z0-9/_]+)'
        for match in re.findall(api_pattern, smali_code, re.IGNORECASE):
            if any(term in match.lower() for term in ['license', 'validate', 'activate', 'check', 'subscription']):
                inferred_profile["api_endpoints"].add(match)
        
        # Convert sets to lists for JSON serialization
        inferred_profile = {
            "validation_urls": list(inferred_profile["validation_urls"]),
            "key_prefixes": list(inferred_profile["key_prefixes"]),
            "local_flag_patterns": list(inferred_profile["local_flag_patterns"]),
            "certificate_types": list(inferred_profile["certificate_types"]),
            "api_endpoints": list(inferred_profile["api_endpoints"]),
            "vendor": vendor_name
        }
        
        self.logger.info(f"Inference Complete. Found {len(inferred_profile['validation_urls'])} URLs, "
                        f"{len(inferred_profile['key_prefixes'])} prefixes, "
                        f"{len(inferred_profile['local_flag_patterns'])} flags.")
        
        return inferred_profile
    
    def _analyze_binary_hex(self, binary_path: Path) -> Dict[str, Any]:
        """
        Analyze EXE/APP binary file using hex patterns and string extraction.
        
        Args:
            binary_path: Path to EXE/APP/DLL file
        
        Returns:
            Dictionary with extracted patterns, strings, and license indicators
        """
        self.logger.info(f"Analyzing binary: {binary_path}")
        findings = {
            "validation_urls": set(),
            "key_prefixes": set(),
            "local_flag_patterns": set(),
            "certificate_types": set(),
            "api_endpoints": set(),
            "license_strings": [],
            "dll_imports": [],
            "hex_patterns": []
        }
        
        try:
            with open(binary_path, 'rb') as f:
                # Read first 10MB for performance
                data = f.read(10 * 1024 * 1024)
                hex_data = data.hex()
                
                # Extract readable strings (ASCII)
                import re
                strings = re.findall(rb'[\x20-\x7E]{4,}', data)
                text_content = b''.join(strings[:1000]).decode('ascii', errors='ignore')
                
                # Pattern 1: Extract URLs (http/https)
                url_pattern = r'https?://[^\s\x00]{3,100}'
                for match in re.findall(url_pattern, text_content, re.IGNORECASE):
                    # Filter for license/validation terms
                    if any(term in match.lower() for term in ['license', 'validate', 'activate', 'check', 'subscription', 'api']):
                        findings["validation_urls"].add(match)
                
                # Pattern 2: Extract API endpoints
                endpoint_pattern = r'/api/[a-zA-Z0-9/_\-]+'
                for match in re.findall(endpoint_pattern, text_content):
                    findings["api_endpoints"].add(match)
                
                # Pattern 3: Extract key prefixes (e.g., WS-, FILMORA-, SERIAL-)
                key_prefix_pattern = r'\b([A-Z]{2,6}[-_])[A-Z0-9]{8,30}\b'
                for match in re.findall(key_prefix_pattern, text_content):
                    findings["key_prefixes"].add(match)
                
                # Pattern 4: Extract license flags (isPremium, isActivated, etc.)
                flag_pattern = r'\b(is[A-Z][a-zA-Z]*|trial[A-Z][a-zA-Z]*|license[A-Z][a-zA-Z]*)\b'
                for match in re.findall(flag_pattern, text_content):
                    findings["local_flag_patterns"].add(match)
                
                # Pattern 5: Extract certificate/DRM indicators
                cert_pattern = r'\b\.(pfx|cert|p12|key|pem)\b|BEGIN CERTIFICATE|X509|RSA'
                for match in re.findall(cert_pattern, text_content, re.IGNORECASE):
                    findings["certificate_types"].add(match.lower())
                
                # Pattern 6: DLL imports (license-related)
                dll_imports = re.findall(r'[A-Z][a-zA-Z]*\.dll', text_content, re.IGNORECASE)
                license_dlls = [d for d in dll_imports if any(term in d.lower() for term in ['license', 'protect', 'drm', 'validate'])]
                findings["dll_imports"] = license_dlls[:20]
                
                # Pattern 7: Hex patterns for common license check sequences
                # Look for common assembly patterns in hex
                license_hex_patterns = [
                    ('8B4C2404', 'mov ecx, [esp+4]'),  # Common license check prologue
                    ('803C0800', 'cmp byte ptr [eax+ecx], 0'),  # Null check
                    ('7404', 'je'),  # Conditional jump
                ]
                for hex_pattern, desc in license_hex_patterns:
                    if hex_pattern.lower() in hex_data.lower():
                        findings["hex_patterns"].append({
                            "pattern": hex_pattern,
                            "description": desc,
                            "offset": hex_data.lower().find(hex_pattern.lower())
                        })
                
                # Extract license-related strings
                license_terms = ['license', 'activation', 'trial', 'premium', 'subscription', 'expire']
                for term in license_terms:
                    matches = re.findall(rf'\b{term}[A-Za-z0-9_]*\b', text_content, re.IGNORECASE)
                    findings["license_strings"].extend(matches[:10])
                
                # Convert sets to lists for JSON serialization
                findings["validation_urls"] = list(findings["validation_urls"])
                findings["key_prefixes"] = list(findings["key_prefixes"])
                findings["local_flag_patterns"] = list(findings["local_flag_patterns"])
                findings["certificate_types"] = list(findings["certificate_types"])
                findings["api_endpoints"] = list(findings["api_endpoints"])
                
        except Exception as e:
            self.logger.error(f"Error analyzing binary {binary_path}: {e}")
        
        return findings
    
    def analyze_vendor(self, vendor_name: str = None, app_path: str = None, exe_path: str = None) -> Dict[str, Any]:
        """
        AI-Driven Target Analysis Workflow - Perform targeted scanning and AI inference.
        Supports EXE/APP/DLL files with hex analysis, plus legacy APK support.
        
        Args:
            vendor_name: Name of vendor (e.g., 'Filmora', 'Wondershare')
            app_path: Path to APP file (macOS) or EXE/APP/EXE/DLL to analyze
            exe_path: Path to EXE/DLL file (Windows) - alternative to app_path
        
        Returns:
            Dictionary containing inferred profile and scan results
        """
        self.logger.info(f"Starting vendor analysis for: {vendor_name or 'Unknown'}")
        
        inferred_profile = {}
        binary_code = ""
        binary_path = Path(app_path) if app_path else (Path(exe_path) if exe_path else None)
        
        # If EXE/APP/DLL path provided, analyze binary
        if binary_path and binary_path.exists():
            file_ext = binary_path.suffix.lower()
            if file_ext in ['.exe', '.app', '.dll', '.so', '.dylib']:
                self.logger.info(f"Analyzing binary: {binary_path}")
                binary_findings = self._analyze_binary_hex(binary_path)
                
                # Convert binary findings to inferred profile format
                inferred_profile = {
                    "vendor": vendor_name or binary_path.stem,
                    "validation_urls": list(set(binary_findings.get("validation_urls", []))),
                    "key_prefixes": list(set(binary_findings.get("key_prefixes", []))),
                    "local_flag_patterns": list(set(binary_findings.get("local_flag_patterns", []))),
                    "certificate_types": list(set(binary_findings.get("certificate_types", []))),
                    "api_endpoints": list(set(binary_findings.get("api_endpoints", []))),
                    "dll_imports": binary_findings.get("dll_imports", []),
                    "hex_patterns": binary_findings.get("hex_patterns", []),
                    "license_strings": binary_findings.get("license_strings", [])
                }
                
                # Also scan for license files in the same directory
                license_files_found = []
                parent_dir = binary_path.parent
                for lic_file in ['license', 'lic', 'key', 'activation', 'trial']:
                    for ext in ['.txt', '.dat', '.json', '.xml', '.plist', '.reg']:
                        potential_file = parent_dir / f"{lic_file}{ext}"
                        if potential_file.exists():
                            license_files_found.append(str(potential_file))
                            self.logger.info(f"Found license file: {potential_file}")
                
                if license_files_found:
                    inferred_profile["license_files"] = license_files_found
                    
            elif file_ext == '.apk':
                # Legacy APK support (still works)
                self.logger.info(f"Decompiling APK: {binary_path}")
                try:
                    import subprocess
                    import tempfile
                    
                    with tempfile.TemporaryDirectory() as tmpdir:
                        decompile_dir = Path(tmpdir) / "decompiled"
                        result = subprocess.run(
                            ['apktool', 'd', str(binary_path), '-o', str(decompile_dir), '-f'],
                            capture_output=True,
                            timeout=300
                        )
                        
                        if result.returncode == 0:
                            smali_files = list(decompile_dir.rglob('*.smali'))
                            self.logger.info(f"Found {len(smali_files)} Smali files")
                            
                            for smali_file in smali_files[:100]:
                                try:
                                    with open(smali_file, 'r', encoding='utf-8', errors='ignore') as f:
                                        binary_code += f.read() + "\n"
                                except Exception as e:
                                    self.logger.debug(f"Error reading {smali_file}: {e}")
                            
                            if vendor_name:
                                inferred_profile = self._infer_vendor_licensing_profile(binary_code, vendor_name)
                            else:
                                vendor_name = binary_path.stem.replace('_', ' ').title()
                                inferred_profile = self._infer_vendor_licensing_profile(binary_code, vendor_name)
                        else:
                            self.logger.warning(f"APK decompilation failed: {result.stderr}")
                except FileNotFoundError:
                    self.logger.warning("apktool not found. Skipping APK decompilation.")
                except Exception as e:
                    self.logger.error(f"Error decompiling APK: {e}")
        
        # Update LICENSE_PATTERNS dynamically using inferred profile
        if inferred_profile and inferred_profile.get('key_prefixes'):
            self.logger.info("Updating license patterns with inferred prefixes...")
            for prefix in inferred_profile['key_prefixes']:
                # Add prefix-based patterns
                pattern = rf'\b{re.escape(prefix)}[A-Z0-9\-]{{8,30}}\b'
                if 'custom' not in self.LICENSE_PATTERNS:
                    self.LICENSE_PATTERNS['custom'] = []
                self.LICENSE_PATTERNS['custom'].append(pattern)
        
        # Update local flag patterns
        if inferred_profile and inferred_profile.get('local_flag_patterns'):
            self.logger.info("Updating local flag patterns...")
            for flag in inferred_profile['local_flag_patterns']:
                pattern = rf'\b{re.escape(flag)}\s*[:=]\s*(?:true|1|yes|enabled)'
                if 'flags' not in self.LICENSE_PATTERNS:
                    self.LICENSE_PATTERNS['flags'] = []
                self.LICENSE_PATTERNS['flags'].append(pattern)
        
        # Store inferred profile in results
        if not hasattr(self, 'results'):
            self.results = {}
        self.results['inferred_profile'] = inferred_profile
        
        # Run enhanced scan with updated patterns
        self.logger.info("Running enhanced scan with inferred patterns...")
        self.scan_directory()
        
        return {
            "inferred_profile": inferred_profile,
            "scan_results": self.results,
            "vendor": vendor_name
        }

    def generate_blueprint(self):
        """Generate a blueprint of the directory structure and file hashes."""
        self.logger.info("Generating application blueprint...")
        blueprint = {}
        for root, _, files in os.walk(self.target_path_obj):
            rel_path = Path(root).relative_to(self.target_path_obj)
            current_level = blueprint
            if str(rel_path) != '.':
                for part in rel_path.parts:
                    current_level = current_level.setdefault(part, {})
            
            for file in files:
                file_path = Path(root) / file
                try:
                    hasher = hashlib.sha256()
                    with open(file_path, 'rb') as f:
                        while chunk := f.read(8192):
                            hasher.update(chunk)
                    current_level[file] = f"sha256:{hasher.hexdigest()}" # nosec
                except (IOError, OSError):
                    current_level[file] = "error:could_not_read"
        self.results["blueprint"] = blueprint

    def save_json_report(self):
        """Save the full analysis results to a JSON file."""
        json_path = self.output_dir / "blueprint.json"
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(self.results, f, indent=2)

    def generate_html_report(self):
        """Generate an HTML report from the analysis results."""
        self.logger.info("Generating HTML report...")
        html_content = """<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Application Analysis Report</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: #333; }}
                h1, h2 {{ color: #333; border-bottom: 2px solid #667eea; padding-bottom: 10px; }}
                .container {{ background: #fff; padding: 30px; border-radius: 10px; box-shadow: 0 10px 40px rgba(0,0,0,0.2); max-width: 1400px; margin: 0 auto; }}
                .section {{ margin-bottom: 30px; padding: 20px; background: #f9f9f9; border-radius: 8px; }}
                .status-badge {{ padding: 4px 12px; border-radius: 12px; font-size: 12px; font-weight: bold; }}
                .success {{ background: #4CAF50; color: white; }}
                .warning {{ background: #FF9800; color: white; }}
                .info {{ background: #2196F3; color: white; }}
                table {{ width: 100%; border-collapse: collapse; margin-top: 15px; }}
                th, td {{ padding: 12px; text-align: left; border-bottom: 1px solid #ddd; }}
                th {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; }}
                tr:hover {{ background-color: #f5f5f5; }}
                pre {{ background-color: #2d2d2d; color: #f8f8f2; padding: 15px; border-radius: 5px; white-space: pre-wrap; word-wrap: break-word; font-size: 12px; }}
                a {{ color: #667eea; text-decoration: none; }}
                a:hover {{ text-decoration: underline; }}
                .ai-insight {{ background: #e3f2fd; padding: 15px; border-left: 4px solid #2196F3; margin: 10px 0; }}
                .copied-license {{ background: #e8f5e9; padding: 10px; border-radius: 5px; margin: 5px 0; }}
                .connection-status {{ display: inline-block; padding: 5px 15px; border-radius: 20px; margin: 10px 0; }}
                .online {{ background: #4CAF50; color: white; }}
                .offline {{ background: #f44336; color: white; }}
                .error-item {{ background: #ffcdd2; padding: 10px; border-left: 4px solid #f44336; margin: 5px 0; }}
            </style>
        </head><body>
            <div class="container">
                <h1>Application Analysis Report</h1>
                <div class="section">
                    <h2>Scan Information</h2>
                    <p><strong>Target:</strong> {target}</p>
                    <p><strong>Timestamp:</strong> {timestamp}</p>
                    <p><strong>Ollama AI:</strong> <span class="connection-status {ollama_status_class}">{ollama_status}</span></p>
                    <p><strong>Online Access:</strong> <span class="connection-status {online_status_class}">{online_status}</span></p>
                </div>
                <div class="section"><h2>Errors</h2>{errors_section}</div>
                <div class="section"><h2>Copied Licenses</h2>{copied_licenses_section}</div>
                <div class="section"><h2>AI Insights</h2>{ai_insights_section}</div>
                <div class="section"><h2>Online License Searches</h2>{online_searches_table}</div>
                <div class="section"><h2>License Information</h2>{license_table}</div>
                <div class="section"><h2>Certificate Information</h2>{certificate_table}</div>
                <div class="section"><h2>Application Blueprint</h2><pre>{blueprint}</pre></div>
            </div>
        </body></html>"""

        license_table = "<p>No license information found.</p>"
        if self.results["licenses"]:
            license_rows = "".join(f"<tr><td>{l.get('file')}</td><td>{l.get('type')}</td><td>{l.get('key_found') or l.get('content_excerpt', 'N/A')}</td></tr>" for l in self.results["licenses"])
            license_table = f"<table><tr><th>File</th><th>Type</th><th>Details</th></tr>{license_rows}</table>"

        certificate_table = "<p>No certificate files found.</p>"
        if self.results["certificates"]:
            cert_rows = "".join(f"<tr><td>{c.get('file')}</td></tr>" for c in self.results["certificates"])
            certificate_table = f"<table><tr><th>Certificate File</th></tr>{cert_rows}</table>"

        online_searches_table = "<p>No online searches performed.</p>"
        if self.results["online_searches"]:
            search_rows = "".join(f"<tr><td>{s.get('dependency')}</td><td><a href='{s.get('search_url')}' target='_blank'>Search Link</a></td></tr>" for s in self.results["online_searches"])
            online_searches_table = f"<table><tr><th>Dependency</th><th>Search</th></tr>{search_rows}</table>"

        # AI Insights Section
        ai_insights_section = "<p>No AI insights available.</p>"
        if self.results["ai_insights"]:
            ai_items = []
            for insight in self.results["ai_insights"]:
                source_info = ""
                if "source_url" in insight:
                    source_info = f'<strong>Source URL:</strong> <a href="{insight["source_url"]}" target="_blank">{insight["source_url"]}</a><br>'
                elif "source_file" in insight:
                    source_info = f'<strong>Source File:</strong> {insight.get("source_file", "")}<br>'
                
                ai_items.append(f'''<div class="ai-insight">
                    {source_info}
                    <strong>Content Snippet:</strong> {insight.get("license_text", "")[:100]}...<br>
                    <strong>Analysis:</strong> {insight.get("analysis", "")}
                </div>''')
            ai_insights_section = "".join(ai_items)
        elif self.ollama_available:
            ai_insights_section = "<p class='info'>Ollama AI is available but no analysis was performed.</p>"
        else:
            ai_insights_section = "<p class='warning'>Ollama AI not available. Install Ollama to enable AI-powered license analysis.</p>"
        
        # Copied Licenses Section
        copied_licenses_section = "<p>No licenses were copied.</p>"
        if self.results["copied_licenses"]:
            copied_items = "".join([f'<div class="copied-license"><strong>File:</strong> {copy.get("source")}<br><strong>Copied to:</strong> {copy.get("destination")}<br><strong>Size:</strong> {copy.get("size", 0)} bytes</div>' for copy in self.results["copied_licenses"] if copy.get("success")])
            copied_licenses_section = copied_items

        # Errors Section
        errors_section = "<p>No errors encountered.</p>"
        if self.results.get("errors"):
            error_items = "".join([f'<div class="error-item">{error}</div>' for error in self.results["errors"]])
            errors_section = error_items

        blueprint_str = "<p>Blueprint not generated.</p>"
        if self.results["blueprint"]:
            blueprint_str = json.dumps(self.results["blueprint"], indent=2)

        report_html = html_content.format(
            target=self.results["scan_info"]["target"], 
            timestamp=self.results["scan_info"]["timestamp"],
            license_table=license_table, 
            certificate_table=certificate_table,
            online_searches_table=online_searches_table, 
            blueprint=blueprint_str,
            ai_insights_section=ai_insights_section,
            copied_licenses_section=copied_licenses_section,
            errors_section=errors_section,
            ollama_status="Available" if self.ollama_available else "Not Available",
            ollama_status_class="online" if self.ollama_available else "offline",
            online_status="Available" if self.online_available else "Not Available",
            online_status_class="online" if self.online_available else "offline"
        )

        report_path = self.output_dir / "analysis_report.html"
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(report_html)

def main():
    """Main function to run the analyzer."""
    import argparse
    parser = argparse.ArgumentParser(
        description="Universal App Analyzer. Scans local applications, drives, or URLs for licenses, certificates, and dependencies. Generates a blueprint and performs online searches.",
        epilog="Examples:\n  python universal_app_analyzer.py C:\\Users\\user\\my_project\n  python universal_app_analyzer.py http://example.com\n  python universal_app_analyzer.py C:\\downloads\\warp.exe (will search drives for installed app)",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("target", help="The local directory path, executable file, or URL to analyze. For .exe files, will search C: and D: drives for the installed application.")
    parser.add_argument("-o", "--output", default="analysis_report", help="Output directory for the report.")
    parser.add_argument("--license-blueprint", action="store_true", help="Perform local license/certificate scan and generate an application blueprint.")
    parser.add_argument("--ai-search", action="store_true", help="Perform an online search for dependency licenses.")
    parser.add_argument("--model", default="llama3", help="Ollama model to use for AI analysis (default: llama3). Run 'ollama list' to see available models.")
    parser.add_argument("--no-copy", action="store_true", help="Skip copying license files.")
    parser.add_argument("--deep", action="store_true", help="Enable deep scanning of all file types.")
    parser.add_argument("--proxy-list", help="Path to a file containing a list of proxies (one per line).")
    parser.add_argument("--drives", nargs="+", default=['C:', 'D:'], help="Drives to search when analyzing executables (default: C: D:). Example: --drives C: D: E:")
    
    args = parser.parse_args()

    analyzer = UniversalAppAnalyzer(args.target, args.output, args)
    analyzer.analyze()

if __name__ == "__main__":
    main()
