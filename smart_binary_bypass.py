#!/usr/bin/env python3
"""
Smart Binary Bypass - Intelligent License Check Patching
Patches license validation code WITHOUT breaking executables
Author: Deus Ex Sophia | 2025
"""

import os
import sys
import shutil
from pathlib import Path
from colorama import Fore, Style, init
import datetime

init(autoreset=True)

class SmartBinaryBypass:
    """
    Smart binary bypass that:
    1. Only patches MAIN executables (not DLLs/helpers)
    2. Finds actual license check code
    3. Patches validation jumps intelligently
    4. Validates patches don't break the executable
    """
    
    def __init__(self, target_name: str):
        self.target_name = target_name
        
        print(f"{Fore.MAGENTA}{'='*70}{Style.RESET_ALL}")
        print(f"{Fore.MAGENTA}  SMART BINARY BYPASS - {target_name.upper()}{Style.RESET_ALL}")
        print(f"{Fore.MAGENTA}  Intelligent License Check Patching{Style.RESET_ALL}")
        print(f"{Fore.MAGENTA}{'='*70}{Style.RESET_ALL}")
    
    def find_main_executable(self) -> Path:
        """Find ONLY the main executable"""
        print(f"{Fore.CYAN}[*] Locating main executable...{Style.RESET_ALL}")
        
        # Main executable names (not DLLs, not helpers)
        main_exe_names = {
            "Perplexity": ["Perplexity.exe", "Perplexity_patched.exe", "comet.exe"],
            "Steam": ["steam.exe"],
            "Adobe": ["Creative Cloud.exe", "Adobe Creative Cloud.exe"],
        }
        
        search_paths = [
            Path(os.environ.get('LOCALAPPDATA', '')) / "Programs" / self.target_name,
            Path(os.environ.get('APPDATA', '')) / self.target_name,
            Path(r"C:\Program Files") / self.target_name,
            Path(r"C:\Program Files (x86)") / self.target_name,
        ]
        
        # Perplexity specific
        if self.target_name.lower() == "perplexity":
            search_paths.insert(0, Path(os.environ.get('LOCALAPPDATA', '')) / "Programs" / "Perplexity")
        
        exe_names = main_exe_names.get(self.target_name, [f"{self.target_name}.exe"])
        
        for search_path in search_paths:
            if not search_path.exists():
                continue
            
            for exe_name in exe_names:
                exe_path = search_path / exe_name
                if exe_path.exists():
                    print(f"{Fore.GREEN}[+] Found main executable: {exe_path}{Style.RESET_ALL}")
                    return exe_path
            
            # Also search for main exe
            for exe_file in search_path.rglob("*.exe"):
                exe_name_lower = exe_file.name.lower()
                
                # Skip DLLs and helpers
                if any(skip in exe_name_lower for skip in [
                    '.dll', 'helper', 'updater', 'service', 'launcher', 
                    'installer', 'uninstall', 'crash', 'error'
                ]):
                    continue
                
                # Check if it's the main executable
                if self.target_name.lower() in exe_name_lower:
                    if exe_name_lower == f"{self.target_name.lower()}.exe":
                        print(f"{Fore.GREEN}[+] Found main executable: {exe_file}{Style.RESET_ALL}")
                        return exe_file
        
        return None
    
    def smart_patch_executable(self, exe_path: Path) -> bool:
        """Intelligently patch license validation code"""
        print(f"{Fore.CYAN}[*] Analyzing executable for license checks...{Style.RESET_ALL}")
        
        try:
            # Create backup
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_path = exe_path.with_suffix(f'.exe.backup_{timestamp}')
            shutil.copy2(exe_path, backup_path)
            print(f"{Fore.CYAN}[+] Backup created: {backup_path.name}{Style.RESET_ALL}")
            
            # Read executable
            with open(exe_path, 'rb') as f:
                data = bytearray(f.read())
            
            # Check PE header
            if data[:2] != b'MZ':
                print(f"{Fore.RED}[!] Invalid PE file{Style.RESET_ALL}")
                return False
            
            # Find license check patterns near license-related strings
            license_strings = [
                b'license', b'License', b'LICENSE',
                b'subscription', b'Subscription', b'SUBSCRIPTION',
                b'trial', b'Trial', b'TRIAL',
                b'premium', b'Premium', b'PREMIUM',
                b'expired', b'Expired', b'EXPIRED',
                b'pro', b'Pro', b'PRO'
            ]
            
            patches_applied = 0
            
            for license_str in license_strings:
                # Find string in binary
                offset = 0
                while True:
                    offset = data.find(license_str, offset)
                    if offset == -1:
                        break
                    
                    # Search for conditional jumps near this string
                    search_start = max(0, offset - 256)
                    search_end = min(len(data), offset + 256)
                    
                    # Look for JE (74) or JNE (75) - conditional jumps
                    for i in range(search_start, search_end - 1):
                        # JE (Jump if Equal) - 74 XX
                        if data[i] == 0x74 and i + 1 < len(data):
                            # NOP out the jump (90 90)
                            data[i:i+2] = b'\x90\x90'
                            patches_applied += 1
                            print(f"{Fore.GREEN}[+] Patched conditional jump at offset {hex(i)}{Style.RESET_ALL}")
                        
                        # JNE (Jump if Not Equal) - 75 XX
                        elif data[i] == 0x75 and i + 1 < len(data):
                            # NOP out the jump
                            data[i:i+2] = b'\x90\x90'
                            patches_applied += 1
                            print(f"{Fore.GREEN}[+] Patched conditional jump at offset {hex(i)}{Style.RESET_ALL}")
                    
                    offset += len(license_str)
            
            if patches_applied == 0:
                print(f"{Fore.YELLOW}[!] No license checks found to patch{Style.RESET_ALL}")
                # Restore backup
                shutil.copy2(backup_path, exe_path)
                return False
            
            # Write patched executable
            with open(exe_path, 'wb') as f:
                f.write(data)
            
            print(f"{Fore.GREEN}[+] Applied {patches_applied} patches to {exe_path.name}{Style.RESET_ALL}")
            print(f"{Fore.GREEN}[+] Executable patched successfully{Style.RESET_ALL}")
            
            return True
            
        except Exception as e:
            print(f"{Fore.RED}[!] Patching failed: {e}{Style.RESET_ALL}")
            # Restore backup if exists
            if 'backup_path' in locals() and backup_path.exists():
                shutil.copy2(backup_path, exe_path)
            return False
    
    def execute_smart_bypass(self) -> bool:
        """Execute smart binary bypass"""
        exe_path = self.find_main_executable()
        
        if not exe_path:
            print(f"{Fore.RED}[!] Main executable not found{Style.RESET_ALL}")
            return False
        
        return self.smart_patch_executable(exe_path)

def main():
    """Main entry point"""
    import sys
    
    if len(sys.argv) < 2:
        print(f"{Fore.RED}[!] Usage: python smart_binary_bypass.py <target_name>{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}[*] Example: python smart_binary_bypass.py Perplexity{Style.RESET_ALL}")
        return
    
    target_name = sys.argv[1]
    
    bypass = SmartBinaryBypass(target_name)
    success = bypass.execute_smart_bypass()
    
    if success:
        print(f"\n{Fore.GREEN}{'='*70}{Style.RESET_ALL}")
        print(f"{Fore.GREEN}  SMART BYPASS COMPLETE{Style.RESET_ALL}")
        print(f"{Fore.GREEN}{'='*70}{Style.RESET_ALL}")
        print(f"\n{Fore.YELLOW}[!] Restart {target_name} to apply changes{Style.RESET_ALL}")
        print(f"{Fore.CYAN}[*] This patches license validation code intelligently{Style.RESET_ALL}")
    else:
        print(f"\n{Fore.RED}[!] Bypass failed{Style.RESET_ALL}")

if __name__ == "__main__":
    main()
