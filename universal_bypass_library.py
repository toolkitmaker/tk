#!/usr/bin/env python3
"""
UNIVERSAL BYPASS LIBRARY
Centralized Bypass Execution - Single Source of Truth

Consolidates all bypass methods from:
- universal_bypass_engine.py
- comprehensive_bypass.py
- effective_bypass_engine.py
- All scattered bypass logic

Provides single execute_comprehensive_bypass method that the Master Controller calls.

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
import subprocess
import threading
import time
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
from datetime import datetime
import hashlib
import re

try:
    from colorama import Fore, Style, init
    init(autoreset=True)
except ImportError:
    class _NoColor:
        def __getattr__(self, name): return ''
    Fore = Style = _NoColor()

# Import core bypass components
sys.path.append(str(Path(__file__).parent))

try:
    from universal_bypass_engine import UniversalBypassEngine
    BYPASS_ENGINE_AVAILABLE = True
except ImportError:
    BYPASS_ENGINE_AVAILABLE = False

class UniversalBypassLibrary:
    """
    Universal Bypass Library - Single execution point for all bypass methods
    
    This is the consolidated library that replaces scattered bypass logic.
    The Master Controller calls execute_comprehensive_bypass() with a target name
    and receives a clean success/fail report.
    """
    
    def __init__(self, db_layer=None, stealth_mode: bool = True):
        self.db_layer = db_layer
        self.stealth_mode = stealth_mode
        self.backup_paths = []
        
        # Initialize bypass engine if available
        if BYPASS_ENGINE_AVAILABLE:
            self.bypass_engine_class = UniversalBypassEngine
        else:
            self.bypass_engine_class = None
        
        print(f"{Fore.GREEN}[+] Universal Bypass Library initialized{Style.RESET_ALL}")
    
    def execute_comprehensive_bypass(
        self,
        target_name: str,
        target_paths: List[str] = None,
        exploit_vectors: List[str] = None
    ) -> Dict[str, Any]:
        """
        SINGLE EXECUTION METHOD - The Master Controller calls this
        
        Consolidated logic from comprehensive_bypass.py and effective_bypass_engine.py
        Provides unified multi-vector bypass execution.
        
        Args:
            target_name: Name of target application
            target_paths: Optional installation paths
            exploit_vectors: Optional specific vectors to use
        
        Returns:
            {
                'success': bool,
                'methods_used': List[str],
                'files_modified': List[str],
                'backups_created': int,
                'error': Optional[str],
                'timestamp': str
            }
        """
        start_time = time.time()
        result = {
            'target': target_name,
            'success': False,
            'methods_used': [],
            'files_modified': [],
            'backups_created': 0,
            'error': None,
            'timestamp': datetime.now().isoformat(),
            'execution_time': 0.0
        }
        
        print(f"{Fore.CYAN}[*] Executing comprehensive bypass for {target_name}...{Style.RESET_ALL}")
        
        try:
            # Step 1: Initialize bypass engine
            if not self.bypass_engine_class:
                result['error'] = "UniversalBypassEngine not available"
                return result
            
            bypass_engine = self.bypass_engine_class(
                target_name=target_name,
                target_paths=target_paths or [],
                stealth_mode=self.stealth_mode
            )
            
            # Step 2: Target-specific bypass (Perplexity, Steam, Adobe, etc.)
            target_lower = target_name.lower()
            if target_lower == "perplexity":
                if self._bypass_perplexity_comprehensive(bypass_engine):
                    result['methods_used'].extend(['perplexity_preferences', 'perplexity_registry'])
            elif target_lower == "steam":
                if self._bypass_steam_comprehensive(bypass_engine):
                    result['methods_used'].extend(['steam_preferences', 'steam_registry'])
            elif target_lower == "adobe":
                if self._bypass_adobe_comprehensive(bypass_engine):
                    result['methods_used'].extend(['adobe_preferences', 'adobe_database'])
            
            # Step 3: Discover target files
            discovered = bypass_engine.discover_target_files()
            
            # Step 4: Terminate processes if needed
            terminated = bypass_engine.terminate_target_processes()
            
            # Step 5: Execute universal bypass methods
            methods_executed = result['methods_used']
            files_modified = []
            
            # Binary patching
            for exe_path in discovered.get('executables', [])[:5]:  # Limit to 5
                if bypass_engine.analyze_and_patch_binary(exe_path):
                    methods_executed.append('binary_patching')
                    files_modified.append(str(exe_path))
            
            # Database patching
            for db_path in discovered.get('databases', []):
                if bypass_engine.patch_sqlite_database(db_path, {}):
                    methods_executed.append('database_patching')
                    files_modified.append(str(db_path))
            
            # Preferences patching (if not already done by target-specific)
            if 'preferences_patching' not in methods_executed:
                for prefs_path in discovered.get('preferences', []):
                    if bypass_engine.patch_preferences_file(prefs_path, {}):
                        methods_executed.append('preferences_patching')
                        files_modified.append(str(prefs_path))
            
            # Registry patching (if not already done by target-specific)
            if 'registry_patching' not in methods_executed:
                if bypass_engine.patch_registry({}):
                    methods_executed.append('registry_patching')
            
            # Step 6: Store results in database
            if self.db_layer:
                target_id = hashlib.md5(target_name.encode()).hexdigest()[:16]
                self.db_layer.store_target({
                    'target_id': target_id,
                    'target_name': target_name,
                    'target_type': 'application',
                    'discovery_method': 'comprehensive_bypass',
                    'installation_path': target_paths[0] if target_paths else None,
                    'status': 'bypassed' if methods_executed else 'failed'
                })
                
                self.db_layer.store_exploit_result({
                    'target_id': target_id,
                    'exploit_method': 'comprehensive_bypass',
                    'success': len(methods_executed) > 0,
                    'result_data': {
                        'methods': methods_executed,
                        'files': files_modified
                    },
                    'execution_time': time.time() - start_time
                })
            
            # Step 7: Build result
            result['success'] = len(methods_executed) > 0
            result['methods_used'] = list(set(methods_executed))
            result['files_modified'] = files_modified
            result['backups_created'] = len(bypass_engine.backup_paths)
            result['execution_time'] = time.time() - start_time
            
            if result['success']:
                print(f"{Fore.GREEN}[+] {target_name}: Bypass successful ({len(result['methods_used'])} methods){Style.RESET_ALL}")
            else:
                result['error'] = "No bypass methods succeeded"
                print(f"{Fore.YELLOW}[!] {target_name}: Bypass failed{Style.RESET_ALL}")
            
            return result
            
        except Exception as e:
            result['error'] = str(e)
            result['execution_time'] = time.time() - start_time
            print(f"{Fore.RED}[!] Bypass error for {target_name}: {e}{Style.RESET_ALL}")
            import traceback
            if not self.stealth_mode:
                traceback.print_exc()
            return result
    
    def _bypass_perplexity_comprehensive(self, bypass_engine) -> bool:
        """Comprehensive Perplexity bypass - consolidated from comprehensive_bypass.py"""
        success = False
        
        # Preferences file patching
        prefs_path = Path(os.environ.get('LOCALAPPDATA', '')) / "Perplexity" / "Comet" / "User Data" / "Default" / "Preferences"
        if prefs_path.exists():
            try:
                backup = prefs_path.with_suffix('.json.backup')
                if not backup.exists():
                    shutil.copy2(prefs_path, backup)
                    self.backup_paths.append(backup)
                
                with open(prefs_path, 'r', encoding='utf-8') as f:
                    prefs = json.load(f)
                
                # Deep patching
                if 'perplexity' not in prefs:
                    prefs['perplexity'] = {}
                
                # Account info with ALL fields
                prefs['perplexity']['account_info'] = {
                    'subscription_status': base64.b64encode(b'active').decode(),
                    'subscription_tier': base64.b64encode(b'pro').decode(),
                    'plan': base64.b64encode(b'pro').decode(),
                    'daily_pro_searches': base64.b64encode(b'999999').decode(),
                    'subscription_end': base64.b64encode(b'2099-12-31').decode(),
                    'pro_until': base64.b64encode(b'2099-12-31T23:59:59Z').decode(),
                    'unlimited': base64.b64encode(b'true').decode(),
                    'premium': base64.b64encode(b'true').decode(),
                    'validated': base64.b64encode(b'true').decode(),
                    'validation_date': base64.b64encode(b'2025-01-01').decode()
                }
                
                # Subscription object
                prefs['perplexity']['subscription'] = {
                    'status': 'active',
                    'tier': 'pro',
                    'plan': 'premium',
                    'unlimited': True,
                    'premium': True,
                    'subscription_end': '2099-12-31T23:59:59Z',
                    'daily_pro_searches': 999999,
                    'searches_remaining': 999999,
                    'searches_limit': 999999,
                    'pro_searches_used': 0,
                    'last_reset': '2025-01-01T00:00:00Z'
                }
                
                # User object
                prefs['perplexity']['user'] = {
                    'plan': 'pro',
                    'subscription_active': True,
                    'pro_user': True,
                    'premium_user': True,
                    'unlimited_searches': True,
                    'premium': True,
                    'tier': 'pro'
                }
                
                # License bypass flags
                prefs['perplexity']['license'] = {
                    'bypass_enabled': True,
                    'validation_disabled': True,
                    'offline_mode': True,
                    'validated': True,
                    'validation_date': '2025-01-01T00:00:00Z'
                }
                
                with open(prefs_path, 'w', encoding='utf-8') as f:
                    json.dump(prefs, f, indent=2, ensure_ascii=False)
                
                success = True
            except Exception as e:
                if not self.stealth_mode:
                    print(f"{Fore.RED}[!] Perplexity preferences patch failed: {e}{Style.RESET_ALL}")
        
        # Registry patching
        try:
            key = winreg.CreateKey(winreg.HKEY_CURRENT_USER, r"Software\Perplexity")
            winreg.SetValueEx(key, "plan", 0, winreg.REG_SZ, "pro")
            winreg.SetValueEx(key, "subscription_tier", 0, winreg.REG_SZ, "pro")
            winreg.SetValueEx(key, "subscription_status", 0, winreg.REG_SZ, "active")
            winreg.SetValueEx(key, "subscription_end", 0, winreg.REG_SZ, "2099-12-31")
            winreg.SetValueEx(key, "unlimited", 0, winreg.REG_DWORD, 1)
            winreg.SetValueEx(key, "premium", 0, winreg.REG_DWORD, 1)
            winreg.SetValueEx(key, "daily_pro_searches", 0, winreg.REG_DWORD, 999999)
            winreg.CloseKey(key)
            success = True
        except Exception:
            pass
        
        return success
    
    def _bypass_steam_comprehensive(self, bypass_engine) -> bool:
        """Comprehensive Steam bypass"""
        success = False
        steam_path = Path(os.environ.get('LOCALAPPDATA', '')) / "Steam"
        
        if steam_path.exists():
            htmlcache_path = steam_path / "htmlcache"
            if htmlcache_path.exists():
                for pref_file in htmlcache_path.rglob("*.json"):
                    if 'pref' in pref_file.name.lower():
                        try:
                            backup = pref_file.with_suffix('.json.backup')
                            if not backup.exists():
                                shutil.copy2(pref_file, backup)
                                self.backup_paths.append(backup)
                            
                            with open(pref_file, 'r', encoding='utf-8') as f:
                                prefs = json.load(f)
                            
                            prefs['premium'] = True
                            prefs['pro'] = True
                            prefs['subscription_active'] = True
                            
                            with open(pref_file, 'w', encoding='utf-8') as f:
                                json.dump(prefs, f, indent=2)
                            
                            success = True
                        except:
                            pass
        
        try:
            key = winreg.CreateKey(winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam")
            winreg.SetValueEx(key, "Premium", 0, winreg.REG_DWORD, 1)
            winreg.CloseKey(key)
            success = True
        except:
            pass
        
        return success
    
    def _bypass_adobe_comprehensive(self, bypass_engine) -> bool:
        """Comprehensive Adobe bypass"""
        success = False
        adobe_paths = [
            Path(os.environ.get('APPDATA', '')) / "Adobe",
            Path(os.environ.get('LOCALAPPDATA', '')) / "Adobe",
        ]
        
        for adobe_path in adobe_paths:
            if not adobe_path.exists():
                continue
            
            for pref_file in adobe_path.rglob("*.json"):
                if any(keyword in pref_file.name.lower() for keyword in ['preferences', 'settings', 'config']):
                    try:
                        backup = pref_file.with_suffix('.json.backup')
                        if not backup.exists():
                            shutil.copy2(pref_file, backup)
                            self.backup_paths.append(backup)
                        
                        with open(pref_file, 'r', encoding='utf-8') as f:
                            prefs = json.load(f)
                        
                        if isinstance(prefs, dict):
                            prefs['subscription'] = {
                                'active': True,
                                'tier': 'pro',
                                'plan': 'premium',
                                'expires': '2099-12-31'
                            }
                            prefs['license'] = {
                                'valid': True,
                                'type': 'premium'
                            }
                        
                        with open(pref_file, 'w', encoding='utf-8') as f:
                            json.dump(prefs, f, indent=2)
                        
                        success = True
                    except:
                        pass
            
            # Database patching
            for db_file in adobe_path.rglob("*.db"):
                try:
                    backup = db_file.with_suffix('.db.backup')
                    if not backup.exists():
                        shutil.copy2(db_file, backup)
                        self.backup_paths.append(backup)
                    
                    conn = sqlite3.connect(str(db_file))
                    cursor = conn.cursor()
                    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
                    tables = [row[0] for row in cursor.fetchall()]
                    
                    for table in tables:
                        cursor.execute(f"PRAGMA table_info({table})")
                        columns = [col[1] for col in cursor.fetchall()]
                        
                        for col in columns:
                            if 'subscription' in col.lower() or 'license' in col.lower():
                                try:
                                    cursor.execute(f"UPDATE {table} SET {col}='premium' WHERE 1=1")
                                    success = True
                                except:
                                    pass
                    
                    conn.commit()
                    conn.close()
                except:
                    pass
        
        return success
    
    def get_available_vectors(self, target_name: str) -> List[str]:
        """Get available exploit vectors for target"""
        vectors = []
        
        # Check for common vectors
        vectors.extend([
            'binary_patching',
            'registry_manipulation',
            'database_modification',
            'preferences_injection'
        ])
        
        # Check if online/network-based
        if any(keyword in target_name.lower() for keyword in ['online', 'cloud', 'web']):
            vectors.append('network_interception')
            vectors.append('api_manipulation')
        
        return vectors

# Export
__all__ = ['UniversalBypassLibrary']

