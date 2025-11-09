#!/usr/bin/env python3
"""
Safe Bypass Engine - Non-Destructive License Bypass
Focuses on preferences, registry, and database patching - avoids breaking executables
Author: Deus Ex Sophia | 2025
"""

import os
import sys
import json
import sqlite3
import shutil
import base64
import winreg
import psutil
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
from colorama import Fore, Style, init
import datetime

init(autoreset=True)

class SafeBypassEngine:
    """
    Safe bypass engine that focuses on non-destructive methods:
    - Preferences/Config file patching (safest)
    - Registry manipulation (safe)
    - Database modification (safe)
    - Binary patching only as last resort (with validation)
    """
    
    def __init__(self, target_name: str):
        self.target_name = target_name
        self.backup_paths = []
        self.patches_applied = []
        
        print(f"{Fore.CYAN}{'='*60}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}  SAFE BYPASS ENGINE - {target_name}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}  Non-Destructive License Bypass{Style.RESET_ALL}")
        print(f"{Fore.CYAN}{'='*60}{Style.RESET_ALL}")
    
    def find_main_executable(self) -> Optional[Path]:
        """Find ONLY the main executable, not DLLs or helpers"""
        print(f"{Fore.CYAN}[*] Locating main executable for {self.target_name}...{Style.RESET_ALL}")
        
        search_paths = [
            Path(os.environ.get('LOCALAPPDATA', '')) / "Programs" / self.target_name,
            Path(os.environ.get('APPDATA', '')) / self.target_name,
            Path(r"C:\Program Files") / self.target_name,
            Path(r"C:\Program Files (x86)") / self.target_name,
        ]
        
        # Main executable names (not DLLs, not helpers)
        main_exe_names = [
            f"{self.target_name}.exe",
            f"{self.target_name.lower()}.exe",
            "Perplexity.exe",  # Specific for Perplexity
            "steam.exe",  # Specific for Steam
            "Discord.exe",  # Specific for Discord
        ]
        
        for search_path in search_paths:
            if not search_path.exists():
                continue
                
            try:
                for exe_name in main_exe_names:
                    exe_path = search_path / exe_name
                    if exe_path.exists():
                        print(f"{Fore.GREEN}[+] Found main executable: {exe_path}{Style.RESET_ALL}")
                        return exe_path
                
                # Also check subdirectories for main exe
                for exe_file in search_path.rglob("*.exe"):
                    exe_name_lower = exe_file.name.lower()
                    # Skip DLLs, helpers, updaters
                    if any(skip in exe_name_lower for skip in ['.dll', 'helper', 'updater', 'service', 'launcher', 'installer']):
                        continue
                    # Check if it's likely the main executable
                    if self.target_name.lower() in exe_name_lower or exe_name_lower == f"{self.target_name.lower()}.exe":
                        print(f"{Fore.GREEN}[+] Found main executable: {exe_file}{Style.RESET_ALL}")
                        return exe_file
                        
            except (PermissionError, OSError):
                continue
        
        print(f"{Fore.YELLOW}[!] Main executable not found{Style.RESET_ALL}")
        return None
    
    def patch_preferences_safe(self) -> bool:
        """Patch preferences/config files - SAFEST METHOD"""
        print(f"{Fore.CYAN}[*] Patching preferences/config files...{Style.RESET_ALL}")
        
        pref_locations = [
            Path(os.environ.get('LOCALAPPDATA', '')) / self.target_name,
            Path(os.environ.get('APPDATA', '')) / self.target_name,
            Path(os.environ.get('LOCALAPPDATA', '')) / "Programs" / self.target_name,
        ]
        
        # For Perplexity specifically
        if self.target_name.lower() == "perplexity":
            pref_locations.insert(0, Path(os.environ.get('LOCALAPPDATA', '')) / "Perplexity" / "Comet" / "User Data" / "Default")
        
        patches_applied = False
        
        for pref_dir in pref_locations:
            if not pref_dir.exists():
                continue
            
            try:
                # Find preferences files
                for pref_file in pref_dir.rglob("Preferences"):
                    if pref_file.is_file():
                        patches_applied = self._patch_json_preferences(pref_file) or patches_applied
                
                for pref_file in pref_dir.rglob("*.json"):
                    if any(keyword in pref_file.name.lower() for keyword in ['preferences', 'config', 'settings', 'user']):
                        patches_applied = self._patch_json_preferences(pref_file) or patches_applied
                        
            except (PermissionError, OSError):
                continue
        
        if patches_applied:
            print(f"{Fore.GREEN}[+] Preferences patching complete{Style.RESET_ALL}")
            self.patches_applied.append("preferences")
        else:
            print(f"{Fore.YELLOW}[!] No preferences files found or patched{Style.RESET_ALL}")
        
        return patches_applied
    
    def _patch_json_preferences(self, pref_path: Path) -> bool:
        """Patch a JSON preferences file"""
        try:
            # Create backup
            backup = self._create_backup(pref_path)
            if not backup:
                return False
            
            # Read preferences
            try:
                with open(pref_path, 'r', encoding='utf-8') as f:
                    prefs = json.load(f)
            except json.JSONDecodeError:
                return False
            
            # Apply bypass settings
            target_key = self.target_name.lower()
            
            if target_key not in prefs:
                prefs[target_key] = {}
            
            # Add comprehensive bypass settings
            prefs[target_key].update({
                'subscription': {
                    'status': 'active',
                    'tier': 'pro',
                    'plan': 'premium',
                    'unlimited': True,
                    'premium': True,
                    'subscription_end': '2099-12-31',
                    'daily_searches': 999999,
                    'searches_remaining': 999999
                },
                'user': {
                    'pro_user': True,
                    'premium_user': True,
                    'subscription_active': True,
                    'unlimited_access': True
                },
                'license': {
                    'bypass_enabled': True,
                    'validation_disabled': True,
                    'offline_mode': True
                }
            })
            
            # Write back
            with open(pref_path, 'w', encoding='utf-8') as f:
                json.dump(prefs, f, indent=2, ensure_ascii=False)
            
            print(f"{Fore.GREEN}[+] Patched: {pref_path.name}{Style.RESET_ALL}")
            return True
            
        except Exception as e:
            print(f"{Fore.RED}[!] Error patching {pref_path.name}: {e}{Style.RESET_ALL}")
            return False
    
    def patch_registry_safe(self) -> bool:
        """Patch registry - SAFE METHOD"""
        print(f"{Fore.CYAN}[*] Patching registry...{Style.RESET_ALL}")
        
        try:
            import winreg
        except ImportError:
            print(f"{Fore.YELLOW}[!] Registry patching not available{Style.RESET_ALL}")
            return False
        
        reg_paths = [
            (winreg.HKEY_CURRENT_USER, f"Software\\{self.target_name}"),
            (winreg.HKEY_CURRENT_USER, f"Software\\{self.target_name}\\Settings"),
        ]
        
        patches_applied = False
        
        registry_values = {
            "plan": ("REG_SZ", "pro"),
            "subscription_tier": ("REG_SZ", "pro"),
            "subscription_status": ("REG_SZ", "active"),
            "subscription_end": ("REG_SZ", "2099-12-31"),
            "unlimited": ("REG_DWORD", 1),
            "premium": ("REG_DWORD", 1),
            "daily_searches": ("REG_DWORD", 999999),
        }
        
        for hkey, subkey in reg_paths:
            try:
                try:
                    key = winreg.OpenKey(hkey, subkey, 0, winreg.KEY_WRITE)
                except FileNotFoundError:
                    key = winreg.CreateKey(hkey, subkey)
                
                for value_name, (value_type, value_data) in registry_values.items():
                    try:
                        if value_type == "REG_SZ":
                            winreg.SetValueEx(key, value_name, 0, winreg.REG_SZ, value_data)
                        elif value_type == "REG_DWORD":
                            winreg.SetValueEx(key, value_name, 0, winreg.REG_DWORD, value_data)
                        patches_applied = True
                    except:
                        pass
                
                winreg.CloseKey(key)
                
            except Exception as e:
                print(f"{Fore.YELLOW}[!] Registry patch failed for {subkey}: {e}{Style.RESET_ALL}")
        
        if patches_applied:
            print(f"{Fore.GREEN}[+] Registry patching complete{Style.RESET_ALL}")
            self.patches_applied.append("registry")
        
        return patches_applied
    
    def patch_databases_safe(self) -> bool:
        """Patch SQLite databases - SAFE METHOD"""
        print(f"{Fore.CYAN}[*] Patching databases...{Style.RESET_ALL}")
        
        search_paths = [
            Path(os.environ.get('LOCALAPPDATA', '')) / self.target_name,
            Path(os.environ.get('APPDATA', '')) / self.target_name,
        ]
        
        patches_applied = False
        
        for search_path in search_paths:
            if not search_path.exists():
                continue
            
            try:
                for db_file in search_path.rglob("*.db"):
                    if self._patch_sqlite_safe(db_file):
                        patches_applied = True
                        
            except (PermissionError, OSError):
                continue
        
        if patches_applied:
            print(f"{Fore.GREEN}[+] Database patching complete{Style.RESET_ALL}")
            self.patches_applied.append("database")
        
        return patches_applied
    
    def _patch_sqlite_safe(self, db_path: Path) -> bool:
        """Safely patch a SQLite database"""
        try:
            # Create backup
            backup = self._create_backup(db_path)
            if not backup:
                return False
            
            conn = sqlite3.connect(str(db_path))
            cursor = conn.cursor()
            
            # Get all tables
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = [row[0] for row in cursor.fetchall()]
            
            patches_applied = False
            
            for table in tables:
                # Get table schema
                cursor.execute(f"PRAGMA table_info({table})")
                columns = [col[1] for col in cursor.fetchall()]
                
                # Check for subscription-related columns
                subscription_columns = [col for col in columns 
                                      if any(keyword in col.lower() 
                                           for keyword in ['plan', 'subscription', 'pro', 'premium', 'license', 'tier'])]
                
                if subscription_columns:
                    # Build safe update statement
                    updates = []
                    for col in subscription_columns:
                        col_lower = col.lower()
                        if 'plan' in col_lower or 'tier' in col_lower:
                            updates.append(f"{col}='pro'")
                        elif 'subscription' in col_lower or 'premium' in col_lower:
                            updates.append(f"{col}='active'")
                        elif 'end' in col_lower or 'expir' in col_lower:
                            updates.append(f"{col}='2099-12-31'")
                    
                    # Add search limit columns
                    search_columns = [col for col in columns 
                                    if any(keyword in col.lower() 
                                         for keyword in ['search', 'limit', 'count'])]
                    
                    for col in search_columns:
                        updates.append(f"{col}=999999")
                    
                    if updates:
                        update_sql = f"UPDATE {table} SET {', '.join(updates)}"
                        cursor.execute(update_sql)
                        patches_applied = True
            
            conn.commit()
            conn.close()
            
            if patches_applied:
                print(f"{Fore.GREEN}[+] Patched database: {db_path.name}{Style.RESET_ALL}")
            
            return patches_applied
            
        except Exception as e:
            print(f"{Fore.RED}[!] Database patch failed for {db_path.name}: {e}{Style.RESET_ALL}")
            return False
    
    def _create_backup(self, file_path: Path) -> Optional[Path]:
        """Create backup of file"""
        if not file_path.exists():
            return None
        
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_path = file_path.with_suffix(f'{file_path.suffix}.backup_{timestamp}')
        
        try:
            shutil.copy2(file_path, backup_path)
            self.backup_paths.append(backup_path)
            return backup_path
        except Exception as e:
            print(f"{Fore.RED}[!] Backup failed for {file_path.name}: {e}{Style.RESET_ALL}")
            return None
    
    def execute_safe_bypass(self) -> Dict[str, Any]:
        """Execute safe bypass using only non-destructive methods"""
        print(f"{Fore.MAGENTA}[*] Executing SAFE bypass for {self.target_name}...{Style.RESET_ALL}")
        
        results = {
            'target': self.target_name,
            'timestamp': datetime.datetime.now().isoformat(),
            'methods_used': [],
            'success': False
        }
        
        # Method 1: Preferences patching (safest)
        if self.patch_preferences_safe():
            results['methods_used'].append('preferences')
        
        # Method 2: Registry patching (safe)
        if self.patch_registry_safe():
            results['methods_used'].append('registry')
        
        # Method 3: Database patching (safe)
        if self.patch_databases_safe():
            results['methods_used'].append('database')
        
        results['success'] = len(results['methods_used']) > 0
        results['backups_created'] = len(self.backup_paths)
        
        # Summary
        print(f"\n{Fore.GREEN}{'='*60}{Style.RESET_ALL}")
        print(f"{Fore.GREEN}  SAFE BYPASS COMPLETE{Style.RESET_ALL}")
        print(f"{Fore.GREEN}{'='*60}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}[+] Methods Used: {', '.join(results['methods_used'])}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}[+] Backups Created: {results['backups_created']}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}[+] Success: {'YES' if results['success'] else 'NO'}{Style.RESET_ALL}")
        print(f"\n{Fore.YELLOW}[!] Restart {self.target_name} to apply changes{Style.RESET_ALL}")
        
        return results

def main():
    """Main entry point"""
    import sys
    
    if len(sys.argv) < 2:
        print(f"{Fore.RED}[!] Usage: python safe_bypass_engine.py <target_name>{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}[*] Example: python safe_bypass_engine.py Perplexity{Style.RESET_ALL}")
        return
    
    target_name = sys.argv[1]
    
    engine = SafeBypassEngine(target_name)
    results = engine.execute_safe_bypass()
    
    print(f"\n{Fore.MAGENTA}[*] Bypass Results:{Style.RESET_ALL}")
    print(json.dumps(results, indent=2))

if __name__ == "__main__":
    main()
