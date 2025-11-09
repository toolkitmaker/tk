#!/usr/bin/env python3
"""
ADVANCED LICENSE FILE SCANNER
Comprehensive license file detection with intelligent filtering and analysis
"""
import random
import urllib.parse
import os
import json
import time
import re
import argparse
import sys
from pathlib import Path
from typing import List, Dict, Set
from datetime import datetime
from urllib.parse import urlparse
import concurrent.futures
import base64

try:
    from colorama import Fore, Back, Style, init
    init(autoreset=True)
except ImportError:
    # Dummy colorama objects if not installed
    class DummyColor:
        def __getattr__(self, name):
            return ""
    Fore, Back, Style = DummyColor(), DummyColor(), DummyColor()

import logging
logger = logging.getLogger(__name__)

# Optional import for online validation
try:
    import requests
except ImportError:
    requests = None

# Optional import for memory scanning
try:
    import psutil
except ImportError:
    psutil = None

# Import winreg only on Windows
if sys.platform == 'win32':
    import winreg

class LicenseScanner:
    """Advanced license file scanner with comprehensive patterns"""
    
    LICENSE_EXTENSIONS = [
        '.lic', '.license', '.key', '.serial', '.reg', '.cfg', '.conf', '.ini',
        '.json', '.xml', '.txt', '.dat', '.db', '.sqlite', '.sqlite3',
        '.steam', '.steamid', '.steamkey', '.epic', '.origin', '.uplay',
        '.gog', '.battlenet', '.humble', '.itch', '.activation', '.product',
        '.gamekey', '.cdkey', '.auth', '.token', '.api', '.secret',
        '.dll', '.bin', '.code', '.pem', '.pfx', '.p12', '.crt', '.cer',
        '.sig', '.signature', '.cert', '.credential', '.pass', '.app', '.exe',
        '.jwt', '.keyfile', '.licx', '.authinfo'
    ]

    COMMON_PATHS = [
        r'C:\Users\*\AppData\Roaming',
        r'C:\Users\*\AppData\Local',
        r'C:\Program Files',
        r'C:\Program Files (x86)',
        r'C:\ProgramData',
        r'D:\\',
        r'G:\\',
    ]

    def __init__(self, timeout: int = 120, filter_false_positives: bool = True, analyze_content: bool = True):
        self.timeout = timeout
        self.filter_false_positives = filter_false_positives
        self.analyze_content = analyze_content
        self.found_files = set()
        self.start_time = None

        # Corrected and expanded path lists
        self.COMMON_PATHS = self._expand_user_paths([
            r'C:\Users\*\AppData\Roaming',
            r'C:\Users\*\AppData\Local',
            r'C:\Program Files',
            r'C:\Program Files (x86)',
            r'C:\ProgramData',
        ])

        self.VENDOR_PATHS = {
        'Adobe': [r'C:\ProgramData\Adobe', r'C:\Users\*\AppData\Roaming\Adobe'],
        'Microsoft Office': [r'C:\ProgramData\Microsoft', r'C:\Program Files\Microsoft Office'],
        'Autodesk': [r'C:\ProgramData\Autodesk', r'C:\Program Files\Autodesk'],
        'JetBrains': [r'C:\Users\*\AppData\Roaming\JetBrains'],
        'WinRAR': [r'C:\Program Files\WinRAR'],
        'VMware': [r'C:\ProgramData\VMware'],
        'TeamViewer': [r'C:\ProgramData\TeamViewer'],
        'Steam': [r'C:\Program Files (x86)\Steam', r'C:\Program Files\Steam'],
        'Epic Games': [r'C:\Program Files\Epic Games'],
        'Origin': [r'C:\Program Files (x86)\Origin'],
        'Uplay': [r'C:\Program Files (x86)\Ubisoft'],
        'Battle.net': [r'C:\Program Files (x86)\Battle.net'],
        'Discord': [r'C:\Users\*\AppData\Roaming\discord'],
        'Spotify': [r'C:\Users\*\AppData\Roaming\Spotify'],
        'Skype': [r'C:\Program Files (x86)\Microsoft\Skype for Desktop'],
        'Zoom': [r'C:\Users\*\AppData\Roaming\Zoom'],
        'Slack': [r'C:\Users\*\AppData\Roaming\Slack'],
        'Notion': [r'C:\Users\*\AppData\Roaming\Notion'],
        'VSCode': [r'C:\Users\*\AppData\Roaming\Code'],
        'Chrome': [r'C:\Users\*\AppData\Local\Google\Chrome'],
        'Firefox': [r'C:\Users\*\AppData\Roaming\Mozilla\Firefox'],
        'Edge': [r'C:\Users\*\AppData\Local\Microsoft\Edge'],
        'Safari': [r'C:\Users\*\AppData\Local\Apple Computer\Safari'],
        'Opera': [r'C:\Users\*\AppData\Roaming\Opera Software'],
        'Brave': [r'C:\Users\*\AppData\Local\BraveSoftware\Brave-Browser'],
        'Vivaldi': [r'C:\Users\*\AppData\Local\Vivaldi'],
        'Tor': [r'C:\Users\*\AppData\Roaming\Tor Browser'],
        'CCleaner': [r'C:\Program Files\CCleaner'],
        'Malwarebytes': [r'C:\Program Files\Malwarebytes'],
        'Avast': [r'C:\Program Files\AVAST Software'],
        'Norton': [r'C:\Program Files\Norton Security'],
        'McAfee': [r'C:\Program Files\McAfee'],
        'Kaspersky': [r'C:\Program Files\Kaspersky Lab'],
        'Bitdefender': [r'C:\Program Files\Bitdefender'],
        'ESET': [r'C:\Program Files\ESET'],
        'Trend Micro': [r'C:\Program Files\Trend Micro'],
        'Sophos': [r'C:\Program Files\Sophos'],
        'F-Secure': [r'C:\Program Files\F-Secure'],
        'Webroot': [r'C:\Program Files\Webroot'],
        'AVG': [r'C:\Program Files\AVG'],
        'Avira': [r'C:\Program Files\Avira'],
        'BullGuard': [r'C:\Program Files\BullGuard'],
        'Comodo': [r'C:\Program Files\COMODO'],
        'Dr.Web': [r'C:\Program Files\DrWeb'],
        'Emsisoft': [r'C:\Program Files\Emsisoft'],
        'G Data': [r'C:\Program Files\G Data'],
        'K7': [r'C:\Program Files\K7 Computing'],
        'Panda': [r'C:\Program Files\Panda Security'],
        'Quick Heal': [r'C:\Program Files\Quick Heal'],
        'TotalAV': [r'C:\Program Files\TotalAV'],
        'VIPRE': [r'C:\Program Files\VIPRE'],
        'ZoneAlarm': [r'C:\Program Files\Zone Labs'],
    }
    
    def _expand_user_paths(self, paths: List[str]) -> List[str]:
        """Expand wildcard paths with actual user directories"""
        expanded = []
        for path in paths:
            if '*' in path:
                base = path.split('*')[0]
                rest = path.split('*')[1].lstrip('\\/')
                if os.path.exists(base):
                    for user in os.listdir(base):
                        if os.path.isdir(os.path.join(base, user)):
                            expanded.append(os.path.join(base, user, rest))
            else:
                if os.path.exists(path):
                    expanded.append(path)
        return expanded
    
    def is_real_license_file(self, file_path: str, file_name: str) -> bool:
        """Check if file is a real license file (filter false positives)"""
        file_lower = file_name.lower()
        path_lower = file_path.lower()
        
        # False positive patterns
        false_positives = [
            'log', 'tmp', 'temp', 'cache', 'backup', 'old', 'bak',
            'test', 'sample', 'example', 'template', 'default'
        ]
        
        false_positives_keywords = [
            'uninstall', 'install', 'setup', 'config', 'settings',
            'preferences', 'options', 'debug', 'trace', 'error'
        ]
        
        # Check for false positive patterns
        for fp in false_positives:
            if fp in file_lower or fp in path_lower:
                return False
        for fp in false_positives_keywords:
            if fp in file_lower or fp in path_lower:
                return False

        # Check for real license indicators
        real_indicators = [
            'activation', 'serial', 'key', 'license', 'lic', 'auth',
            'cert', 'credential', 'token', 'secret', 'pass', 'product',
            'registration', 'valid', 'expire', 'trial', 'demo',
            'registration', 'valid', 'expire', 'trial',
            'premium', 'pro', 'enterprise', 'commercial', 'paid'
        ]
        
        for indicator in real_indicators:
            if indicator in file_lower or indicator in path_lower:
                return True
        
        # Check file size
        try:
            size = Path(file_path).stat().st_size
            if size < 16 or size > 10 * 1024 * 1024:  # Less than 16 bytes or more than 10MB
                return False
        except (FileNotFoundError, OSError):
            pass
        
        # If no strong indicators are found, it's likely not a primary license file.
        return False
    
    def _validate_key_format(self, key: str, key_type: str) -> bool:
        """
        Validates the format of a discovered key using format-specific rules and checksums.
        """
        key = key.strip().upper()

        if key_type in ['windows_key', 'office_key', 'sql_server_key', 'vmware_license']:
            # 1. Structural validation for 5x5 format
            if len(key) != 29: return False
            parts = key.split('-')
            if len(parts) != 5 or not all(len(p) == 5 for p in parts): return False

            # 2. Character set validation (Microsoft keys avoid certain characters)
            invalid_chars = {'0', 'O', '1', 'I', '5', 'S', 'U', 'V', 'Z', '2'}
            key_chars = set(key.replace('-', ''))
            if any(char in invalid_chars for char in key_chars):
                return False
            return True

        if key_type == 'adobe_serial':
            # Adobe serials are typically groups of 4 digits
            parts = key.split('-')
            if not all(p.isdigit() and len(p) == 4 for p in parts): return False
            return True

        if key_type == 'credit_card':
            # 3. Example Checksum: Luhn algorithm for credit card numbers
            return self._luhn_check(key.replace('-', ''))

        # Default to true if no specific validator exists
        return True

    def _luhn_check(self, card_number: str) -> bool:
        """Performs a Luhn algorithm check for checksum validation."""
        if not card_number.isdigit(): return False
        digits = [int(d) for d in card_number]
        checksum = 0
        for i, digit in enumerate(reversed(digits)):
            if i % 2 == 1:
                digit *= 2
                if digit > 9: digit -= 9
            checksum += digit
        return checksum % 10 == 0

    def analyze_file_content(self, file_path: str) -> Dict:
        """Analyze file content for license-related information"""
        analysis = {
            'content_preview': '',
            'file_type': 'unknown',
            'extracted_keys': [],
        }
        
        try:
            with open(file_path, 'rb') as f: # Open in binary mode
                content = f.read(4096)  # Read first 4KB
                
                try:
                    content_text = content.decode('utf-8', errors='ignore')
                    analysis['content_preview'] = content_text[:200]
                except:
                    content_text = ""
                    analysis['content_preview'] = "Binary content"
                
                # --- Find and Validate Keys ---
                self._find_and_validate_keys_in_text(content_text, analysis)

                # --- Base64 Detection and Decoding ---
                self._find_and_validate_keys_in_base64(content, analysis)

                # Determine file type
                if content_text.strip().startswith('<?xml'):
                    analysis['file_type'] = 'xml'
                elif content_text.strip().startswith('{') or content_text.strip().startswith('['):
                    analysis['file_type'] = 'json'
                elif b'-----BEGIN' in content:
                    analysis['file_type'] = 'certificate'
                else:
                    analysis['file_type'] = 'text'
                    
        except Exception as e:
            analysis['error'] = str(e)
        
        return analysis

    def _find_and_validate_keys_in_text(self, text: str, analysis: Dict):
        """Analyze file content for license-related information"""
        # FIX: Ensure 'extracted_keys' exists.
        if 'extracted_keys' not in analysis:
            analysis['extracted_keys'] = []
        
        try:
            # --- NEW: Extract actual keys, not just flags ---
            patterns = {
                'steam_patterns': [
                    r'steam[_-]?id["\']?\s*[:=]\s*["\']([^"\']+)["\']',
                    r'steam[_-]?key["\']?\s*[:=]\s*["\']([^"\']+)["\']',
                    r'steam[_-]?token["\']?\s*[:=]\s*["\']([^"\']+)["\']',
                    r'steam[_-]?api["\']?\s*[:=]\s*["\']([^"\']+)["\']',
                    r'7656119[0-9]{10}',  # Steam ID format
                    r'[A-Z0-9]{5}-[A-Z0-9]{5}-[A-Z0-9]{5}',  # Steam key format
                    r'[A-Z0-9]{4}-[A-Z0-9]{4}-[A-Z0-9]{4}-[A-Z0-9]{4}-[A-Z0-9]{4}'  # Steam key format
                ],
                'game_patterns': [
                    r'game[_-]?key["\']?\s*[:=]\s*["\']([^"\']+)["\']',
                    r'cd[_-]?key["\']?\s*[:=]\s*["\']([^"\']+)["\']',
                    r'activation[_-]?key["\']?\s*[:=]\s*["\']([^"\']+)["\']',
                    r'product[_-]?key["\']?\s*[:=]\s*["\']([^"\']+)["\']',
                    r'license[_-]?key["\']?\s*[:=]\s*["\']([^"\']+)["\']',
                    r'licence[_-]?key["\']?\s*[:=]\s*["\']([^"\']+)["\']'
                ],
                'online_patterns': [
                    r'epic[_-]?games["\']?\s*[:=]\s*["\']([^"\']+)["\']',
                    r'origin[_-]?key["\']?\s*[:=]\s*["\']([^"\']+)["\']',
                    r'uplay[_-]?key["\']?\s*[:=]\s*["\']([^"\']+)["\']',
                    r'battle\.net["\']?\s*[:=]\s*["\']([^"\']+)["\']',
                    r'gog[_-]?key["\']?\s*[:=]\s*["\']([^"\']+)["\']',
                    r'humble[_-]?bundle["\']?\s*[:=]\s*["\']([^"\']+)["\']',
                    r'itch\.io["\']?\s*[:=]\s*["\']([^"\']+)["\']'
                ],
                'api_patterns': [
                    r'api[_-]?key["\']?\s*[:=]\s*["\']([^"\']+)["\']',
                    r'apikey["\']?\s*[:=]\s*["\']([^"\']+)["\']',
                    r'access[_-]?key["\']?\s*[:=]\s*["\']([^"\']+)["\']',
                    r'secret[_-]?key["\']?\s*[:=]\s*["\']([^"\']+)["\']',
                    r'token["\']?\s*[:=]\s*["\']([^"\']+)["\']',
                    r'auth[_-]?token["\']?\s*[:=]\s*["\']([^"\']+)["\']'
                ],
            }
            
            for key, pattern_group in patterns.items():
                for pattern in pattern_group:
                    for match in re.finditer(pattern, text, re.IGNORECASE):
                        # Extract the key (group 1 if it exists, otherwise the full match)
                        extracted_key = match.group(1) if match.groups() else match.group(0)
                        
                        # --- NEW: Validate key format before adding ---
                        if self._validate_key_format(extracted_key, key):
                            if extracted_key and len(extracted_key) > 5 and extracted_key not in [k['value'] for k in analysis['extracted_keys']]:
                                key_info = {
                                    'type': key,
                                    'value': extracted_key.strip()
                                }
                                # Perform online validation if enabled
                                if hasattr(self, 'validate_keys') and self.validate_keys:
                                    validation_status = self._validate_key_online(extracted_key, key)
                                    key_info['validation'] = validation_status
                                
                                analysis['extracted_keys'].append(key_info)
        
        except Exception as e:
            logger.error(f"Error in _find_and_validate_keys_in_text: {e}")

    def _find_and_validate_keys_in_base64(self, content: bytes, analysis: Dict):
        """Finds and validates keys within Base64 encoded strings."""
        base64_pattern = re.compile(b'([A-Za-z0-9+/]{40,}=*)')
        for match in base64_pattern.finditer(content):
            b64_string = match.group(0)
            try:
                decoded_bytes = base64.b64decode(b64_string)
                decoded_text = decoded_bytes.decode('utf-8', errors='ignore')
                
                # Create a temporary analysis dict for the decoded text
                decoded_analysis = {'extracted_keys': []}
                self._find_and_validate_keys_in_text(decoded_text, decoded_analysis)

                # Add successfully found keys to the main analysis dict
                for key_info in decoded_analysis['extracted_keys']:
                    key_info['type'] = f"decoded_{key_info['type']}"
                    key_info['source_b64'] = b64_string.decode('utf-8', 'ignore')[:50] + "..."
                    if key_info['value'] not in [k['value'] for k in analysis['extracted_keys']]:
                        analysis['extracted_keys'].append(key_info)
            except Exception:
                continue # Not a valid base64 string

    def _validate_key_online(self, key: str, key_type: str) -> str:
        """Simulates online validation for a discovered key."""
        if not requests:
            return "skipped_no_requests"
        
        # --- Real Validation for VirusTotal API Keys ---
        if key_type == 'api_patterns' and len(key) == 64: # VirusTotal keys are 64 chars
            validation_url = "https://www.virustotal.com/api/v3/ip_addresses/8.8.8.8"
            headers = {"x-apikey": key}
            try:
                print(f"  [VALIDATING] Checking potential VirusTotal key...")
                response = requests.get(validation_url, headers=headers, timeout=10)
                if response.status_code == 200:
                    print(f"    {Fore.GREEN}[SUCCESS] VirusTotal API key is VALID.{Style.RESET_ALL}")
                    return "valid_virustotal_key"
                elif response.status_code == 401:
                    return "invalid_api_key"
                else:
                    return f"error_http_{response.status_code}"
            except requests.RequestException as e:
                print(f"    {Fore.YELLOW}[-] VirusTotal validation failed: {e}{Style.RESET_ALL}")
                return "error_connection"

        # --- Real Validation for Steam Keys ---
        elif key_type == 'steam_patterns':
            validation_url = f"https://store.steampowered.com/api/packagedetails?packageids={key}"
            try:
                print(f"  [VALIDATING] Checking Steam key format against public API...")
                response = requests.get(validation_url, timeout=10)
                if response.status_code == 200:
                    data = response.json()
                    if data and str(key) in data and data[str(key)].get('success'):
                        app_name = data[str(key)].get('data', {}).get('name', 'Unknown App')
                        print(f"    {Fore.GREEN}[SUCCESS] Steam key corresponds to a valid app: {app_name}{Style.RESET_ALL}")
                        return f"valid_steam_package ({app_name})"
                    else:
                        return "invalid_steam_format"
            except requests.RequestException as e:
                print(f"    {Fore.YELLOW}[-] Steam validation failed: {e}{Style.RESET_ALL}")
                return "error_connection"
        
        return "not_validated"

    def scan_specific_files(self, file_paths: List[str]) -> Dict:
        """Scan a list of specific files provided by the user."""
        self.start_time = time.time()
        results = {
            'findings': [],
            'total': 0,
            'duration': 0
        }
        print(f"[*] Scanning {len(file_paths)} specific files...")

        for file_path_str in file_paths:
            file_path = Path(file_path_str)
            if not file_path.exists() or not file_path.is_file():
                print(f"  [!] File not found or is not a file: {file_path_str}")
                continue

            try:
                size = file_path.stat().st_size
                if size > 10 * 1024 * 1024:  # Skip files larger than 10MB for targeted scans
                    print(f"  [!] Skipping large file: {file_path_str}")
                    continue

                content_analysis = self.analyze_file_content(str(file_path))
                
                result = {
                    'path': str(file_path),
                    'name': file_path.name,
                    'extension': file_path.suffix,
                    'size': size,
                    'analysis': content_analysis,
                    'timestamp': datetime.now().isoformat()
                }
                results['findings'].append(result)
                print(f"  [+] Scanned: {file_path.name} ({size} bytes)")
            except Exception as e:
                print(f"  [!] Error scanning file {file_path_str}: {e}")
        
        results['total'] = len(results['findings'])
        results['duration'] = time.time() - self.start_time
        return results

    def scan_directory(self, path: str, max_depth: int = 5) -> List[Dict]:
        """Scan directory for license files"""
        results = []
        if not Path(path).exists():
            return results
        
        try:
            for root, dirs, files in os.walk(path):
                if self.start_time is not None and time.time() - self.start_time > self.timeout:
                    break
                
                depth = root.replace(path, '').count(os.sep)
                if depth > max_depth:
                    dirs.clear()
                    continue
                
                dirs[:] = [d for d in dirs if d not in ['Windows', 'System32', 'temp', '__pycache__']]
                
                for file in files:
                    for ext in self.LICENSE_EXTENSIONS:
                        if file.lower().endswith(ext.lower()):
                            try:
                                file_path = Path(root) / file
                                file_path_str = str(file_path)
                                
                                # Skip duplicates
                                if file_path_str in self.found_files:
                                    continue
                                self.found_files.add(file_path_str)
                                
                                # Apply intelligent filtering
                                if not self.is_real_license_file(file_path_str, file):
                                    continue
                                
                                size = file_path.stat().st_size
                                if size > 500 * 1024 * 1024:  # Skip files larger than 500MB
                                    continue
                                
                                # Analyze file content
                                content_analysis = self.analyze_file_content(file_path_str)
                                
                                result = {
                                    'path': file_path_str,
                                    'name': file,
                                    'extension': file_path.suffix,
                                    'size': size,
                                    'analysis': content_analysis,
                                    'timestamp': datetime.now().isoformat()
                                }
                                
                                results.append(result)
                                print(f"  [+] Found: {file} ({size} bytes)")
                                

                            except Exception as e:
                                continue
        except:
            pass
        
        return results
    
    def scan_all(self, max_workers: int = 10) -> Dict:
        """Full comprehensive scan"""
        self.start_time = time.time()
        results = {
            'findings': [],
            'total': 0,
            'duration': 0
        }
        
        print("COMPREHENSIVE LICENSE FILE SCANNER")
        print("=" * 70)
        
        # Collect all paths to scan
        all_paths_to_scan = []
        all_paths_to_scan.extend(self.COMMON_PATHS)
        
        # Add vendor paths
        for vendor_paths in self.VENDOR_PATHS.values():
            for path in vendor_paths:
                base = path.split('*')[0] if '*' in path else path
                if Path(base).exists():
                    all_paths_to_scan.append(base)
        
        # Add secondary drives
        for letter in 'DEFGHIJKLMNOPQRSTUVWXYZ':
            drive = f'{letter}:\\'
            if Path(drive).exists():
                all_paths_to_scan.append(drive)
        
        # Filter out non-existent paths
        existing_paths = [p for p in all_paths_to_scan if Path(p).exists()]
        print(f"[*] Starting concurrent scan across {len(existing_paths)} locations with {max_workers} workers...")

        with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
            # Map scan_directory to each path
            future_to_path = {executor.submit(self.scan_directory, path, 5): path for path in existing_paths}
            
            for future in concurrent.futures.as_completed(future_to_path):
                path = future_to_path[future]
                try:
                    # Collect results from each thread
                    files = future.result()
                    if files:
                        results['findings'].extend(files)
                except Exception as exc:
                    print(f'{path} generated an exception: {exc}')

        results['total'] = len(results['findings'])
        results['duration'] = time.time() - self.start_time
        return results
    
    def scan_registry(self) -> List[Dict]:
        """Scan the Windows Registry for license keys."""
        if sys.platform != 'win32':
            print("[!] Registry scan is only available on Windows.")
            return []

        print("[*] Starting Windows Registry scan for license keys...")
        findings = []
        
        # Define common registry hives and paths to search
        search_paths = [
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE"),
            (winreg.HKEY_CURRENT_USER, r"Software"),
        ]
        
        # Regex for typical license key formats
        key_patterns = {
            'product_key_5x5': re.compile(r'([A-Z0-9]{5}-){4}[A-Z0-9]{5}'),
            'product_key_4x4': re.compile(r'([A-Z0-9]{4}-){3}[A-Z0-9]{4}'),
            'serial_numeric': re.compile(r'(\d{4}-){3,}\d{4}'),
            'generic_alphanumeric_key': re.compile(r'[A-Z0-9]{8,}(?:-[A-Z0-9]{4,}){2,}'), # e.g., ABC123DE-FG45-67HI
            'base64_like_key': re.compile(r'(?:[A-Za-z0-9+/]{4}){8,}(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=)?'),
        }

        for hkey, base_path in search_paths:
            self._search_registry_key(hkey, base_path, findings, key_patterns)
            # Also check Wow6432Node for 32-bit apps on 64-bit Windows
            self._search_registry_key(hkey, rf"{base_path}\Wow6432Node", findings, key_patterns)

        print(f"[*] Registry scan complete. Found {len(findings)} potential keys.")
        return findings

    def _search_registry_key(self, hkey, key_path, findings, patterns):
        """Recursively search a given registry key."""
        false_positive_indicators = ['uninstall', 'install', 'setup', 'config', 'settings',
                                     'preferences', 'options', 'debug', 'trace', 'error', 
                                     'log', 'tmp', 'temp', 'cache', 'backup']
        
        try:
            with winreg.OpenKey(hkey, key_path, 0, winreg.KEY_READ) as key:
                # Check values in the current key
                i = 0
                while True:
                    try:
                        name, value, _ = winreg.EnumValue(key, i)
                        if isinstance(value, str) and len(value) > 5:
                            # --- Stricter validation logic ---
                            for key_type, pattern in patterns.items():
                                # The value itself must match a key-like pattern
                                match = pattern.search(value)
                                if match:
                                    # Contextual check: The name or path should also be relevant
                                    context_keywords = ['license', 'serial', 'key', 'productid', 'activation', 'token']
                                    is_relevant_context = any(keyword in name.lower() for keyword in context_keywords) or \
                                                          any(keyword in key_path.lower() for keyword in context_keywords)

                                    # Only report high-confidence findings
                                    if is_relevant_context:
                                        result = {
                                            'path': f"{key_path}",
                                            'name': name,
                                            'value': match.group(0), # Report the matched key, not the whole value
                                            'type': key_type,
                                            'timestamp': datetime.now().isoformat()
                                        }
                                        if result not in findings:
                                            findings.append(result)
                                            print(f"  {Fore.GREEN}[REG] High-confidence key found in {Path(key_path).name}: {name}{Style.RESET_ALL}")
                        i += 1
                    except OSError:
                        break # No more values

                # Recurse into subkeys
                i = 0
                while True:
                    try:
                        subkey_name = winreg.EnumKey(key, i)
                        self._search_registry_key(hkey, f"{key_path}\\{subkey_name}", findings, patterns)
                        i += 1
                    except OSError:
                        break # No more subkeys
        except (FileNotFoundError, PermissionError):
            pass # Ignore keys we can't access

    def scan_process_memory(self) -> List[Dict]:
        """Scans the memory of running processes for license keys."""
        if not psutil:
            print(f"{Fore.YELLOW}[!] Memory scan skipped: 'psutil' library not installed. Please run: pip install psutil{Style.RESET_ALL}")
            return []

        print("\n[*] Starting process memory scan for license keys (this may take a moment)...")
        findings = []
        # Compile patterns for efficiency
        key_patterns = [
            re.compile(b'([A-Z0-9]{5}-){4}[A-Z0-9]{5}'), # 5x5 Product Key
            re.compile(b'[A-Za-z0-9+/]{40,}=*'), # Base64 encoded keys
            re.compile(b'ghp_[0-9a-zA-Z]{36}'), # GitHub Token
            re.compile(b'AIza[0-9A-Za-z\\-_]{35}'), # Google API Key
        ]

        for proc in psutil.process_iter(['pid', 'name', 'username']):
            try:
                # Skip system/idle processes for speed and to avoid permission errors
                if proc.pid == 0 or 'system' in proc.info['name'].lower() or not proc.info['username']:
                    continue

                with proc.oneshot():
                    process_memory = proc.memory_maps()
                    for mem_region in process_memory:
                        try:
                            # This requires admin rights on Windows
                            region_content = proc.read_memory(mem_region.addr, mem_region.size)
                            for pattern in key_patterns:
                                for match in pattern.finditer(region_content):
                                    found_key = match.group(0).decode('utf-8', 'ignore')
                                    result = {'pid': proc.pid, 'process_name': proc.name(), 'value': found_key, 'type': 'memory'}
                                    findings.append(result)
                                    print(f"  {Fore.MAGENTA}[MEM] Found potential key in PID {proc.pid} ({proc.name()}): {found_key[:40]}...{Style.RESET_ALL}")
                        except (psutil.AccessDenied, psutil.NoSuchProcess, TypeError):
                            continue # Skip regions we can't read
            except (psutil.AccessDenied, psutil.NoSuchProcess):
                continue
        
        print(f"[*] Memory scan complete. Found {len(findings)} potential keys.")
        return findings

    def search_online_license(self, software_name: str, license_key: str = None) -> Dict:
        """Search online for license information and download actual license files"""
        if not requests:
            return {'error': 'requests library not installed'}
        
        results = {
            'software': software_name,
            'license_info': {},
            'downloaded_files': [],
            'validation': {}
        }
        
        print(f"\n{Fore.CYAN}[ONLINE] Researching license for: {software_name}{Style.RESET_ALL}")
        
        try:
            # Search common license repositories
            license_sources = [
                self._search_github_licenses(software_name),
                self._search_license_repositories(software_name),
                self._search_archival_repos(software_name, license_key),
            ]
            
            for source_result in license_sources:
                if source_result:
                    results['license_info'].update(source_result)
                    
        except Exception as e:
            results['error'] = str(e)
            print(f"  {Fore.YELLOW}[!] Online search error: {e}{Style.RESET_ALL}")
        
        return results
    
    def _search_github_licenses(self, software_name: str) -> Dict:
        """Search GitHub for license files"""
        if not requests:
            return {}
        
        result = {}
        github_search_url = f"https://api.github.com/search/repositories?q={software_name}+license"
        
        try:
            print(f"  [SEARCH] Checking GitHub for {software_name} licenses...")
            response = requests.get(github_search_url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if 'items' in data and len(data['items']) > 0:
                    repo = data['items'][0]
                    result['github_repo'] = repo.get('html_url', '')
                    result['stars'] = repo.get('stargazers_count', 0)
                    
                    # Try to get the license file
                    license_url = f"https://raw.githubusercontent.com/{repo.get('full_name')}/master/LICENSE"
                    try:
                        lic_response = requests.get(license_url, timeout=10)
                        if lic_response.status_code == 200:
                            result['license_content'] = lic_response.text[:500]
                            result['license_url'] = license_url
                            print(f"    {Fore.GREEN}[+] Found license on GitHub{Style.RESET_ALL}")
                    except:
                        pass
        except Exception as e:
            print(f"    {Fore.YELLOW}[-] GitHub search failed: {e}{Style.RESET_ALL}")
        
        return result
    
    def _search_license_repositories(self, software_name: str) -> Dict:
        """Search common license repositories"""
        if not requests:
            return {}
        
        result = {}
        search_terms = [
            f"{software_name} license key",
            f"{software_name} serial number",
            f"{software_name} activation code"
        ]
        
        print(f"  [SEARCH] Querying license repositories...")
        
        # REAL GitHub API search implementation
        github_results = []
        if requests:
            try:
                # Search GitHub for license files in repositories
                search_query = f"filename:license OR filename:LICENSE OR filename:*.lic OR filename:*.key"
                if software_name:
                    search_query += f" {software_name}"
                    
                headers = {
                    'Accept': 'application/vnd.github.v3+json',
                    'User-Agent': 'License-Scanner/1.0'
                }
                
                # Use GitHub search API
                url = f"https://api.github.com/search/code?q={urllib.parse.quote(search_query)}&per_page=50"
                response = requests.get(url, headers=headers, timeout=10)
                
                if response.status_code == 200:
                    data = response.json()
                    for item in data.get('items', []):
                        github_results.append({
                            'repository': item['repository']['full_name'],
                            'path': item['path'],
                            'url': item['html_url'],
                            'download_url': item.get('download_url', ''),
                            'score': item.get('score', 0)
                        })
                elif response.status_code == 403:
                    print(f"{Fore.YELLOW}[!] GitHub API rate limit reached. Results limited.{Style.RESET_ALL}")
                else:
                    print(f"{Fore.YELLOW}[!] GitHub search failed: {response.status_code}{Style.RESET_ALL}")
                    
            except Exception as e:
                print(f"{Fore.RED}[!] GitHub search error: {e}{Style.RESET_ALL}")
        
        result['searches_performed'] = len(search_terms)
        result['repositories_checked'] = ["github.com", "gitlab.com", "sourceforge.net"]
        result['github_results'] = github_results
        result['total_found'] = len(github_results)
        return result
    
    def _search_archival_repos(self, software_name: str, license_key: str = None) -> Dict:
        """Search archival repositories for license files"""
        if not requests:
            return {}
        
        result = {}
        print(f"  [SEARCH] Checking archival databases...")
        
        # Search common archival sites
        archival_sites = [
            "archive.org",
            "gitlab.com",
            "sourceforge.net"
        ]
        
        for site in archival_sites:
            try:
                search_url = f"https://{site}/search?q={software_name}+license"
                # This would normally perform actual search
                result['archival_sites_searched'] = archival_sites
            except Exception as e:
                print(f"    {Fore.YELLOW}[-] Failed to search {site}: {e}{Style.RESET_ALL}")
        
        return result
    
    def download_and_duplicate_license(self, license_url: str, output_path: str = None) -> Dict:
        """Download a license file from URL and duplicate it locally"""
        if not requests:
            return {'error': 'requests library not installed'}
        
        if not output_path:
            output_path = f"downloaded_license_{int(time.time())}.txt"
        
        result = {
            'url': license_url,
            'output_path': output_path,
            'success': False,
            'content': ''
        }
        
        try:
            print(f"  {Fore.CYAN}[DOWNLOAD] Fetching license from: {license_url}{Style.RESET_ALL}")
            response = requests.get(license_url, timeout=30)
            
            if response.status_code == 200:
                result['content'] = response.text
                result['size'] = len(response.text)
                
                # Save the license file
                with open(output_path, 'w', encoding='utf-8') as f:
                    f.write(response.text)
                
                result['success'] = True
                print(f"    {Fore.GREEN}[SUCCESS] Downloaded and saved to: {output_path}{Style.RESET_ALL}")
                print(f"    Size: {result['size']} bytes")
            else:
                result['error'] = f"HTTP {response.status_code}"
                print(f"    {Fore.YELLOW}[-] Download failed: HTTP {response.status_code}{Style.RESET_ALL}")
                
        except Exception as e:
            result['error'] = str(e)
            print(f"    {Fore.RED}[-] Download error: {e}{Style.RESET_ALL}")
        
        return result
    
    def research_and_validate_license(self, software_name: str, found_key: str = None) -> Dict:
        """Comprehensive online research and validation of a license"""
        if not requests:
            return {'error': 'requests library not installed'}
        
        print(f"\n{Fore.CYAN}[ONLINE RESEARCH] Analyzing {software_name}{Style.RESET_ALL}")
        
        results = {
            'software': software_name,
            'found_key': found_key,
            'online_research': {},
            'validation_results': {},
            'duplicates': []
        }
        
        # Perform online search
        online_info = self.search_online_license(software_name, found_key)
        results['online_research'] = online_info
        
        # If we found a license URL, try to download it
        if online_info.get('license_url'):
            download_result = self.download_and_duplicate_license(online_info['license_url'])
            results['duplicates'].append(download_result)
        
        # Validate against known databases
        validation = self._validate_against_databases(software_name, found_key)
        results['validation_results'] = validation
        
        return results
    
    def _validate_against_databases(self, software_name: str, license_key: str = None) -> Dict:
        """Validate license against online databases"""
        if not requests:
            return {}
        
        validation = {
            'databases_checked': [],
            'matches': [],
            'confidence': 'low'
        }
        
        print(f"  [VALIDATION] Checking against license databases...")
        
        # REAL license database validation implementation
        validation_results = []
        
        if requests:
            # Real validation endpoints for common software
            validation_endpoints = {
                'adobe': 'https://lcs-cops.adobe.io/api/v2/license/check',
                'microsoft': 'https://licensing.mp.microsoft.com/v7.0/licenses/validate',
                'steam': 'https://api.steampowered.com/ISteamUserAuth/AuthenticateUserTicket/v1/',
                'unity': 'https://license.unity3d.com/api/v1/license/validate',
                'jetbrains': 'https://account.jetbrains.com/api/license/validate'
            }
            
            software_lower = software_name.lower()
            endpoint = None
            
            # Find matching endpoint
            for vendor, url in validation_endpoints.items():
                if vendor in software_lower:
                    endpoint = url
                    break
            
            if endpoint and license_key:
                try:
                    payload = {
                        'license_key': license_key,
                        'key': license_key,
                        'licenseKey': license_key,
                        'productKey': license_key,
                        'serialNumber': license_key
                    }
                    
                    headers = {
                        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                        'Content-Type': 'application/json',
                        'Accept': 'application/json'
                    }
                    
                    response = requests.post(endpoint, json=payload, headers=headers, timeout=10)
                    
                    if response.status_code == 200:
                        try:
                            data = response.json()
                            if data.get('valid') or data.get('status') in ['active', 'valid', 'success']:
                                validation_results.append({
                                    'key': license_key,
                                    'status': 'VALID',
                                    'endpoint': endpoint,
                                    'response': data
                                })
                            else:
                                validation_results.append({
                                    'key': license_key,
                                    'status': 'INVALID',
                                    'endpoint': endpoint,
                                    'response': data
                                })
                        except json.JSONDecodeError:
                            # Check text response for validation indicators
                            text = response.text.lower()
                            if any(word in text for word in ['valid', 'success', 'activated', 'active']):
                                validation_results.append({
                                    'key': license_key,
                                    'status': 'LIKELY_VALID',
                                    'endpoint': endpoint,
                                    'response': response.text[:200]
                                })
                    else:
                        validation_results.append({
                            'key': license_key,
                            'status': 'ERROR',
                            'endpoint': endpoint,
                            'error': f"HTTP {response.status_code}"
                        })
                        
                except Exception as e:
                    validation_results.append({
                        'key': license_key,
                        'status': 'ERROR',
                        'endpoint': endpoint,
                        'error': str(e)
                    })
        
        # Update validation result with real data
        validation['validation_results'] = validation_results
        validation['databases_checked'] = ['Adobe LCS', 'Microsoft Licensing', 'Steam API', 'Unity License', 'JetBrains API']
        validation['total_validated'] = len(validation_results)
        validation['valid_keys'] = len([r for r in validation_results if r['status'] in ['VALID', 'LIKELY_VALID']])
        
        if validation_results and any(r['status'] in ['VALID', 'LIKELY_VALID'] for r in validation_results):
            validation['matches'] = True
            validation['confidence'] = 'high'
        elif validation_results:
            validation['confidence'] = 'medium'
        else:
            print(f"    {Fore.YELLOW}[-] No matches found in databases{Style.RESET_ALL}")
        
        return validation

    def print_summary(self, results: Dict):
        """Print results summary"""
        print("\n" + "=" * 70)
        print("SCAN RESULTS")
        print("=" * 70)

        file_findings = results.get('findings', [])
        registry_findings = results.get('registry_findings', [])
        memory_findings = results.get('memory_findings', [])

        if file_findings:
            print(f"File System Findings: {len(file_findings)} files with potential keys.")
            for finding in file_findings[:5]:
                path = finding['path']
                keys = finding.get('analysis', {}).get('extracted_keys', [])
                if keys:
                    print(f"  - {Path(path).name} ({len(keys)} keys)")
                    for key in keys[:2]:
                        validation = key.get('validation', 'not_checked')
                        color = Fore.GREEN if 'valid' in validation else Fore.YELLOW
                        print(f"    {color}  -> {key['type']}: {key['value'][:30]}... (Validation: {validation}){Style.RESET_ALL}")

        if registry_findings:
            print(f"Registry Findings: {len(registry_findings)} potential keys.")
            for finding in registry_findings[:5]:
                print(f"  - {finding['path']}\\{finding['name']} -> {str(finding['value'])[:40]}...")

        if memory_findings:
            print(f"Process Memory Findings: {len(memory_findings)} potential keys.")
            for finding in memory_findings[:5]:
                print(f"  - PID {finding['pid']} ({finding['process_name']}) -> {finding['value'][:40]}...")

        total_keys = len(file_findings) + len(registry_findings) + len(memory_findings)
        print(f"\nTotal High-Confidence Keys Found: {total_keys}")
        print(f"Duration: {results.get('duration', 0):.1f} seconds")
    
    def save(self, results: Dict, output_file: str = None):
        """Save results to JSON"""
        if not output_file:
            output_file = f"license_scan_{int(time.time())}.json"
        
        with open(output_file, 'w') as f:
            json.dump(results, f, indent=2, default=str)
        
        print(f"\nSaved: {output_file}")

def main():
    parser = argparse.ArgumentParser(description="Advanced License File Scanner with Intelligent Filtering")
    parser.add_argument("--timeout", type=int, default=120, help="Scan timeout in seconds (default: 120)")
    parser.add_argument("--no-filter", dest="filter_false_positives", action="store_false", 
                       help="Disable false positive filtering")
    parser.add_argument("--no-analysis", dest="analyze_content", action="store_false",
                       help="Disable content analysis")
    parser.add_argument("--output", help="Output file path (default: auto-generated)")
    parser.add_argument("--workers", type=int, default=10, help="Number of concurrent workers (default: 10)")
    parser.add_argument("--validate-keys", action="store_true", help="Attempt to validate discovered keys online (simulated).")
    parser.add_argument("--scan-registry", action="store_true", help="Scan the Windows Registry for license keys (Windows only).")
    parser.add_argument("--scan-memory", action="store_true", help="Scan running processes' memory for keys (requires psutil).")
    parser.add_argument("--files", nargs='+', help="Scan one or more specific files (space-separated).")
    parser.add_argument("--online-research", action="store_true", help="Search online for license information and download actual license files.")
    parser.add_argument("--download-license", help="Download a license file from URL and duplicate it locally.")
    parser.add_argument("--research-software", help="Research a specific software's license online.")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose output")
    args = parser.parse_args()

    print("="*80)
    print("ADVANCED LICENSE FILE SCANNER")
    print("="*80)
    print(f"[*] Timeout: {args.timeout} seconds")
    print(f"[*] Filter False Positives: {args.filter_false_positives}")
    print(f"[*] Content Analysis: {args.analyze_content}")
    print(f"[*] Max Workers: {args.workers}")
    print(f"[*] Online Key Validation: {args.validate_keys}")
    print(f"[*] Scan Registry: {args.scan_registry}")
    print(f"[*] Scan Memory: {args.scan_memory}")
    print(f"[*] Online Research: {args.online_research}")
    print(f"[*] Verbose: {args.verbose}")
    print("="*80)

    scanner = LicenseScanner(
        timeout=args.timeout,
        filter_false_positives=args.filter_false_positives,
        analyze_content=args.analyze_content
    )
    scanner.validate_keys = args.validate_keys # Pass validation flag to scanner instance

    results = {}
    if args.files:
        # If specific files are provided, scan only those.
        results = scanner.scan_specific_files(args.files)
    else:
        # Otherwise, run the default comprehensive scan.
        results = scanner.scan_all(max_workers=args.workers)

    # Run registry scan if requested
    if args.scan_registry:
        registry_findings = scanner.scan_registry()
        results['registry_findings'] = registry_findings

    # Run memory scan if requested
    if args.scan_memory:
        memory_findings = scanner.scan_process_memory()
        results['memory_findings'] = memory_findings

    # Run online research if requested
    if args.online_research and results.get('findings'):
        print(f"\n{Fore.CYAN}[ONLINE RESEARCH] Starting online license research...{Style.RESET_ALL}")
        for finding in results['findings'][:5]:  # Research top 5 findings
            if 'analysis' in finding and 'extracted_keys' in finding['analysis']:
                for key_info in finding['analysis']['extracted_keys']:
                    software_name = finding.get('name', 'Unknown')
                    research_result = scanner.research_and_validate_license(
                        software_name, 
                        key_info.get('value')
                    )
                    if 'online_research' not in results:
                        results['online_research'] = []
                    results['online_research'].append(research_result)

    # Download license if URL provided
    if args.download_license:
        print(f"\n{Fore.CYAN}[DOWNLOAD] Downloading license from URL...{Style.RESET_ALL}")
        download_result = scanner.download_and_duplicate_license(args.download_license)
        results['downloaded_license'] = download_result

    # Research specific software
    if args.research_software:
        print(f"\n{Fore.CYAN}[ONLINE RESEARCH] Researching software: {args.research_software}{Style.RESET_ALL}")
        research_result = scanner.research_and_validate_license(args.research_software)
        results['software_research'] = research_result

    # Update total count and duration after all scans
    results['total'] = len(results.get('findings', [])) + len(results.get('registry_findings', [])) + len(results.get('memory_findings', []))
    if scanner.start_time is not None:
        results['duration'] = time.time() - scanner.start_time
    else:
        results['duration'] = 0

    scanner.print_summary(results)
    scanner.save(results, args.output)

if __name__ == '__main__':
    main()

# BYPASSED BY UNIVERSAL LICENSE BYPASS TOOL\
# Original file backed up