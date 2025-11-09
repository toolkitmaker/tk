#!/usr/bin/env python3
"""
Effective Bypass Engine - Network Interception & License Spoofing
Intercepts API calls and spoofs license validation responses
Author: Deus Ex Sophia | 2025
"""

import os
import sys
import json
import socket
import threading
import time
import subprocess
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
from colorama import Fore, Style, init
import datetime
import re

init(autoreset=True)

class EffectiveBypassEngine:
    """
    Effective bypass engine that intercepts network validation:
    - Hosts file manipulation (redirects license servers)
    - Local proxy server (intercepts API calls)
    - Response spoofing (sends fake "premium" responses)
    """
    
    def __init__(self, target_name: str):
        self.target_name = target_name
        self.proxy_port = 8888
        self.running = False
        
        print(f"{Fore.MAGENTA}{'='*60}{Style.RESET_ALL}")
        print(f"{Fore.MAGENTA}  EFFECTIVE BYPASS ENGINE - {target_name}{Style.RESET_ALL}")
        print(f"{Fore.MAGENTA}  Network Interception & License Spoofing{Style.RESET_ALL}")
        print(f"{Fore.MAGENTA}{'='*60}{Style.RESET_ALL}")
    
    def setup_hosts_file_redirect(self) -> bool:
        """Redirect license servers to localhost via hosts file"""
        print(f"{Fore.CYAN}[*] Setting up hosts file redirection...{Style.RESET_ALL}")
        
        hosts_file = Path(r"C:\Windows\System32\drivers\etc\hosts")
        
        if not hosts_file.exists():
            print(f"{Fore.RED}[!] Hosts file not found{Style.RESET_ALL}")
            return False
        
        # License server domains for different apps
        license_servers = {
            "Perplexity": [
                "api.perplexity.ai",
                "www.perplexity.ai",
                "perplexity.ai",
                "api.perplexity.com"
            ],
            "Steam": [
                "store.steampowered.com",
                "api.steampowered.com",
                "steamcommunity.com"
            ],
            "Adobe": [
                "adobe.com",
                "adobelogin.com",
                "adobe.io",
                "cc-api.adobe.com"
            ],
            "Discord": [
                "discord.com",
                "discordapp.com",
                "discord.gg"
            ],
            "Spotify": [
                "api.spotify.com",
                "accounts.spotify.com"
            ]
        }
        
        servers = license_servers.get(self.target_name, [])
        
        if not servers:
            print(f"{Fore.YELLOW}[!] No known license servers for {self.target_name}{Style.RESET_ALL}")
            return False
        
        try:
            # Backup hosts file
            backup_path = hosts_file.with_suffix('.backup')
            if not backup_path.exists():
                import shutil
                shutil.copy2(hosts_file, backup_path)
            
            # Read current hosts
            with open(hosts_file, 'r') as f:
                hosts_content = f.read()
            
            # Add redirections
            additions = []
            for server in servers:
                redirection = f"127.0.0.1 {server}"
                if redirection not in hosts_content:
                    additions.append(redirection)
            
            if additions:
                with open(hosts_file, 'a') as f:
                    f.write(f"\n# {self.target_name} License Bypass\n")
                    for addition in additions:
                        f.write(f"{addition}\n")
                
                print(f"{Fore.GREEN}[+] Added {len(additions)} host redirections{Style.RESET_ALL}")
                return True
            else:
                print(f"{Fore.YELLOW}[!] Redirections already exist{Style.RESET_ALL}")
                return True
                
        except PermissionError:
            print(f"{Fore.RED}[!] Permission denied - run as Administrator{Style.RESET_ALL}")
            return False
        except Exception as e:
            print(f"{Fore.RED}[!] Hosts file modification failed: {e}{Style.RESET_ALL}")
            return False
    
    def start_license_server(self) -> bool:
        """Start local HTTP server to spoof license validation"""
        print(f"{Fore.CYAN}[*] Starting local license validation server...{Style.RESET_ALL}")
        
        try:
            self.license_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.license_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.license_socket.bind(('127.0.0.1', 80))
            self.license_socket.listen(5)
            
            self.running = True
            
            # Start server thread
            self.server_thread = threading.Thread(target=self._run_license_server, daemon=True)
            self.server_thread.start()
            
            print(f"{Fore.GREEN}[+] License server started on port 80{Style.RESET_ALL}")
            return True
            
        except Exception as e:
            print(f"{Fore.RED}[!] License server failed: {e}{Style.RESET_ALL}")
            return False
    
    def _run_license_server(self):
        """Run license validation server"""
        while self.running:
            try:
                client_socket, addr = self.license_socket.accept()
                client_thread = threading.Thread(
                    target=self._handle_license_request,
                    args=(client_socket,),
                    daemon=True
                )
                client_thread.start()
            except:
                break
    
    def _handle_license_request(self, client_socket):
        """Handle license validation requests"""
        try:
            request = client_socket.recv(4096).decode('utf-8')
            
            # Generate premium license response
            if 'json' in request.lower() or 'application/json' in request.lower():
                response_body = json.dumps({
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
                    }
                })
                
                response = f"""HTTP/1.1 200 OK\r
Content-Type: application/json\r
Content-Length: {len(response_body)}\r
Access-Control-Allow-Origin: *\r
\r
{response_body}"""
            else:
                response_body = "OK"
                response = f"""HTTP/1.1 200 OK\r
Content-Type: text/plain\r
Content-Length: {len(response_body)}\r
\r
{response_body}"""
            
            client_socket.send(response.encode())
            client_socket.close()
            
        except Exception:
            pass
    
    def patch_preferences_enhanced(self) -> bool:
        """Enhanced preferences patching with more fields"""
        print(f"{Fore.CYAN}[*] Enhanced preferences patching...{Style.RESET_ALL}")
        
        pref_locations = [
            Path(os.environ.get('LOCALAPPDATA', '')) / self.target_name,
            Path(os.environ.get('APPDATA', '')) / self.target_name,
        ]
        
        # Perplexity specific
        if self.target_name.lower() == "perplexity":
            pref_locations.insert(0, Path(os.environ.get('LOCALAPPDATA', '')) / "Perplexity" / "Comet" / "User Data" / "Default")
        
        patches_applied = False
        
        for pref_dir in pref_locations:
            if not pref_dir.exists():
                continue
            
            try:
                for pref_file in pref_dir.rglob("Preferences"):
                    if pref_file.is_file():
                        patches_applied = self._patch_preferences_advanced(pref_file) or patches_applied
                        
            except:
                continue
        
        return patches_applied
    
    def _patch_preferences_advanced(self, pref_path: Path) -> bool:
        """Advanced preferences patching"""
        try:
            import shutil
            import base64
            
            # Backup
            backup_path = pref_path.with_suffix(f'{pref_path.suffix}.backup')
            if not backup_path.exists():
                shutil.copy2(pref_path, backup_path)
            
            # Read
            with open(pref_path, 'r', encoding='utf-8') as f:
                prefs = json.load(f)
            
            # Deep patching for Perplexity
            if 'perplexity' in prefs or 'Perplexity' in prefs:
                perplexity_key = 'perplexity' if 'perplexity' in prefs else 'Perplexity'
                
                if perplexity_key not in prefs:
                    prefs[perplexity_key] = {}
                
                # Account info with base64 encoding
                if 'account_info' not in prefs[perplexity_key]:
                    prefs[perplexity_key]['account_info'] = {}
                
                account_info = prefs[perplexity_key]['account_info']
                
                # Set all subscription fields
                subscription_data = {
                    'subscription_status': base64.b64encode(b'active').decode(),
                    'subscription_tier': base64.b64encode(b'pro').decode(),
                    'plan': base64.b64encode(b'pro').decode(),
                    'daily_pro_searches': base64.b64encode(b'999999').decode(),
                    'subscription_end': base64.b64encode(b'2099-12-31').decode(),
                    'pro_until': base64.b64encode(b'2099-12-31T23:59:59Z').decode(),
                    'unlimited': base64.b64encode(b'true').decode(),
                    'premium': base64.b64encode(b'true').decode()
                }
                
                account_info.update(subscription_data)
                
                # Also add plain text versions
                prefs[perplexity_key]['subscription'] = {
                    'status': 'active',
                    'tier': 'pro',
                    'plan': 'premium',
                    'unlimited': True,
                    'premium': True,
                    'subscription_end': '2099-12-31',
                    'daily_pro_searches': 999999,
                    'searches_remaining': 999999,
                    'searches_limit': 999999
                }
                
                prefs[perplexity_key]['user'] = {
                    'plan': 'pro',
                    'subscription_active': True,
                    'pro_user': True,
                    'premium_user': True,
                    'unlimited_searches': True,
                    'premium': True
                }
                
                prefs[perplexity_key]['license'] = {
                    'bypass_enabled': True,
                    'validation_disabled': True,
                    'offline_mode': True,
                    'validated': True,
                    'validation_date': '2025-01-01T00:00:00Z'
                }
            
            # Write back
            with open(pref_path, 'w', encoding='utf-8') as f:
                json.dump(prefs, f, indent=2, ensure_ascii=False)
            
            print(f"{Fore.GREEN}[+] Enhanced patch applied: {pref_path.name}{Style.RESET_ALL}")
            return True
            
        except Exception as e:
            print(f"{Fore.RED}[!] Enhanced patch failed: {e}{Style.RESET_ALL}")
            return False
    
    def execute_effective_bypass(self) -> Dict[str, Any]:
        """Execute effective bypass with network interception"""
        print(f"{Fore.MAGENTA}[*] Executing EFFECTIVE bypass for {self.target_name}...{Style.RESET_ALL}")
        
        results = {
            'target': self.target_name,
            'timestamp': datetime.datetime.now().isoformat(),
            'methods_used': [],
            'success': False
        }
        
        # Method 1: Hosts file redirection
        if self.setup_hosts_file_redirect():
            results['methods_used'].append('hosts_redirection')
        
        # Method 2: Start license server
        if self.start_license_server():
            results['methods_used'].append('license_server')
        
        # Method 3: Enhanced preferences
        if self.patch_preferences_enhanced():
            results['methods_used'].append('enhanced_preferences')
        
        results['success'] = len(results['methods_used']) > 0
        
        print(f"\n{Fore.GREEN}{'='*60}{Style.RESET_ALL}")
        print(f"{Fore.GREEN}  EFFECTIVE BYPASS COMPLETE{Style.RESET_ALL}")
        print(f"{Fore.GREEN}{'='*60}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}[+] Methods Used: {', '.join(results['methods_used'])}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}[+] Success: {'YES' if results['success'] else 'NO'}{Style.RESET_ALL}")
        print(f"\n{Fore.YELLOW}[!] IMPORTANT:{Style.RESET_ALL}")
        print(f"    1. License server is running on port 80")
        print(f"    2. Keep this script running while using {self.target_name}")
        print(f"    3. Restart {self.target_name} to apply changes")
        print(f"    4. Press Ctrl+C to stop the license server")
        
        return results

def main():
    """Main entry point"""
    import sys
    
    if len(sys.argv) < 2:
        print(f"{Fore.RED}[!] Usage: python effective_bypass_engine.py <target_name>{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}[*] Example: python effective_bypass_engine.py Perplexity{Style.RESET_ALL}")
        return
    
    target_name = sys.argv[1]
    
    engine = EffectiveBypassEngine(target_name)
    
    try:
        results = engine.execute_effective_bypass()
        
        # Keep running to maintain license server
        print(f"\n{Fore.CYAN}[*] License server running... Press Ctrl+C to stop{Style.RESET_ALL}")
        while engine.running:
            time.sleep(1)
            
    except KeyboardInterrupt:
        print(f"\n{Fore.YELLOW}[!] Stopping license server...{Style.RESET_ALL}")
        engine.running = False
        if hasattr(engine, 'license_socket'):
            engine.license_socket.close()
        print(f"{Fore.GREEN}[+] License server stopped{Style.RESET_ALL}")

if __name__ == "__main__":
    main()
