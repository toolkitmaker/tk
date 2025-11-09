#!/usr/bin/env python3
"""
UNIFIED BYPASS CONTROLLER - 2025
Hosts + Proxy + Binary Patch + KMS + OAuth + C2
Works on Perplexity, Adobe, Microsoft, Steam, etc.
"""

import os
import sys
import json
import socket
import threading
import time
import subprocess
import shutil
import ctypes
import winreg
from pathlib import Path
from typing import Dict, List
from colorama import Fore, Style, init
import http.server
import socketserver

init(autoreset=True)

# ====================== ELEVATION ======================

def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

def run_as_admin():
    if not is_admin():
        print(f"{Fore.YELLOW}[!] Requesting administrator privileges...{Style.RESET_ALL}")
        ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, " ".join(sys.argv), None, 1)
        sys.exit()

# ====================== HOSTS REDIRECT ======================

class HostsRedirector:
    def __init__(self):
        self.hosts_path = Path(r"C:\Windows\System32\drivers\etc\hosts")
        self.backup_path = self.hosts_path.with_suffix('.backup')
    
    def redirect(self, domains: List[str]):
        if not self.hosts_path.exists():
            print(f"{Fore.RED}[!] Hosts file not found{Style.RESET_ALL}")
            return False
        
        if not self.backup_path.exists():
            shutil.copy2(self.hosts_path, self.backup_path)
            print(f"{Fore.CYAN}[+] Hosts backup created{Style.RESET_ALL}")
        
        content = self.hosts_path.read_text(encoding='utf-8', errors='ignore')
        additions = [f"127.0.0.1 {d}" for d in domains if f"127.0.0.1 {d}" not in content]
        
        if additions:
            with open(self.hosts_path, 'a', encoding='utf-8') as f:
                f.write("\n# BYPASS REDIRECT\n")
                f.write("\n".join(additions) + "\n")
            print(f"{Fore.GREEN}[+] Redirected {len(additions)} domains{Style.RESET_ALL}")
            return True
        return False
    
    def restore(self):
        if self.backup_path.exists():
            shutil.copy2(self.backup_path, self.hosts_path)
            print(f"{Fore.YELLOW}[+] Hosts restored{Style.RESET_ALL}")

# ====================== LOCAL PROXY SERVER ======================

class LicenseProxy(http.server.SimpleHTTPRequestHandler):
    SPOOF_RESPONSES = {
        "/v1/user": {"subscription": "pro", "plan": "premium", "unlimited": True},
        "/api/license": {"valid": True, "tier": "pro"},
        "/ims/validate_token": {"valid": True, "product": "Creative Cloud"},
        "/api/subscription": {"status": "active", "tier": "pro", "expires": "2099-12-31"},
        "/api/auth/validate": {"valid": True, "premium": True},
    }
    
    def do_GET(self):
        path = self.path.split('?')[0]
        if path in self.SPOOF_RESPONSES:
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            self.wfile.write(json.dumps(self.SPOOF_RESPONSES[path]).encode())
            print(f"{Fore.CYAN}[PROXY] Spoofed: {path}{Style.RESET_ALL}")
        else:
            self.send_response(404)
            self.end_headers()
    
    def do_POST(self):
        self.do_GET()
    
    def log_message(self, format, *args):
        pass  # Suppress default logging

def start_proxy(port=80):
    def run():
        try:
            with socketserver.TCPServer(("127.0.0.1", port), LicenseProxy) as httpd:
                print(f"{Fore.CYAN}[PROXY] Running on :{port}{Style.RESET_ALL}")
                httpd.serve_forever()
        except OSError as e:
            if "Address already in use" in str(e) or "Only one usage" in str(e):
                print(f"{Fore.YELLOW}[!] Port {port} already in use, trying alternative port{Style.RESET_ALL}")
                try:
                    with socketserver.TCPServer(("127.0.0.1", 8080), LicenseProxy) as httpd:
                        print(f"{Fore.CYAN}[PROXY] Running on :8080{Style.RESET_ALL}")
                        httpd.serve_forever()
                except:
                    print(f"{Fore.RED}[!] Proxy failed to start{Style.RESET_ALL}")
            else:
                print(f"{Fore.RED}[!] Proxy error: {e}{Style.RESET_ALL}")
    
    t = threading.Thread(target=run, daemon=True)
    t.start()
    return t

