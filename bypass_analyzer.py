#!/usr/bin/env python3
"""
License Bypass Analyzer - Reverse Engineer Working Bypasses
Analyzes how Filmora/Moises bypasses work and applies to other apps
Author: Deus Ex Sophia | 2025
"""

import os
import sys
import json
import sqlite3
import winreg
import shutil
import base64
import hashlib
from pathlib import Path
from typing import Dict, List, Optional, Any
from colorama import Fore, Style, init
import datetime
import re

init(autoreset=True)

class BypassAnalyzer:
    """
    Analyzes working bypasses (Filmora, Moises) to understand techniques
    and applies them to other applications
    """
    
    def __init__(self):
        print(f"{Fore.MAGENTA}{'='*70}{Style.RESET_ALL}")
        print(f"{Fore.MAGENTA}  LICENSE BYPASS ANALYZER{Style.RESET_ALL}")
        print(f"{Fore.MAGENTA}  Reverse Engineering Working Bypasses{Style.RESET_ALL}")
        print(f"{Fore.MAGENTA}{'='*70}{Style.RESET_ALL}")
    
    def analyze_filmora_bypass(self) -> Dict[str, Any]:
        """Analyze how Filmora 14 bypass works"""
        print(f"{Fore.CYAN}[*] Analyzing Filmora 14 bypass mechanism...{Style.RESET_ALL}")
        
        findings = {
            'license_files': [],
            'registry_keys': [],
            'config_files': [],
            'databases': [],
            'techniques': []
        }
        
        # Filmora installation paths
        filmora_paths = [
            Path(r"C:\Program Files\Wondershare\Filmora"),
            Path(r"C:\Program Files (x86)\Wondershare\Filmora"),
            Path(os.environ.get('LOCALAPPDATA', '')) / "Wondershare" / "Filmora",
            Path(os.environ.get('APPDATA', '')) / "Wondershare" / "Filmora",
        ]
        
        for filmora_path in filmora_paths:
            if not filmora_path.exists():
                continue
            
            print(f"{Fore.GREEN}[+] Found Filmora installation: {filmora_path}{Style.RESET_ALL}")
            
            # 1. Look for license files
            license_patterns = ['license', 'lic', 'key', 'activation', 'reg']
            for pattern in license_patterns:
                for lic_file in filmora_path.rglob(f"*{pattern}*"):
                    if lic_file.is_file():
                        findings['license_files'].append(str(lic_file))
                        print(f"  -> License file: {lic_file.name}")
            
            # 2. Check registry
            try:
                reg_paths = [
                    r"Software\Wondershare",
                    r"Software\Wondershare\Filmora",
                    r"Software\Wondershare\Filmora\Settings",
                ]
                
                for reg_path in reg_paths:
                    try:
                        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, reg_path)
                        findings['registry_keys'].append(reg_path)
                        
                        # Read values
                        i = 0
                        while True:
                            try:
                                name, value, _ = winreg.EnumValue(key, i)
                                if any(kw in name.lower() for kw in ['license', 'key', 'activation', 'trial', 'expire']):
                                    print(f"  -> Registry: {reg_path}\\{name} = {value}")
                                i += 1
                            except OSError:
                                break
                        
                        winreg.CloseKey(key)
                    except:
                        pass
            except:
                pass
            
            # 3. Check config files
            for config_file in filmora_path.rglob("*.ini"):
                findings['config_files'].append(str(config_file))
                print(f"  -> Config: {config_file.name}")
            
            for config_file in filmora_path.rglob("*.xml"):
                if any(kw in config_file.name.lower() for kw in ['config', 'settings', 'pref']):
                    findings['config_files'].append(str(config_file))
                    print(f"  -> Config: {config_file.name}")
        
        # Analyze techniques
        if findings['license_files']:
            findings['techniques'].append("License file modification")
        if findings['registry_keys']:
            findings['techniques'].append("Registry manipulation")
        if findings['config_files']:
            findings['techniques'].append("Config file patching")
        
        return findings
    
    def analyze_moises_bypass(self) -> Dict[str, Any]:
        """Analyze how Moises bypass works"""
        print(f"{Fore.CYAN}[*] Analyzing Moises bypass mechanism...{Style.RESET_ALL}")
        
        findings = {
            'license_files': [],
            'registry_keys': [],
            'config_files': [],
            'databases': [],
            'techniques': []
        }
        
        # Moises installation paths
        moises_paths = [
            Path(os.environ.get('LOCALAPPDATA', '')) / "Moises",
            Path(os.environ.get('APPDATA', '')) / "Moises",
            Path(os.environ.get('LOCALAPPDATA', '')) / "Programs" / "Moises",
        ]
        
        for moises_path in moises_paths:
            if not moises_path.exists():
                continue
            
            print(f"{Fore.GREEN}[+] Found Moises installation: {moises_path}{Style.RESET_ALL}")
            
            # Look for license/subscription files
            for lic_file in moises_path.rglob("*"):
                if lic_file.is_file():
                    name_lower = lic_file.name.lower()
                    if any(kw in name_lower for kw in ['license', 'lic', 'key', 'subscription', 'premium', 'pro', 'config', 'settings']):
                        findings['license_files'].append(str(lic_file))
                        print(f"  -> Found: {lic_file.name}")
            
            # Check for databases
            for db_file in moises_path.rglob("*.db"):
                findings['databases'].append(str(db_file))
                print(f"  -> Database: {db_file.name}")
        
        # Check registry
        try:
            reg_paths = [
                r"Software\Moises",
                r"Software\MoisesAI",
            ]
            
            for reg_path in reg_paths:
                try:
                    key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, reg_path)
                    findings['registry_keys'].append(reg_path)
                    
                    i = 0
                    while True:
                        try:
                            name, value, _ = winreg.EnumValue(key, i)
                            print(f"  -> Registry: {reg_path}\\{name} = {value}")
                            i += 1
                        except OSError:
                            break
                    
                    winreg.CloseKey(key)
                except:
                    pass
        except:
            pass
        
        # Analyze techniques
        if findings['license_files']:
            findings['techniques'].append("License file modification")
        if findings['databases']:
            findings['techniques'].append("Database modification")
        if findings['registry_keys']:
            findings['techniques'].append("Registry manipulation")
        
        return findings
    
    def apply_techniques_to_target(self, target_name: str, techniques: List[str]) -> bool:
        """Apply learned techniques to target application"""
        print(f"{Fore.CYAN}[*] Applying techniques to {target_name}...{Style.RESET_ALL}")
        
        success = False
        
        # Find target installation
        target_paths = [
            Path(os.environ.get('LOCALAPPDATA', '')) / "Programs" / target_name,
            Path(os.environ.get('APPDATA', '')) / target_name,
            Path(r"C:\Program Files") / target_name,
            Path(r"C:\Program Files (x86)") / target_name,
        ]
        
        # Perplexity specific
        if target_name.lower() == "perplexity":
            target_paths.insert(0, Path(os.environ.get('LOCALAPPDATA', '')) / "Perplexity")
        
        for target_path in target_paths:
            if not target_path.exists():
                continue
            
            print(f"{Fore.GREEN}[+] Found {target_name}: {target_path}{Style.RESET_ALL}")
            
            # Technique 1: Find and modify license files
            if "License file modification" in techniques:
                success = self._modify_license_files(target_path, target_name) or success
            
            # Technique 2: Modify databases
            if "Database modification" in techniques:
                success = self._modify_databases(target_path) or success
            
            # Technique 3: Registry manipulation
            if "Registry manipulation" in techniques:
                success = self._modify_registry(target_name) or success
            
            # Technique 4: Config file patching
            if "Config file patching" in techniques:
                success = self._modify_config_files(target_path, target_name) or success
        
        return success
    
    def _modify_license_files(self, app_path: Path, app_name: str) -> bool:
        """Find and modify license files"""
        print(f"{Fore.CYAN}[*] Searching for license files...{Style.RESET_ALL}")
        
        license_patterns = ['license', 'lic', 'key', 'activation', 'subscription', 'premium', 'pro']
        modified = False
        
        for pattern in license_patterns:
            for lic_file in app_path.rglob(f"*{pattern}*"):
                if not lic_file.is_file():
                    continue
                
                try:
                    # Backup
                    backup = lic_file.with_suffix(f'{lic_file.suffix}.backup')
                    if not backup.exists():
                        shutil.copy2(lic_file, backup)
                    
                    # Try JSON
                    if lic_file.suffix == '.json':
                        with open(lic_file, 'r', encoding='utf-8') as f:
                            data = json.load(f)
                        
                        # Add premium fields
                        if isinstance(data, dict):
                            data.update({
                                'license': 'premium',
                                'subscription': 'active',
                                'tier': 'pro',
                                'premium': True,
                                'expires': '2099-12-31'
                            })
                        
                        with open(lic_file, 'w', encoding='utf-8') as f:
                            json.dump(data, f, indent=2)
                        
                        print(f"{Fore.GREEN}[+] Modified license file: {lic_file.name}{Style.RESET_ALL}")
                        modified = True
                    
                    # Try text file
                    elif lic_file.suffix in ['.txt', '.lic', '.key']:
                        with open(lic_file, 'r', encoding='utf-8', errors='ignore') as f:
                            content = f.read()
                        
                        # Add premium indicators
                        if 'premium' not in content.lower() and 'pro' not in content.lower():
                            with open(lic_file, 'a', encoding='utf-8') as f:
                                f.write('\nPREMIUM=TRUE\nPRO=TRUE\nEXPIRES=2099-12-31\n')
                            print(f"{Fore.GREEN}[+] Modified license file: {lic_file.name}{Style.RESET_ALL}")
                            modified = True
                            
                except Exception as e:
                    continue
        
        return modified
    
    def _modify_databases(self, app_path: Path) -> bool:
        """Modify SQLite databases"""
        print(f"{Fore.CYAN}[*] Searching for databases...{Style.RESET_ALL}")
        
        modified = False
        
        for db_file in app_path.rglob("*.db"):
            try:
                # Backup
                backup = db_file.with_suffix('.db.backup')
                if not backup.exists():
                    shutil.copy2(db_file, backup)
                
                conn = sqlite3.connect(str(db_file))
                cursor = conn.cursor()
                
                # Get all tables
                cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
                tables = [row[0] for row in cursor.fetchall()]
                
                for table in tables:
                    cursor.execute(f"PRAGMA table_info({table})")
                    columns = [col[1] for col in cursor.fetchall()]
                    
                    # Update subscription/license columns
                    updates = []
                    for col in columns:
                        col_lower = col.lower()
                        if 'subscription' in col_lower or 'license' in col_lower or 'tier' in col_lower or 'plan' in col_lower:
                            updates.append(f"{col}='premium'")
                        elif 'expire' in col_lower or 'end' in col_lower:
                            updates.append(f"{col}='2099-12-31'")
                        elif 'active' in col_lower or 'valid' in col_lower:
                            updates.append(f"{col}=1")
                    
                    if updates:
                        update_sql = f"UPDATE {table} SET {', '.join(updates)}"
                        cursor.execute(update_sql)
                        modified = True
                        print(f"{Fore.GREEN}[+] Modified database table: {table}{Style.RESET_ALL}")
                
                conn.commit()
                conn.close()
                
            except Exception:
                continue
        
        return modified
    
    def _modify_registry(self, app_name: str) -> bool:
        """Modify registry keys"""
        print(f"{Fore.CYAN}[*] Modifying registry...{Style.RESET_ALL}")
        
        try:
            import winreg
            
            reg_paths = [
                f"Software\\{app_name}",
                f"Software\\{app_name}\\Settings",
                f"Software\\{app_name}\\License",
            ]
            
            modified = False
            
            for reg_path in reg_paths:
                try:
                    key = winreg.CreateKey(winreg.HKEY_CURRENT_USER, reg_path)
                    
                    # Set premium values
                    values = {
                        'license': 'premium',
                        'subscription': 'active',
                        'tier': 'pro',
                        'plan': 'premium',
                        'premium': 1,
                        'pro': 1,
                        'expires': '2099-12-31',
                        'validated': 1
                    }
                    
                    for name, value in values.items():
                        try:
                            if isinstance(value, int):
                                winreg.SetValueEx(key, name, 0, winreg.REG_DWORD, value)
                            else:
                                winreg.SetValueEx(key, name, 0, winreg.REG_SZ, str(value))
                            modified = True
                        except:
                            pass
                    
                    winreg.CloseKey(key)
                    
                except Exception:
                    continue
            
            if modified:
                print(f"{Fore.GREEN}[+] Registry modified{Style.RESET_ALL}")
            
            return modified
            
        except ImportError:
            return False
    
    def _modify_config_files(self, app_path: Path, app_name: str) -> bool:
        """Modify configuration files"""
        print(f"{Fore.CYAN}[*] Searching for config files...{Style.RESET_ALL}")
        
        modified = False
        
        config_patterns = ['config', 'settings', 'preferences', 'prefs']
        
        for pattern in config_patterns:
            for config_file in app_path.rglob(f"*{pattern}*"):
                if not config_file.is_file() or config_file.suffix not in ['.json', '.ini', '.xml', '.cfg']:
                    continue
                
                try:
                    # Backup
                    backup = config_file.with_suffix(f'{config_file.suffix}.backup')
                    if not backup.exists():
                        shutil.copy2(config_file, backup)
                    
                    # JSON config
                    if config_file.suffix == '.json':
                        with open(config_file, 'r', encoding='utf-8') as f:
                            config = json.load(f)
                        
                        if isinstance(config, dict):
                            config.update({
                                'subscription': {'tier': 'pro', 'active': True},
                                'license': {'type': 'premium', 'valid': True},
                                'premium': True,
                                'pro': True
                            })
                        
                        with open(config_file, 'w', encoding='utf-8') as f:
                            json.dump(config, f, indent=2)
                        
                        print(f"{Fore.GREEN}[+] Modified config: {config_file.name}{Style.RESET_ALL}")
                        modified = True
                    
                except Exception:
                    continue
        
        return modified
    
    def generate_bypass_report(self, filmora_findings: Dict, moises_findings: Dict):
        """Generate comprehensive bypass report"""
        print(f"\n{Fore.MAGENTA}{'='*70}{Style.RESET_ALL}")
        print(f"{Fore.MAGENTA}  BYPASS ANALYSIS REPORT{Style.RESET_ALL}")
        print(f"{Fore.MAGENTA}{'='*70}{Style.RESET_ALL}")
        
        print(f"\n{Fore.CYAN}[FILMORA 14 TECHNIQUES]{Style.RESET_ALL}")
        for technique in filmora_findings.get('techniques', []):
            print(f"  [+] {technique}")
        
        print(f"\n{Fore.CYAN}[MOISES TECHNIQUES]{Style.RESET_ALL}")
        for technique in moises_findings.get('techniques', []):
            print(f"  [+] {technique}")
        
        # Combine techniques
        all_techniques = set(filmora_findings.get('techniques', []) + moises_findings.get('techniques', []))
        
        print(f"\n{Fore.GREEN}[COMBINED TECHNIQUES TO APPLY]{Style.RESET_ALL}")
        for technique in all_techniques:
            print(f"  -> {technique}")
        
        return list(all_techniques)

