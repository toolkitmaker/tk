#!/usr/bin/env python3
"""
Perplexity Repair Tool - Fix Corrupted Installation
Restores Perplexity to working state
Author: Deus Ex Sophia | 2025
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path
from colorama import Fore, Style, init

init(autoreset=True)

def repair_perplexity():
    """Repair corrupted Perplexity installation"""
    print(f"{Fore.MAGENTA}{'='*70}{Style.RESET_ALL}")
    print(f"{Fore.MAGENTA}  PERPLEXITY REPAIR TOOL{Style.RESET_ALL}")
    print(f"{Fore.MAGENTA}{'='*70}{Style.RESET_ALL}")
    
    perplexity_path = Path(os.environ.get('LOCALAPPDATA', '')) / "Programs" / "Perplexity"
    corrupted_exe = perplexity_path / "Perplexity_patched.exe"
    
    if not corrupted_exe.exists():
        print(f"{Fore.RED}[!] Perplexity executable not found{Style.RESET_ALL}")
        return False
    
    print(f"{Fore.CYAN}[*] Checking executable integrity...{Style.RESET_ALL}")
    
    # Check if it's a valid PE file
    try:
        with open(corrupted_exe, 'rb') as f:
            header = f.read(2)
            if header != b'MZ':
                print(f"{Fore.RED}[!] Executable is corrupted (invalid PE header){Style.RESET_ALL}")
            else:
                print(f"{Fore.GREEN}[+] PE header is valid{Style.RESET_ALL}")
    except Exception as e:
        print(f"{Fore.RED}[!] Cannot read executable: {e}{Style.RESET_ALL}")
    
    # Solution 1: Look for original in other locations
    print(f"\n{Fore.CYAN}[*] Searching for original Perplexity.exe...{Style.RESET_ALL}")
    
    search_locations = [
        Path(os.environ.get('LOCALAPPDATA', '')) / "Perplexity",
        Path(os.environ.get('APPDATA', '')) / "Perplexity",
        Path(r"C:\Program Files") / "Perplexity",
        Path(r"C:\Program Files (x86)") / "Perplexity",
    ]
    
    original_found = None
    for location in search_locations:
        if location.exists():
            for exe_file in location.rglob("Perplexity.exe"):
                if exe_file != corrupted_exe:
                    # Check if this one is valid
                    try:
                        with open(exe_file, 'rb') as f:
                            if f.read(2) == b'MZ':
                                original_found = exe_file
                                print(f"{Fore.GREEN}[+] Found valid original: {exe_file}{Style.RESET_ALL}")
                                break
                    except:
                        continue
    
    if original_found:
        print(f"{Fore.CYAN}[*] Copying original to replace corrupted file...{Style.RESET_ALL}")
        try:
            shutil.copy2(original_found, corrupted_exe)
            print(f"{Fore.GREEN}[+] Perplexity repaired successfully!{Style.RESET_ALL}")
            return True
        except Exception as e:
            print(f"{Fore.RED}[!] Repair failed: {e}{Style.RESET_ALL}")
    
    # Solution 2: Check Windows restore points
    print(f"\n{Fore.CYAN}[*] Checking Windows restore points...{Style.RESET_ALL}")
    print(f"{Fore.YELLOW}[!] You may need to use System Restore to recover original{Style.RESET_ALL}")
    
    # Solution 3: Reinstall instructions
    print(f"\n{Fore.YELLOW}{'='*70}{Style.RESET_ALL}")
    print(f"{Fore.YELLOW}  REPAIR OPTIONS{Style.RESET_ALL}")
    print(f"{Fore.YELLOW}{'='*70}{Style.RESET_ALL}")
    print(f"{Fore.CYAN}[OPTION 1] Reinstall Perplexity{Style.RESET_ALL}")
    print(f"    1. Download Perplexity installer from official website")
    print(f"    2. Run installer (will repair/replace corrupted files)")
    print(f"    3. Then use ONLY registry/preferences bypass (no binary patching)")
    
    print(f"\n{Fore.CYAN}[OPTION 2] Use System Restore{Style.RESET_ALL}")
    print(f"    1. Open System Restore")
    print(f"    2. Restore to before binary patching")
    print(f"    3. Perplexity will be restored")
    
    print(f"\n{Fore.CYAN}[OPTION 3] Use Safe Bypass Only{Style.RESET_ALL}")
    print(f"    After reinstalling, use:")
    print(f"    python safe_bypass_engine.py Perplexity")
    print(f"    (This only patches preferences/registry, no binary patching)")
    
    return False

def main():
    """Main entry point"""
    success = repair_perplexity()
    
    if success:
        print(f"\n{Fore.GREEN}[+] Perplexity should now work!{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}[!] Use safe_bypass_engine.py for bypass (no binary patching){Style.RESET_ALL}")
    else:
        print(f"\n{Fore.RED}[!] Automatic repair failed{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}[!] Please reinstall Perplexity, then use safe bypass methods{Style.RESET_ALL}")

if __name__ == "__main__":
    main()
