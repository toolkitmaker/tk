#!/usr/bin/env python3
"""
Restore Tool - Restore Applications from Backups
Fixes broken applications by restoring from backup files
Author: Deus Ex Sophia | 2025
"""

import os
import sys
import shutil
from pathlib import Path
from colorama import Fore, Style, init
import glob

init(autoreset=True)

def find_backup_files(target_name: str) -> list:
    """Find all backup files for a target application"""
    print(f"{Fore.CYAN}[*] Searching for backup files for {target_name}...{Style.RESET_ALL}")
    
    backup_patterns = [
        f"**/*{target_name}*.backup_*",
        f"**/*{target_name.lower()}*.backup_*",
        f"**/*.exe.backup_*",
    ]
    
    backup_files = []
    search_paths = [
        Path(os.environ.get('LOCALAPPDATA', '')) / "Programs",
        Path(os.environ.get('APPDATA', '')),
        Path(r"C:\Program Files"),
        Path(r"C:\Program Files (x86)"),
        Path(os.environ.get('USERPROFILE', '')) / "Desktop" / "realtools",
    ]
    
    for search_path in search_paths:
        if not search_path.exists():
            continue
        
        try:
            for pattern in backup_patterns:
                for backup_file in search_path.rglob(pattern):
                    if backup_file.is_file():
                        backup_files.append(backup_file)
        except:
            continue
    
    # Remove duplicates
    backup_files = list(set(backup_files))
    
    print(f"{Fore.GREEN}[+] Found {len(backup_files)} backup files{Style.RESET_ALL}")
    return backup_files

def restore_from_backup(backup_path: Path) -> bool:
    """Restore original file from backup"""
    try:
        # Determine original file path (remove .backup_TIMESTAMP)
        original_path_str = str(backup_path)
        if '.backup_' in original_path_str:
            original_path = Path(original_path_str.split('.backup_')[0])
        else:
            return False
        
        if not backup_path.exists():
            print(f"{Fore.RED}[!] Backup file not found: {backup_path.name}{Style.RESET_ALL}")
            return False
        
        # Restore file
        shutil.copy2(backup_path, original_path)
        print(f"{Fore.GREEN}[+] Restored: {original_path.name}{Style.RESET_ALL}")
        return True
        
    except Exception as e:
        print(f"{Fore.RED}[!] Restore failed for {backup_path.name}: {e}{Style.RESET_ALL}")
        return False

def restore_application(target_name: str) -> bool:
    """Restore all files for an application"""
    print(f"{Fore.MAGENTA}{'='*60}{Style.RESET_ALL}")
    print(f"{Fore.MAGENTA}  RESTORING {target_name.upper()}{Style.RESET_ALL}")
    print(f"{Fore.MAGENTA}{'='*60}{Style.RESET_ALL}")
    
    backup_files = find_backup_files(target_name)
    
    if not backup_files:
        print(f"{Fore.YELLOW}[!] No backup files found for {target_name}{Style.RESET_ALL}")
        return False
    
    restored_count = 0
    
    for backup_file in backup_files:
        if restore_from_backup(backup_file):
            restored_count += 1
    
    print(f"\n{Fore.GREEN}{'='*60}{Style.RESET_ALL}")
    print(f"{Fore.GREEN}  RESTORE COMPLETE{Style.RESET_ALL}")
    print(f"{Fore.GREEN}{'='*60}{Style.RESET_ALL}")
    print(f"{Fore.CYAN}[+] Restored {restored_count} files{Style.RESET_ALL}")
    print(f"{Fore.YELLOW}[!] Restart {target_name} to apply restored files{Style.RESET_ALL}")
    
    return restored_count > 0

def main():
    """Main entry point"""
    print(f"{Fore.CYAN}Application Restore Tool{Style.RESET_ALL}")
    print(f"{Fore.CYAN}This will restore applications from backup files{Style.RESET_ALL}\n")
    
    if len(sys.argv) < 2:
        print(f"{Fore.YELLOW}[?] Which application would you like to restore?{Style.RESET_ALL}")
        print(f"    Options: Perplexity, Steam, Adobe, Discord, Spotify")
        target = input(f"{Fore.YELLOW}Application name: {Style.RESET_ALL}").strip()
    else:
        target = sys.argv[1]
    
    if not target:
        print(f"{Fore.RED}[!] No target specified{Style.RESET_ALL}")
        return
    
    restore_application(target)

if __name__ == "__main__":
    main()