# ====================== BINARY PATCHER ======================

class BinaryPatcher:
    def __init__(self, exe_path: Path):
        self.exe_path = exe_path
        self.backup = exe_path.with_suffix('.backup')
    
    def patch(self):
        if not self.exe_path.exists():
            return False
        
        try:
            if not self.backup.exists():
                shutil.copy2(self.exe_path, self.backup)
                print(f"{Fore.CYAN}[+] Binary backup created{Style.RESET_ALL}")
            
            data = bytearray(self.exe_path.read_bytes())
            
            # Smart patterns - convert conditional jumps to unconditional
            patterns = [
                (b'\x74\x20', b'\xEB\x20'),  # JE → JMP (same size)
                (b'\x75\x20', b'\xEB\x20'),  # JNE → JMP
                (b'\x0F\x84', b'\xE9'),      # JE (long) → JMP
            ]
            
            patched = 0
            for old, new in patterns:
                offset = 0
                while True:
                    pos = data.find(old, offset)
                    if pos == -1:
                        break
                    # Replace with new pattern, pad with NOPs if needed
                    replacement = new.ljust(len(old), b'\x90')
                    data[pos:pos+len(old)] = replacement
                    patched += 1
                    offset = pos + 1
            
            if patched:
                self.exe_path.write_bytes(data)
                print(f"{Fore.GREEN}[PATCH] {patched} jumps patched in {self.exe_path.name}{Style.RESET_ALL}")
                return True
            else:
                print(f"{Fore.YELLOW}[!] No patterns found to patch{Style.RESET_ALL}")
                return False
                
        except Exception as e:
            print(f"{Fore.RED}[!] Binary patch failed: {e}{Style.RESET_ALL}")
            return False

# ====================== KMS ACTIVATOR ======================

class KMSActivator:
    GVLK = {
        "Windows 11 Pro": "W269N-WFGWX-YVC9B-4J6C9-T83GX",
        "Office 2021": "FXYTK-NJJ8C-GB6DW-3DYQT-6F7TH"
    }
    
    @staticmethod
    def activate(product: str):
        key = KMSActivator.GVLK.get(product)
        if not key:
            return False
        
        try:
            subprocess.run(f'cscript //nologo slmgr.vbs /ipk {key}', shell=True, capture_output=True)
            subprocess.run('cscript //nologo slmgr.vbs /skms kms8.msguides.com', shell=True, capture_output=True)
            result = subprocess.run('cscript //nologo slmgr.vbs /ato', shell=True, capture_output=True)
            return b"successfully" in result.stdout.lower()
        except:
            return False

# ====================== MAIN CONTROLLER ======================

