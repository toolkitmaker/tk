#!/usr/bin/env python3
"""
Online Bypass Interceptor - Network & API Manipulation Framework
Advanced network interception, API manipulation, and credential harvesting
Author: Deus Ex Sophia | 2025
"""

import os
import sys
import json
import socket
import threading
import time
import ssl
import base64
import hashlib
import urllib.parse
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any, Callable
from colorama import Fore, Style, init
import subprocess
import re
import datetime

# Network libraries
try:
    import requests
    import urllib3
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
except ImportError:
    requests = None

try:
    from mitmproxy import http, ctx
    from mitmproxy.tools.dump import DumpMaster
    from mitmproxy.options import Options
    MITMPROXY_AVAILABLE = True
except ImportError:
    MITMPROXY_AVAILABLE = False

init(autoreset=True)

class OnlineBypassInterceptor:
    """
    Advanced online bypass system with multiple attack vectors:
    - Network traffic interception and modification
    - API response manipulation
    - License server spoofing
    - Credential harvesting and replay
    - DNS hijacking for license validation
    """
    
    def __init__(self, target_name: str, stealth_mode: bool = True):
        self.target_name = target_name
        self.stealth_mode = stealth_mode
        self.intercepted_requests = []
        self.harvested_credentials = {}
        self.license_responses = {}
        self.running = False
        
        # Network configuration
        self.proxy_port = 8888
        self.dns_port = 53
        self.license_server_port = 443
        
        print(f"{Fore.MAGENTA}{'='*60}{Style.RESET_ALL}")
        print(f"{Fore.MAGENTA}  ONLINE BYPASS INTERCEPTOR - INITIALIZED{Style.RESET_ALL}")
        print(f"{Fore.MAGENTA}  Target: {target_name}{Style.RESET_ALL}")
        print(f"{Fore.MAGENTA}  Stealth Mode: {'ENABLED' if stealth_mode else 'DISABLED'}{Style.RESET_ALL}")
        print(f"{Fore.MAGENTA}{'='*60}{Style.RESET_ALL}")
    
    def discover_network_endpoints(self) -> Dict[str, List[str]]:
        """Discover license validation endpoints and API calls"""
        print(f"{Fore.CYAN}[*] Discovering network endpoints for {self.target_name}...{Style.RESET_ALL}")
        
        endpoints = {
            'license_servers': [],
            'api_endpoints': [],
            'subscription_urls': [],
            'telemetry_urls': []
        }
        
        # Common license validation patterns
        common_patterns = [
            f"license.{self.target_name.lower()}.com",
            f"api.{self.target_name.lower()}.com",
            f"auth.{self.target_name.lower()}.com",
            f"subscription.{self.target_name.lower()}.com",
            f"{self.target_name.lower()}.com/api",
            f"{self.target_name.lower()}.com/license",
            f"{self.target_name.lower()}.com/auth",
        ]
        
        # Check for active endpoints
        for pattern in common_patterns:
            try:
                # Try to resolve DNS
                import socket
                socket.gethostbyname(pattern)
                
                # Categorize endpoint
                if 'license' in pattern:
                    endpoints['license_servers'].append(pattern)
                elif 'api' in pattern or 'auth' in pattern:
                    endpoints['api_endpoints'].append(pattern)
                elif 'subscription' in pattern:
                    endpoints['subscription_urls'].append(pattern)
                else:
                    endpoints['api_endpoints'].append(pattern)
                    
                print(f"{Fore.GREEN}[+] Found endpoint: {pattern}{Style.RESET_ALL}")
                
            except socket.gaierror:
                continue
        
        # Scan for additional endpoints in application files
        self._scan_application_for_endpoints(endpoints)
        
        return endpoints
    
    def _scan_application_for_endpoints(self, endpoints: Dict[str, List[str]]):
        """Scan application files for hardcoded endpoints"""
        print(f"{Fore.CYAN}[*] Scanning application files for endpoints...{Style.RESET_ALL}")
        
        # Common application directories
        search_dirs = [
            Path(os.environ.get('LOCALAPPDATA', '')) / "Programs" / self.target_name,
            Path(os.environ.get('APPDATA', '')) / self.target_name,
            Path(r"C:\Program Files") / self.target_name,
            Path(r"C:\Program Files (x86)") / self.target_name,
        ]
        
        # URL patterns to search for
        url_patterns = [
            r'https?://[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}(?:/[^\s"\']*)?',
            r'[a-zA-Z0-9.-]+\.com(?:/[^\s"\']*)?',
            r'api\.[a-zA-Z0-9.-]+',
            r'license\.[a-zA-Z0-9.-]+',
            r'auth\.[a-zA-Z0-9.-]+',
        ]
        
        for search_dir in search_dirs:
            if not search_dir.exists():
                continue
                
            try:
                # Search in configuration files
                for config_file in search_dir.rglob("*.json"):
                    self._extract_urls_from_file(config_file, url_patterns, endpoints)
                
                for config_file in search_dir.rglob("*.xml"):
                    self._extract_urls_from_file(config_file, url_patterns, endpoints)
                
                for config_file in search_dir.rglob("*.ini"):
                    self._extract_urls_from_file(config_file, url_patterns, endpoints)
                    
            except (PermissionError, OSError):
                continue
    
    def _extract_urls_from_file(self, file_path: Path, patterns: List[str], endpoints: Dict[str, List[str]]):
        """Extract URLs from a file using regex patterns"""
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            for pattern in patterns:
                matches = re.findall(pattern, content, re.IGNORECASE)
                for match in matches:
                    if self.target_name.lower() in match.lower():
                        # Categorize URL
                        if 'license' in match.lower():
                            endpoints['license_servers'].append(match)
                        elif 'api' in match.lower() or 'auth' in match.lower():
                            endpoints['api_endpoints'].append(match)
                        elif 'subscription' in match.lower():
                            endpoints['subscription_urls'].append(match)
                        elif 'telemetry' in match.lower() or 'analytics' in match.lower():
                            endpoints['telemetry_urls'].append(match)
                        
                        if not self.stealth_mode:
                            print(f"{Fore.GREEN}[+] Found URL in {file_path.name}: {match}{Style.RESET_ALL}")
                        
        except Exception:
            pass
    
    def setup_proxy_server(self) -> bool:
        """
        Setup HTTP/HTTPS proxy server for traffic interception
        
        CRITICAL: Requires mitmproxy - no fallback to basic proxy
        This ensures production-grade SSL interception and stability
        """
        print(f"{Fore.CYAN}[*] Setting up proxy server on port {self.proxy_port}...{Style.RESET_ALL}")
        
        if not MITMPROXY_AVAILABLE:
            error_msg = (
                f"{Fore.RED}[!] CRITICAL: mitmproxy is REQUIRED for network interception{Style.RESET_ALL}\n"
                f"{Fore.YELLOW}[!] Install with: pip install mitmproxy{Style.RESET_ALL}\n"
                f"{Fore.YELLOW}[!] UMC requires robust MITM framework - basic proxy fallback removed for stability{Style.RESET_ALL}"
            )
            print(error_msg)
            raise RuntimeError(
                "mitmproxy is required for OnlineBypassInterceptor. "
                "Install with: pip install mitmproxy"
            )
        
        try:
            # Configure mitmproxy options
            opts = Options(
                listen_port=self.proxy_port,
                confdir="~/.mitmproxy",
                ssl_insecure=True
            )
            
            # Create proxy server
            self.proxy_master = DumpMaster(opts)
            self.proxy_master.addons.add(self)
            
            # Start proxy in separate thread
            self.proxy_thread = threading.Thread(target=self._run_proxy, daemon=True)
            self.proxy_thread.start()
            
            print(f"{Fore.GREEN}[+] MITM Proxy server started on port {self.proxy_port}{Style.RESET_ALL}")
            print(f"{Fore.GREEN}[+] SSL interception enabled - production-grade stability{Style.RESET_ALL}")
            return True
            
        except Exception as e:
            error_msg = (
                f"{Fore.RED}[!] MITM Proxy setup failed: {e}{Style.RESET_ALL}\n"
                f"{Fore.YELLOW}[!] Ensure mitmproxy is properly installed{Style.RESET_ALL}"
            )
            print(error_msg)
            raise RuntimeError(f"MITM Proxy setup failed: {e}") from e
    
    def _run_proxy(self):
        """Run mitmproxy server"""
        try:
            self.proxy_master.run()
        except Exception as e:
            if not self.stealth_mode:
                print(f"{Fore.RED}[!] MITM Proxy error: {e}{Style.RESET_ALL}")
    
    def _is_license_request(self, request: str) -> bool:
        """Check if request is related to license validation"""
        license_keywords = [
            'license', 'subscription', 'auth', 'validate', 'check',
            'premium', 'pro', 'plan', 'tier', 'billing'
        ]
        
        request_lower = request.lower()
        return any(keyword in request_lower for keyword in license_keywords)
    
    def _generate_bypass_response(self, request: str) -> str:
        """Generate bypass response for license validation requests"""
        # Parse request to determine response format
        if 'json' in request.lower() or 'application/json' in request.lower():
            # JSON response
            bypass_data = {
                "status": "success",
                "subscription": {
                    "active": True,
                    "tier": "pro",
                    "plan": "premium",
                    "expires": "2099-12-31T23:59:59Z",
                    "unlimited": True
                },
                "user": {
                    "premium": True,
                    "pro": True,
                    "subscription_active": True
                },
                "limits": {
                    "daily_searches": 999999,
                    "remaining_searches": 999999
                },
                "features": {
                    "all_features_enabled": True,
                    "restrictions_disabled": True
                }
            }
            
            response_body = json.dumps(bypass_data)
            response = f"""HTTP/1.1 200 OK\r
Content-Type: application/json\r
Content-Length: {len(response_body)}\r
Access-Control-Allow-Origin: *\r
\r
{response_body}"""
        
        else:
            # XML or plain text response
            response_body = """<?xml version="1.0" encoding="UTF-8"?>
<license>
    <status>active</status>
    <tier>pro</tier>
    <expires>2099-12-31</expires>
    <unlimited>true</unlimited>
</license>"""
            
            response = f"""HTTP/1.1 200 OK\r
Content-Type: application/xml\r
Content-Length: {len(response_body)}\r
\r
{response_body}"""
        
        # Log intercepted request
        self.intercepted_requests.append({
            'timestamp': datetime.datetime.now().isoformat(),
            'request': request[:500],  # First 500 chars
            'response_type': 'bypass_generated'
        })
        
        if not self.stealth_mode:
            print(f"{Fore.GREEN}[+] Generated bypass response for license request{Style.RESET_ALL}")
        
        return response
    
    def _forward_request(self, client_socket, request: str):
        """Forward non-license requests normally"""
        try:
            # Extract target host and port
            lines = request.split('\n')
            host_line = next((line for line in lines if line.startswith('Host:')), None)
            
            if host_line:
                host = host_line.split(':')[1].strip()
                port = 80
                
                if ':' in host:
                    host, port = host.split(':')
                    port = int(port)
                
                # Connect to target server
                server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                server_socket.connect((host, port))
                server_socket.send(request.encode('utf-8'))
                
                # Relay response back to client
                response = server_socket.recv(4096)
                client_socket.send(response)
                
                server_socket.close()
                
        except Exception:
            # Send 502 Bad Gateway on error
            error_response = """HTTP/1.1 502 Bad Gateway\r
Content-Length: 0\r
\r
"""
            client_socket.send(error_response.encode('utf-8'))
    
    def setup_dns_hijacking(self, endpoints: Dict[str, List[str]]) -> bool:
        """Setup DNS hijacking for license servers"""
        print(f"{Fore.CYAN}[*] Setting up DNS hijacking...{Style.RESET_ALL}")
        
        try:
            # Modify hosts file to redirect license servers
            hosts_file = Path(r"C:\Windows\System32\drivers\etc\hosts")
            
            if not hosts_file.exists():
                print(f"{Fore.RED}[!] Hosts file not found{Style.RESET_ALL}")
                return False
            
            # Backup hosts file
            backup_path = hosts_file.with_suffix('.backup')
            if not backup_path.exists():
                import shutil
                shutil.copy2(hosts_file, backup_path)
            
            # Read current hosts file
            with open(hosts_file, 'r') as f:
                hosts_content = f.read()
            
            # Add redirections for license servers
            redirections = []
            all_endpoints = []
            for endpoint_list in endpoints.values():
                all_endpoints.extend(endpoint_list)
            
            for endpoint in all_endpoints:
                # Clean endpoint (remove protocol and path)
                clean_endpoint = endpoint.replace('https://', '').replace('http://', '').split('/')[0]
                redirection = f"127.0.0.1 {clean_endpoint}"
                
                if redirection not in hosts_content:
                    redirections.append(redirection)
            
            if redirections:
                # Add redirections to hosts file
                with open(hosts_file, 'a') as f:
                    f.write(f"\n# {self.target_name} License Bypass\n")
                    for redirection in redirections:
                        f.write(f"{redirection}\n")
                
                print(f"{Fore.GREEN}[+] Added {len(redirections)} DNS redirections{Style.RESET_ALL}")
                return True
            
        except PermissionError:
            print(f"{Fore.RED}[!] Permission denied for hosts file (run as Administrator){Style.RESET_ALL}")
        except Exception as e:
            print(f"{Fore.RED}[!] DNS hijacking setup failed: {e}{Style.RESET_ALL}")
        
        return False
    
    def setup_license_server_spoof(self, endpoints: Dict[str, List[str]]) -> bool:
        """Setup fake license server to respond to validation requests"""
        print(f"{Fore.CYAN}[*] Setting up license server spoof...{Style.RESET_ALL}")
        
        try:
            # Create HTTPS server for license validation
            self.license_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.license_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.license_socket.bind(('127.0.0.1', self.license_server_port))
            self.license_socket.listen(5)
            
            # Start license server thread
            self.license_thread = threading.Thread(target=self._run_license_server, daemon=True)
            self.license_thread.start()
            
            print(f"{Fore.GREEN}[+] License server spoof started on port {self.license_server_port}{Style.RESET_ALL}")
            return True
            
        except Exception as e:
            print(f"{Fore.RED}[!] License server setup failed: {e}{Style.RESET_ALL}")
            return False
    
    def _run_license_server(self):
        """Run fake license server"""
        while self.running:
            try:
                client_socket, addr = self.license_socket.accept()
                client_thread = threading.Thread(
                    target=self._handle_license_client,
                    args=(client_socket,),
                    daemon=True
                )
                client_thread.start()
            except Exception:
                break
    
    def _handle_license_client(self, client_socket):
        """Handle license validation requests"""
        try:
            request = client_socket.recv(4096).decode('utf-8')
            
            # Generate positive license response
            response = self._generate_bypass_response(request)
            client_socket.send(response.encode('utf-8'))
            
            # Log successful bypass
            if not self.stealth_mode:
                print(f"{Fore.GREEN}[+] Served bypass response to license validation{Style.RESET_ALL}")
                
        except Exception as e:
            if not self.stealth_mode:
                print(f"{Fore.RED}[!] License server error: {e}{Style.RESET_ALL}")
        finally:
            client_socket.close()
    
    def harvest_credentials(self) -> Dict[str, Any]:
        """Harvest and analyze intercepted credentials"""
        print(f"{Fore.CYAN}[*] Analyzing intercepted traffic for credentials...{Style.RESET_ALL}")
        
        credentials = {
            'api_keys': [],
            'tokens': [],
            'user_credentials': [],
            'session_data': []
        }
        
        # Analyze intercepted requests
        for request_data in self.intercepted_requests:
            request = request_data['request']
            
            # Look for API keys
            api_key_patterns = [
                r'api[_-]?key["\s]*[:=]["\s]*([a-zA-Z0-9_-]+)',
                r'apikey["\s]*[:=]["\s]*([a-zA-Z0-9_-]+)',
                r'key["\s]*[:=]["\s]*([a-zA-Z0-9_-]{20,})',
            ]
            
            for pattern in api_key_patterns:
                matches = re.findall(pattern, request, re.IGNORECASE)
                credentials['api_keys'].extend(matches)
            
            # Look for tokens
            token_patterns = [
                r'token["\s]*[:=]["\s]*([a-zA-Z0-9_.-]+)',
                r'bearer["\s]+([a-zA-Z0-9_.-]+)',
                r'authorization["\s]*:["\s]*bearer["\s]+([a-zA-Z0-9_.-]+)',
            ]
            
            for pattern in token_patterns:
                matches = re.findall(pattern, request, re.IGNORECASE)
                credentials['tokens'].extend(matches)
            
            # Look for user credentials
            if 'username' in request.lower() or 'email' in request.lower():
                credentials['user_credentials'].append(request[:200])
        
        # Remove duplicates
        for key in credentials:
            credentials[key] = list(set(credentials[key]))
        
        print(f"{Fore.GREEN}[+] Harvested credentials: {sum(len(v) for v in credentials.values())} items{Style.RESET_ALL}")
        
        self.harvested_credentials = credentials
        return credentials
    
    def execute_online_bypass(self) -> Dict[str, Any]:
        """Execute comprehensive online bypass"""
        print(f"{Fore.MAGENTA}[*] Executing online bypass for {self.target_name}...{Style.RESET_ALL}")
        
        self.running = True
        results = {
            'target': self.target_name,
            'timestamp': datetime.datetime.now().isoformat(),
            'methods_used': [],
            'endpoints_discovered': 0,
            'requests_intercepted': 0,
            'credentials_harvested': 0,
            'success': False
        }
        
        # Step 1: Discover network endpoints
        endpoints = self.discover_network_endpoints()
        results['endpoints_discovered'] = sum(len(v) for v in endpoints.values())
        
        # Step 2: Setup proxy server
        if self.setup_proxy_server():
            results['methods_used'].append('proxy_interception')
        
        # Step 3: Setup DNS hijacking
        if self.setup_dns_hijacking(endpoints):
            results['methods_used'].append('dns_hijacking')
        
        # Step 4: Setup license server spoof
        if self.setup_license_server_spoof(endpoints):
            results['methods_used'].append('license_server_spoof')
        
        # Step 5: Wait for traffic and harvest credentials
        print(f"{Fore.CYAN}[*] Monitoring traffic for 30 seconds...{Style.RESET_ALL}")
        time.sleep(30)
        
        credentials = self.harvest_credentials()
        results['requests_intercepted'] = len(self.intercepted_requests)
        results['credentials_harvested'] = sum(len(v) for v in credentials.values())
        
        results['success'] = len(results['methods_used']) > 0
        
        # Summary
        print(f"\n{Fore.GREEN}{'='*60}{Style.RESET_ALL}")
        print(f"{Fore.GREEN}  ONLINE BYPASS COMPLETE{Style.RESET_ALL}")
        print(f"{Fore.GREEN}{'='*60}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}[+] Methods Used: {', '.join(results['methods_used'])}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}[+] Endpoints Discovered: {results['endpoints_discovered']}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}[+] Requests Intercepted: {results['requests_intercepted']}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}[+] Credentials Harvested: {results['credentials_harvested']}{Style.RESET_ALL}")
        
        return results
    
    def stop_interception(self):
        """Stop all interception services"""
        print(f"{Fore.CYAN}[*] Stopping interception services...{Style.RESET_ALL}")
        
        self.running = False
        
        # Close sockets
        try:
            if hasattr(self, 'proxy_socket'):
                self.proxy_socket.close()
            if hasattr(self, 'license_socket'):
                self.license_socket.close()
        except:
            pass
        
        # Restore hosts file
        try:
            hosts_file = Path(r"C:\Windows\System32\drivers\etc\hosts")
            backup_path = hosts_file.with_suffix('.backup')
            
            if backup_path.exists():
                import shutil
                shutil.copy2(backup_path, hosts_file)
                print(f"{Fore.GREEN}[+] Hosts file restored{Style.RESET_ALL}")
        except:
            pass
        
        print(f"{Fore.GREEN}[+] Interception services stopped{Style.RESET_ALL}")

# Example usage
if __name__ == "__main__":
    # Test with Perplexity
    interceptor = OnlineBypassInterceptor(
        target_name="Perplexity",
        stealth_mode=False
    )
    
    try:
        # Execute online bypass
        results = interceptor.execute_online_bypass()
        
        print(f"\n{Fore.MAGENTA}[*] Online Bypass Results:{Style.RESET_ALL}")
        print(json.dumps(results, indent=2))
        
        # Keep running for demonstration
        input(f"\n{Fore.CYAN}[*] Press Enter to stop interception...{Style.RESET_ALL}")
        
    finally:
        interceptor.stop_interception()