def main():
    """Main entry point"""
    analyzer = BypassAnalyzer()
    
    # Analyze working bypasses
    print(f"\n{Fore.YELLOW}[PHASE 1] ANALYZING WORKING BYPASSES{Style.RESET_ALL}")
    filmora_findings = analyzer.analyze_filmora_bypass()
    moises_findings = analyzer.analyze_moises_bypass()
    
    # Generate report
    techniques = analyzer.generate_bypass_report(filmora_findings, moises_findings)
    
    # Apply to targets
    print(f"\n{Fore.YELLOW}[PHASE 2] APPLYING TECHNIQUES TO TARGETS{Style.RESET_ALL}")
    
    targets = ["Perplexity", "Steam", "Adobe"]
    
    for target in targets:
        print(f"\n{Fore.CYAN}[*] Processing {target}...{Style.RESET_ALL}")
        success = analyzer.apply_techniques_to_target(target, techniques)
        
        if success:
            print(f"{Fore.GREEN}[+] {target}: Techniques applied successfully{Style.RESET_ALL}")
        else:
            print(f"{Fore.YELLOW}[!] {target}: Limited success - may need additional methods{Style.RESET_ALL}")
    
    print(f"\n{Fore.GREEN}{'='*70}{Style.RESET_ALL}")
    print(f"{Fore.GREEN}  ANALYSIS COMPLETE{Style.RESET_ALL}")
    print(f"{Fore.GREEN}{'='*70}{Style.RESET_ALL}")
    print(f"\n{Fore.YELLOW}[!] Restart applications to apply changes{Style.RESET_ALL}")

if __name__ == "__main__":
    main()
