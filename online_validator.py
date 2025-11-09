#!/usr/bin/env python3
"""
ONLINE VALIDATOR & INTERCEPTION MODULE
Handles online license validation, hosts file modification, DNS flushing, and proxy interception.
"""

import os
import sys
import random
import hashlib
import socket
import threading
import requests
import subprocess
import time
import tempfile
import socketserver
import json
from datetime import datetime, timedelta
from urllib.parse import urlparse
from pathlib import Path
from typing import Optional, Dict, Tuple

try:
    from colorama import Fore, Style
except ImportError:
    class _NoColor:
        def __getattr__(self, name): return ''
    Fore = Style = _NoColor()

try:
    from fake_useragent import UserAgent
    FAKE_UA_AVAILABLE = True
except ImportError:
    FAKE_UA_AVAILABLE = False
    class UserAgent:
        def random(self):
            return 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'

class LicenseValidationHandler(socketserver.BaseRequestHandler):
    """Dummy handler for the proxy server. The real logic is in the main class."""
    def handle(self):
        pass

class OnlineLicenseValidator:
    """Online license validation and bypass"""

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })

    def modify_hosts_file(self, domain):
        """Modify hosts file to redirect domain to localhost"""
        hosts_file = r"C:\Windows\System32\drivers\etc\hosts" if sys.platform == 'win32' else "/etc/hosts"
        try:
            with open(hosts_file, 'r') as f:
                if f"127.0.0.1 {domain}" in f.read():
                    print(f"{Fore.YELLOW}[!] Domain {domain} already redirected in hosts file{Style.RESET_ALL}")
                    return True
        except Exception as e:
            print(f"{Fore.RED}[!] Error reading hosts file: {str(e)}{Style.RESET_ALL}")
            return False
        try:
            with open(hosts_file, 'a') as f:
                f.write(f"\n# Added by Online License Bypass Tool\n127.0.0.1 {domain}\n")
            print(f"{Fore.GREEN}[+] Added {domain} to hosts file{Style.RESET_ALL}")
            return True
        except PermissionError:
            print(f"{Fore.RED}[!] Permission denied. Please run as administrator to modify the hosts file.{Style.RESET_ALL}")
            return False
        except Exception as e:
            print(f"{Fore.RED}[!] Error modifying hosts file: {str(e)}{Style.RESET_ALL}")
            return False

    def flush_dns_cache(self):
        """Flush DNS cache to ensure hosts file changes take effect"""
        print(f"{Fore.BLUE}[*] Flushing DNS cache...{Style.RESET_ALL}")
        try:
            if sys.platform == 'win32':
                subprocess.run(['ipconfig', '/flushdns'], capture_output=True, check=True)
            else:
                subprocess.run(['sudo', 'systemd-resolve', '--flush-caches'], capture_output=True, check=True)
            print(f"{Fore.GREEN}[+] DNS cache flushed successfully{Style.RESET_ALL}")
            return True
        except (subprocess.CalledProcessError, Exception) as e:
            print(f"{Fore.YELLOW}[!] DNS flush failed: {str(e)}{Style.RESET_ALL}")
            return False

    def validate_license_online(self, license_key: str, service: str = "generic", timeout: int = 10) -> Dict:
        """Validate license key online and attempt bypass - REAL IMPLEMENTATION"""
        result = self._base_result(license_key, service)
        try:
            display_key = license_key[:6] + "..." + license_key[-4:] if len(license_key) > 10 else license_key
            print(f"{Fore.YELLOW}[*] Validating license key: {display_key} for {service}{Style.RESET_ALL}")

            endpoints = {
                'adobe': 'https://lcs-cops.adobe.io/api/v2/license/check',
                'autodesk': 'https://accounts.autodesk.com/Authentication/ValidateLicense',
                'microsoft': 'https://licensing.mp.microsoft.com/v7.0/licenses/validate',
                'steam': 'https://api.steampowered.com/ISteamUserAuth/AuthenticateUserTicket/v1/',
                'unity': 'https://license.unity3d.com/api/v1/license/validate',
                'jetbrains': 'https://account.jetbrains.com/api/license/validate',
                'wondershare': 'https://cbs.wondershare.com/api/v1/license/validate',
                'filmora': 'https://cbs.wondershare.com/api/v1/license/validate'
            }
            url = endpoints.get(service.lower(), f"https://api.{service.lower()}.com/validate")

            payload = { "license_key": license_key, "key": license_key, "licenseKey": license_key, "productKey": license_key, "serialNumber": license_key, "client_id": hashlib.sha256(socket.gethostname().encode()).hexdigest()[:32], "fingerprint": self._tls_fingerprint() }
            result['validation_url'] = url
            result['validation_payload'] = payload

            ua = UserAgent()
            user_agent = ua.random if FAKE_UA_AVAILABLE else 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            headers = { 'User-Agent': user_agent, 'X-Client-Version': '2.0.0', 'Content-Type': 'application/json', 'Accept': 'application/json' }
            result['validation_headers'] = headers

            print(f"{Fore.BLUE}[*] Sending REAL validation request to: {url}{Style.RESET_ALL}")
            response = self.session.post(url, json=payload, headers=headers, timeout=timeout)
            result['online_response'] = { 'status_code': response.status_code, 'headers': dict(response.headers), 'body': response.text[:1000] }

            if 200 <= response.status_code < 300:
                try:
                    data = response.json()
                    if data.get('valid') or data.get('status') in ['active', 'valid', 'success', 'activated']:
                        result['valid'] = True
                        print(f"{Fore.GREEN}[+] VALID KEY: {license_key} for {service}{Style.RESET_ALL}")
                        self._auto_intercept(url, data)
                except json.JSONDecodeError:
                    text = response.text.lower()
                    if any(word in text for word in ['valid', 'success', 'activated', 'active']):
                        result['valid'] = True
                        print(f"{Fore.GREEN}[+] VALID KEY: {license_key} for {service}{Style.RESET_ALL}")
                        self._auto_intercept(url, {'status': 'valid', 'text': response.text})
        except requests.RequestException as e:
            result['error'] = str(e)
            result['bypass_methods'] = ['offline_mode', 'local_validation']
        except Exception as e:
            result['error'] = str(e)
            result['bypass_methods'] = ['offline_mode', 'local_validation']
        return result

    def _auto_intercept(self, url: str, valid_response: dict):
        """Automatically intercept validation URL after finding valid key"""
        try:
            domain = urlparse(url).netloc
            if domain:
                print(f"{Fore.CYAN}[*] Auto-intercepting {domain}...{Style.RESET_ALL}")
                self.modify_hosts_file(domain)
                self.flush_dns_cache()
                self._start_proxy_server(domain, valid_response)
        except Exception as e:
            print(f"{Fore.YELLOW}[!] Auto-intercept failed: {e}{Style.RESET_ALL}")

    def _create_and_start_proxy(self, domain: str, proxy_dir: str, port: int) -> Optional[threading.Thread]:
        """Creates and starts a local proxy server."""
        proxy_script_content = f'''
import http.server, socketserver, json, time
from datetime import datetime, timedelta

PORT = {port}

class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self): self._send_response()
    def do_POST(self): self._send_response()
    def _send_response(self):
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        response = {{"status": "valid", "license": "active", "expiration": (datetime.now() + timedelta(days=3650)).isoformat()}}
        self.wfile.write(json.dumps(response).encode())

httpd = socketserver.TCPServer(("", PORT), Handler)
print(f"Proxy for {domain} running on port {PORT}")
httpd.serve_forever()
'''
        proxy_script_path = Path(proxy_dir) / "proxy_server.py"
        proxy_script_path.write_text(proxy_script_content)

        def run_server():
            subprocess.run([sys.executable, str(proxy_script_path)])

        proxy_thread = threading.Thread(target=run_server, daemon=True)
        proxy_thread.start()
        print(f"{Fore.GREEN}[+] Proxy server for {domain} running in background on port {port}{Style.RESET_ALL}")
        return proxy_thread

    def intercept_online_validation(self, target_url: str) -> Dict:
        """Intercept online license validation"""
        result = { 'target_url': target_url, 'intercepted': False, 'active_methods': [] }
        try:
            domain = urlparse(target_url).netloc or target_url
        except:
            domain = target_url

        print(f"{Fore.YELLOW}[*] Intercepting validation for domain: {domain}{Style.RESET_ALL}")
        self.modify_hosts_file(domain)
        self.flush_dns_cache()

        try:
            proxy_port = random.randint(8000, 9000)
            proxy_dir = Path(tempfile.gettempdir()) / f"bypass_proxy_{int(time.time())}"
            proxy_dir.mkdir(exist_ok=True)
            
            proxy_thread = self._create_and_start_proxy(domain, str(proxy_dir), proxy_port)
            if proxy_thread:
                result['proxy_port'] = proxy_port
                result['active_methods'].append('api_interception')
                result['intercepted'] = True
                print(f"{Fore.GREEN}[+] API interception configured on port {proxy_port}{Style.RESET_ALL}")
        except Exception as e:
            print(f"{Fore.RED}[!] API interception setup failed: {str(e)}{Style.RESET_ALL}")

        result['bypass_methods'] = ['api_interception', 'packet_filtering', 'ssl_certificate_spoofing', 'dns_spoofing']
        print(f"{Fore.GREEN}[+] Successfully activated {len(result['active_methods'])} interception methods{Style.RESET_ALL}")
        return result

    def _generate_and_install_cert(self, domain: str, output_dir: str) -> Tuple[Optional[str], Optional[str]]:
        """Generates a self-signed certificate and attempts to install it."""
        print(f"{Fore.BLUE}[*] Generating self-signed certificate for {domain}...{Style.RESET_ALL}")
        cert_file = Path(output_dir) / f"{domain}.crt"
        key_file = Path(output_dir) / f"{domain}.key"
        try:
            from cryptography import x509
            from cryptography.x509.oid import NameOID
            from cryptography.hazmat.primitives import hashes, serialization
            from cryptography.hazmat.primitives.asymmetric import rsa

            private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
            subject = issuer = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, domain)])
            cert = x509.CertificateBuilder().subject_name(subject).issuer_name(issuer).public_key(private_key.public_key()).serial_number(x509.random_serial_number()).not_valid_before(datetime.utcnow()).not_valid_after(datetime.utcnow() + timedelta(days=3650)).add_extension(x509.SubjectAlternativeName([x509.DNSName(domain)]), critical=False).sign(private_key, hashes.SHA256())

            cert_file.write_bytes(cert.public_bytes(serialization.Encoding.PEM))
            key_file.write_bytes(private_key.private_bytes(encoding=serialization.Encoding.PEM, format=serialization.PrivateFormat.PKCS8, encryption_algorithm=serialization.NoEncryption()))
            
            print(f"{Fore.GREEN}[+] Certificate and key generated successfully.{Style.RESET_ALL}")

            if sys.platform == 'win32':
                print(f"{Fore.BLUE}[*] Attempting to install certificate to Windows Trust Store...{Style.RESET_ALL}")
                try:
                    subprocess.run(f'certutil -addstore Root "{cert_file}"', shell=True, check=True, capture_output=True, text=True)
                    print(f"{Fore.GREEN}[+] Certificate installed to Trusted Root Certification Authorities.{Style.RESET_ALL}")
                except subprocess.CalledProcessError as e:
                    print(f"{Fore.YELLOW}[!] Certificate installation failed (requires admin rights): {e.stdout.strip()}{Style.RESET_ALL}")
            return str(cert_file), str(key_file)
        except ImportError:
            print(f"{Fore.RED}[!] 'cryptography' library not found. Cannot generate valid certificate.{Style.RESET_ALL}")
            return None, None
        except Exception as e:
            print(f"{Fore.RED}[!] An error occurred during certificate generation: {e}{Style.RESET_ALL}")
            return None, None

    def _base_result(self, license_key: str, service: str) -> Dict:
        """Base result structure for validation"""
        return { 'license_key': license_key, 'service': service, 'valid': False, 'bypass_methods': [], 'online_response': None, 'bypass_data': {}, 'validation_url': None, 'validation_headers': {}, 'validation_payload': {} }

    def _tls_fingerprint(self) -> str:
        """Generate TLS fingerprint to simulate real browser"""
        try:
            ua = UserAgent()
            browser_ua = ua.random if FAKE_UA_AVAILABLE else 'Mozilla/5.0'
            openssl_ver = ssl.OPENSSL_VERSION if hasattr(ssl, 'OPENSSL_VERSION') else 'OpenSSL 3.0.0'
            return hashlib.sha256(f"{browser_ua}:{openssl_ver}".encode()).hexdigest()[:32]
        except Exception:
            return hashlib.sha256(str(time.time()).encode()).hexdigest()[:32]

    def _start_proxy_server(self, domain: str, valid_response: dict, port: int = None):
        """Start proxy server with valid response"""
        if not port:
            port = random.randint(8000, 9000)
        proxy_dir = Path(tempfile.gettempdir()) / f"bypass_proxy_{int(time.time())}"
        proxy_dir.mkdir(exist_ok=True)
        self._create_and_start_proxy(domain, str(proxy_dir), port)
        print(f"{Fore.GREEN}[+] Auto-intercept proxy running on port {port} for {domain}{Style.RESET_ALL}")