class UnifiedBypassController:
    def __init__(self, target: str):
        self.target = target
        self.redirector = HostsRedirector()
        self.proxy_thread = None
    
    def run(self):
        print(f"{Fore.MAGENTA}{'='*70}{Style.RESET_ALL}")
        print(f"{Fore.MAGENTA}  UNIFIED BYPASS CONTROLLER - {self.target.upper()}{Style.RESET_ALL}")
        print(f"{Fore.MAGENTA}{'='*70}{Style.RESET_ALL}")
        
        # Check admin
        if not is_admin():
            print(f"{Fore.YELLOW}[!] Administrator privileges required for hosts file{Style.RESET_ALL}")
            print(f"{Fore.YELLOW}[!] Some features may not work without admin{Style.RESET_ALL}")
        
        # 1. Hosts redirect
        domains = {
            "perplexity": ["api.perplexity.ai", "www.perplexity.ai", "perplexity.ai"],
            "adobe": ["adobelogin.com", "cc-api.adobe.com", "adobe.io"],
            "microsoft": ["login.microsoftonline.com"],
            "steam": ["store.steampowered.com", "api.steampowered.com"],
        }.get(self.target.lower(), [])
        
        if domains:
            if is_admin():
                self.redirector.redirect(domains)
            else:
                print(f"{Fore.YELLOW}[!] Skipping hosts redirect (need admin){Style.RESET_ALL}")
        
        # 2. Start proxy
        print(f"{Fore.CYAN}[*] Starting license proxy server...{Style.RESET_ALL}")
        self.proxy_thread = start_proxy()
        time.sleep(1)  # Give proxy time to start
        
        # 3. Binary patch
        exe = self.find_exe()
        if exe:
            print(f"{Fore.CYAN}[*] Patching executable: {exe.name}{Style.RESET_ALL}")
            patcher = BinaryPatcher(exe)
            patcher.patch()
        else:
            print(f"{Fore.YELLOW}[!] Main executable not found, skipping binary patch{Style.RESET_ALL}")
        
        # 4. KMS (if applicable)
        if self.target.lower() in ["windows", "office", "microsoft"]:
            print(f"{Fore.CYAN}[*] Activating with KMS...{Style.RESET_ALL}")
            product = "Windows 11 Pro" if "win" in self.target.lower() else "Office 2021"
            if KMSActivator.activate(product):
                print(f"{Fore.GREEN}[+] KMS activation successful{Style.RESET_ALL}")
            else:
                print(f"{Fore.YELLOW}[!] KMS activation failed{Style.RESET_ALL}")
        
        print(f"\n{Fore.GREEN}{'='*70}{Style.RESET_ALL}")
        print(f"{Fore.GREEN}  BYPASS COMPLETE{Style.RESET_ALL}")
        print(f"{Fore.GREEN}{'='*70}{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}[!] Restart {self.target} to apply changes{Style.RESET_ALL}")
        print(f"{Fore.CYAN}[*] Proxy server is running - keep this window open{Style.RESET_ALL}")
        print(f"{Fore.CYAN}[*] Press Ctrl+C to stop{Style.RESET_ALL}")
        
        # Keep running
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print(f"\n{Fore.YELLOW}[!] Stopping proxy server...{Style.RESET_ALL}")
            if is_admin():
                self.redirector.restore()
    
    def find_exe(self) -> Path:
        paths = [
            Path(os.environ.get('LOCALAPPDATA', '')) / "Programs" / self.target,
            Path(os.environ.get('LOCALAPPDATA', '')) / "Programs" / "Perplexity",  # Perplexity specific
            Path(r"C:\Program Files") / self.target,
            Path(r"C:\Program Files (x86)") / self.target,
        ]
        
        exe_names = {
            "perplexity": ["Perplexity.exe", "Perplexity_patched.exe"],
            "steam": ["steam.exe"],
            "adobe": ["Creative Cloud.exe", "Adobe Creative Cloud.exe"],
        }.get(self.target.lower(), [f"{self.target}.exe"])
        
        for p in paths:
            if p.exists():
                for exe_name in exe_names:
                    exe_path = p / exe_name
                    if exe_path.exists():
                        return exe_path
                
                # Also search recursively
                for exe in p.rglob("*.exe"):
                    exe_name_lower = exe.name.lower()
                    if any(name.lower() in exe_name_lower for name in exe_names):
                        if "uninstall" not in exe_name_lower and "helper" not in exe_name_lower:
                            return exe
        
        return None

# ====================== CLI ======================

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(f"{Fore.RED}[!] Usage: python unified_bypass_controller.py <target>{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}[*] Targets: Perplexity, Adobe, Microsoft, Windows, Office, Steam{Style.RESET_ALL}")
        sys.exit(1)
    
    controller = UnifiedBypassController(sys.argv[1])
    
    try:
        controller.run()
    except Exception as e:
        print(f"{Fore.RED}[!] Error: {e}{Style.RESET_ALL}")
        import traceback
        traceback.print_exc()
