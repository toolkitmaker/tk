#!/usr/bin/env python3
"""
Universal Bypass Engine - Modular License & Subscription Bypass Framework
Advanced multi-vector bypass system with stealth capabilities
Author: Deus Ex Sophia | 2025
"""

import os
import sys
import json
import sqlite3
import shutil
import base64
import re
import platform
import psutil
import subprocess
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
from colorama import Fore, Style, init
import datetime
import hashlib
import threading
import time

# Windows-specific imports
if platform.system() == 'Windows':
    try:
        import winreg
        WINREG_AVAILABLE = True
    except ImportError:
        WINREG_AVAILABLE = False
else:
    WINREG_AVAILABLE = False
    winreg = None

init(autoreset=True)

class UniversalBypassEngine:
    """
    Universal bypass engine for software license and subscription systems
    Supports multiple attack vectors: binary patching, registry manipulation,
    database modification, preferences injection, and network interception
    """
    
    def __init__(self, target_name: str, target_paths: List[str] = None, stealth_mode: bool = True):
        self.target_name = target_name
        self.target_paths = target_paths or []
        self.stealth_mode = stealth_mode
        
        # Tools for APK patching
        self.apktool_path = self._find_tool('apktool')
        self.jarsigner_path = self._find_tool('jarsigner')
        self.bypass_results = {}
        self.backup_paths = []
        
        print(f"{Fore.MAGENTA}{'='*60}{Style.RESET_ALL}")
        print(f"{Fore.MAGENTA}  UNIVERSAL BYPASS ENGINE - INITIALIZED{Style.RESET_ALL}")
        print(f"{Fore.MAGENTA}  Target: {target_name}{Style.RESET_ALL}")
        print(f"{Fore.MAGENTA}  Stealth Mode: {'ENABLED' if stealth_mode else 'DISABLED'}{Style.RESET_ALL}")
        print(f"{Fore.MAGENTA}{'='*60}{Style.RESET_ALL}")

    def _find_tool(self, tool_name: str) -> Optional[Path]:
        """Finds the path to an external tool (apktool, jarsigner)"""
        # Check if tool is in PATH
        if shutil.which(tool_name):
            return Path(shutil.which(tool_name))
        
        # Check common installation directories (e.g., Java SDK bin for jarsigner)
        if tool_name == 'jarsigner' and os.environ.get('JAVA_HOME'):
            java_bin = Path(os.environ['JAVA_HOME']) / 'bin' / 'jarsigner.exe'
            if java_bin.exists():
                return java_bin
        
        return None
    
    def discover_target_files(self) -> Dict[str, List[Path]]:
        """Intelligently discover target application files and directories"""
        print(f"{Fore.CYAN}[*] Discovering {self.target_name} installation...{Style.RESET_ALL}")
        
        discovered = {
            'executables': [],
            'databases': [],
            'preferences': [],
            'config_files': [],
            'directories': []
        }
        
        # Common installation locations
        search_locations = [
            Path(os.environ.get('LOCALAPPDATA', '')) / "Programs",
            Path(os.environ.get('LOCALAPPDATA', '')),
            Path(os.environ.get('APPDATA', '')),
            Path(r"C:\Program Files"),
            Path(r"C:\Program Files (x86)"),
        ]
        
        # Add custom target paths
        search_locations.extend([Path(p) for p in self.target_paths])
        
        for location in search_locations:
            if not location.exists():
                continue
                
            try:
                # Find directories matching target name
                for item in location.iterdir():
                    if item.is_dir() and self.target_name.lower() in item.name.lower():
                        discovered['directories'].append(item)
                        
                        # Search within target directories
                        self._search_directory(item, discovered)
                        
            except (PermissionError, OSError):
                continue
        
        # Log discoveries
        for category, items in discovered.items():
            if items:
                print(f"{Fore.GREEN}[+] Found {len(items)} {category}{Style.RESET_ALL}")
                for item in items[:3]:  # Show first 3
                    print(f"    -> {item}")
                if len(items) > 3:
                    print(f"    -> ... and {len(items) - 3} more")
        
        return discovered
    
    def _search_directory(self, directory: Path, discovered: Dict[str, List[Path]]):
        """Recursively search directory for target files"""
        try:
            for item in directory.rglob("*"):
                if item.is_file():
                    name_lower = item.name.lower()
                    
                    # Executables
                    if name_lower.endswith(('.exe', '.dll')):
                        discovered['executables'].append(item)
                    
                    # Databases
                    elif name_lower.endswith(('.db', '.sqlite', '.sqlite3')):
                        discovered['databases'].append(item)
                    
                    # Preferences and config files
                    elif any(keyword in name_lower for keyword in ['preferences', 'config', 'settings']):
                        if name_lower.endswith(('.json', '.xml', '.ini', '.cfg')):
                            discovered['preferences'].append(item)
                    
                    # Other config files
                    elif name_lower.endswith(('.json', '.xml', '.ini', '.cfg', '.conf')):
                        discovered['config_files'].append(item)
                        
        except (PermissionError, OSError):
            pass
    
    def terminate_target_processes(self) -> int:
        """Terminate all processes related to target application"""
        print(f"{Fore.CYAN}[*] Terminating {self.target_name} processes...{Style.RESET_ALL}")
        
        terminated = 0
        for proc in psutil.process_iter(['pid', 'name', 'exe']):
            try:
                proc_info = proc.info
                if (self.target_name.lower() in proc_info['name'].lower() or
                    (proc_info['exe'] and self.target_name.lower() in proc_info['exe'].lower())):
                    
                    proc.terminate()
                    terminated += 1
                    print(f"{Fore.YELLOW}[+] Terminated PID {proc_info['pid']}: {proc_info['name']}{Style.RESET_ALL}")
                    
            except (psutil.NoSuchProcess, psutil.AccessDenied, TypeError):
                continue
        
        if terminated:
            print(f"{Fore.GREEN}[+] Terminated {terminated} processes{Style.RESET_ALL}")
            time.sleep(2)  # Allow processes to fully terminate
        
        return terminated
    
    def create_backup(self, file_path: Path) -> Optional[Path]:
        """Create timestamped backup of file"""
        if not file_path.exists():
            return None
            
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_path = file_path.with_suffix(f'{file_path.suffix}.backup_{timestamp}')
        
        try:
            shutil.copy2(file_path, backup_path)
            self.backup_paths.append(backup_path)
            
            if not self.stealth_mode:
                print(f"{Fore.CYAN}[+] Backup created: {backup_path.name}{Style.RESET_ALL}")
            
            return backup_path
            
        except Exception as e:
            print(f"{Fore.RED}[!] Backup failed for {file_path}: {e}{Style.RESET_ALL}")
            return None
    
    def analyze_and_patch_binary(self, exe_path: Path) -> bool:
        """
        Automatically analyze a binary for common license check patterns
        and generate patches to bypass them.
        
        OPTIMIZED: Limits output, prioritizes high-value patches, filters duplicates
        """
        print(f"{Fore.CYAN}[*] Auto-analyzing binary for bypass patterns: {exe_path.name}{Style.RESET_ALL}")
        
        try:
            with open(exe_path, 'rb') as f:
                # Read a significant portion for analysis, but not the whole file if it's huge
                data = f.read(20 * 1024 * 1024) # Analyze first 20MB
        except Exception as e:
            print(f"{Fore.RED}[!] Could not read binary file {exe_path.name}: {e}{Style.RESET_ALL}")
            return False

        # Common license check patterns (opcodes for x86/x64)
        # JE (Jump if Equal/Zero), JNE (Jump if Not Equal/Zero)
        # These are often used after a check to skip over "premium feature" code
        # or jump to a "license invalid" message.
        patterns_to_patch = {
            # Opcode, Description, Patch Bytes (NOPs)
            b'\x74': ("JE/JZ (short jump)", b'\x90\x90'), # Often jumps over activation code if license is valid
            b'\x75': ("JNE/JNZ (short jump)", b'\x90\x90'),# Often jumps to nag screen if license is invalid
            b'\x0F\x84': ("JE/JZ (near jump)", b'\x90' * 6),
            b'\x0F\x85': ("JNE/JNZ (near jump)", b'\x90' * 6),
        }

        # Strings that indicate a license check is nearby (prioritized by importance)
        # High priority = more likely to be actual license checks
        high_priority_indicators = [
            b'license', b'premium', b'subscription', b'activate', b'valid'
        ]
        medium_priority_indicators = [
            b'trial', b'expired', b'serial'
        ]
        low_priority_indicators = [
            b'invalid'  # Too common, many false positives
        ]

        generated_patches = []
        found_offsets = set()
        patch_scores = {}  # Track patch quality scores
        
        # Find offsets of string indicators (prioritize high-value matches)
        all_indicators = [
            (high_priority_indicators, 3.0),  # High priority score
            (medium_priority_indicators, 2.0),  # Medium priority score
            (low_priority_indicators, 1.0)   # Low priority score
        ]
        
        for indicator_group, priority_score in all_indicators:
            for indicator in indicator_group:
                matches = list(re.finditer(re.escape(indicator), data, re.IGNORECASE))
                
                # Limit matches per indicator to prevent excessive output
                max_matches_per_indicator = 5 if priority_score >= 2.0 else 2
                matches = matches[:max_matches_per_indicator]
                
                for match in matches:
                    # Search for opcode patterns in the vicinity of the string
                    search_start = max(0, match.start() - 256)
                    search_end = min(len(data), match.end() + 256)
                    
                    for opcode, (desc, patch_bytes) in patterns_to_patch.items():
                        opcode_offset = data.find(opcode, search_start, search_end)
                        if opcode_offset != -1 and opcode_offset not in found_offsets:
                            # Calculate patch score (higher = better)
                            patch_score = priority_score
                            
                            # Prefer patches closer to the indicator string
                            distance = abs(opcode_offset - match.start())
                            if distance < 50:
                                patch_score += 1.0
                            elif distance < 100:
                                patch_score += 0.5
                            
                            patch_scores[opcode_offset] = patch_score
                            generated_patches.append({
                                'name': f"Auto-patch for {desc}",
                                'offset': opcode_offset,
                                'patch': patch_bytes,
                                'score': patch_score,
                                'indicator': indicator.decode('utf-8', errors='ignore'),
                                'distance': distance
                            })
                            found_offsets.add(opcode_offset)
                            
                            # Only print high-priority patches unless verbose
                            if priority_score >= 2.0 or not self.stealth_mode:
                                if len(generated_patches) <= 10:  # Limit output to first 10
                                    print(f"{Fore.GREEN}[+] Found license check '{desc}' near '{indicator.decode('utf-8', errors='ignore')}' at {hex(opcode_offset)} (score: {patch_score:.1f}){Style.RESET_ALL}")

        if not generated_patches:
            print(f"{Fore.YELLOW}[!] No common bypass patterns found in {exe_path.name}. Skipping auto-patch.{Style.RESET_ALL}")
            return False
        
        # Sort patches by score (highest first) and limit to top 20
        generated_patches.sort(key=lambda x: x['score'], reverse=True)
        generated_patches = generated_patches[:20]  # Limit to top 20 patches
        
        # Summary output
        high_score_patches = [p for p in generated_patches if p['score'] >= 2.0]
        print(f"{Fore.CYAN}[*] Found {len(generated_patches)} potential patches ({len(high_score_patches)} high-priority){Style.RESET_ALL}")
        
        if not self.stealth_mode and len(generated_patches) > 10:
            print(f"{Fore.YELLOW}[*] Showing top 10 patches. Total: {len(generated_patches)}{Style.RESET_ALL}")

        # Apply the dynamically generated patches
        patches_to_apply = [{'name': p['name'], 'offset': p['offset'], 'patch': p['patch']} for p in generated_patches]
        return self.patch_binary_file(exe_path, patches_to_apply)

    def _decompile_apk(self, apk_path: Path, output_dir: Path) -> bool:
        """Decompiles an APK file using apktool."""
        if not self.apktool_path:
            print(f"{Fore.RED}[!] apktool not found. Cannot decompile APK.{Style.RESET_ALL}")
            print(f"{Fore.YELLOW}[!] Please install apktool: https://ibotpeaches.github.io/Apktool/install/{Style.RESET_ALL}")
            return False
        
        print(f"{Fore.CYAN}[*] Decompiling APK: {apk_path.name} to {output_dir.name}{Style.RESET_ALL}")
        try:
            # Create backup of original APK
            self.create_backup(apk_path)

            output_dir.mkdir(parents=True, exist_ok=True)
            result = subprocess.run(
                [str(self.apktool_path), 'd', str(apk_path), '-o', str(output_dir), '-f'],
                capture_output=True, text=True, check=True, timeout=300 # 5 minutes timeout
            )
            print(f"{Fore.GREEN}[+] APK decompiled successfully.{Style.RESET_ALL}")
            return True
        except subprocess.CalledProcessError as e:
            print(f"{Fore.RED}[!] APK decompilation failed: {e.stderr}{Style.RESET_ALL}")
            return False
        except Exception as e:
            print(f"{Fore.RED}[!] Error during APK decompilation: {e}{Style.RESET_ALL}")
            return False

    def _analyze_smali_for_patterns(self, smali_dir: Path) -> List[Dict]:
        """Analyzes Smali files for license check patterns."""
        print(f"{Fore.CYAN}[*] Analyzing Smali code for bypass patterns in {smali_dir.name}{Style.RESET_ALL}")
        
        smali_patches = []
        license_keywords = ['license', 'trial', 'premium', 'expired', 'subscribed', 'pro', 'active']
        
        for smali_file in smali_dir.rglob('*.smali'):
            try:
                with open(smali_file, 'r', encoding='utf-8', errors='ignore') as f:
                    lines = f.readlines()
                
                for i, line in enumerate(lines):
                    line_lower = line.lower()
                    
                    # Look for const-string related to license checks
                    if 'const-string' in line_lower and any(kw in line_lower for kw in license_keywords):
                        # Search for conditional jumps (if-eqz, if-nez) or boolean assignments nearby
                        for j in range(max(0, i - 5), min(len(lines), i + 5)): # 5 lines before/after
                            nearby_line = lines[j].lower()
                            
                            # Patch conditional jumps to always skip or always execute
                            if 'if-eqz' in nearby_line: # Jump if zero (false)
                                smali_patches.append({
                                    'file': smali_file, 'line_num': j, 'original': lines[j],
                                    'patch': nearby_line.replace('if-eqz', 'if-nez'), # Change to jump if not zero (true)
                                    'desc': 'Invert if-eqz to bypass license check'
                                })
                            elif 'if-nez' in nearby_line: # Jump if not zero (true)
                                smali_patches.append({
                                    'file': smali_file, 'line_num': j, 'original': lines[j],
                                    'patch': nearby_line.replace('if-nez', 'if-eqz'), # Change to jump if zero (false)
                                    'desc': 'Invert if-nez to bypass license check'
                                })
                            # Force boolean return to true
                            elif 'const/4 v0, 0x0' in nearby_line: # Assign false to v0
                                smali_patches.append({
                                    'file': smali_file, 'line_num': j, 'original': lines[j],
                                    'patch': nearby_line.replace('const/4 v0, 0x0', 'const/4 v0, 0x1'), # Change to assign true
                                    'desc': 'Force boolean return to true'
                                })
                            elif 'return-0' in nearby_line: # Return false
                                smali_patches.append({
                                    'file': smali_file, 'line_num': j, 'original': lines[j],
                                    'patch': nearby_line.replace('return-0', 'return-1'), # Change to return true
                                    'desc': 'Force method return to true'
                                })
            except Exception as e:
                print(f"{Fore.YELLOW}[!] Error analyzing {smali_file.name}: {e}{Style.RESET_ALL}")
        
        if smali_patches:
            print(f"{Fore.GREEN}[+] Found {len(smali_patches)} potential Smali patch points.{Style.RESET_ALL}")
        else:
            print(f"{Fore.YELLOW}[!] No specific Smali patch points found.{Style.RESET_ALL}")
        return smali_patches

    def _patch_smali_files(self, smali_dir: Path, patches: List[Dict]) -> bool:
        """Applies patches to Smali files."""
        if not patches:
            return False
        
        print(f"{Fore.CYAN}[*] Applying {len(patches)} Smali patches...{Style.RESET_ALL}")
        patches_applied_count = 0
        
        for patch_info in patches:
            smali_file = patch_info['file']
            line_num = patch_info['line_num']
            new_line = patch_info['patch']
            
            try:
                with open(smali_file, 'r', encoding='utf-8', errors='ignore') as f:
                    lines = f.readlines()
                
                if line_num < len(lines):
                    lines[line_num] = new_line
                    with open(smali_file, 'w', encoding='utf-8') as f:
                        f.writelines(lines)
                    patches_applied_count += 1
                    if not self.stealth_mode:
                        print(f"{Fore.GREEN}[+] Patched {smali_file.name} (line {line_num}): {patch_info['desc']}{Style.RESET_ALL}")
            except Exception as e:
                print(f"{Fore.RED}[!] Failed to apply patch to {smali_file.name}: {e}{Style.RESET_ALL}")
        
        return patches_applied_count > 0

    def _recompile_apk(self, smali_dir: Path, output_apk_path: Path) -> bool:
        """Recompiles Smali code back into an APK."""
        if not self.apktool_path:
            print(f"{Fore.RED}[!] apktool not found. Cannot recompile APK.{Style.RESET_ALL}")
            return False
        
        print(f"{Fore.CYAN}[*] Recompiling APK from {smali_dir.name} to {output_apk_path.name}{Style.RESET_ALL}")
        try:
            result = subprocess.run(
                [str(self.apktool_path), 'b', str(smali_dir), '-o', str(output_apk_path)],
                capture_output=True, text=True, check=True, timeout=300
            )
            print(f"{Fore.GREEN}[+] APK recompiled successfully.{Style.RESET_ALL}")
            return True
        except subprocess.CalledProcessError as e:
            print(f"{Fore.RED}[!] APK recompilation failed: {e.stderr}{Style.RESET_ALL}")
            return False
        except Exception as e:
            print(f"{Fore.RED}[!] Error during APK recompilation: {e}{Style.RESET_ALL}")
            return False

    def _sign_apk(self, unsigned_apk_path: Path, signed_apk_path: Path) -> bool:
        """Signs an APK file with a debug keystore."""
        if not self.jarsigner_path:
            print(f"{Fore.RED}[!] jarsigner not found. Cannot sign APK.{Style.RESET_ALL}")
            print(f"{Fore.YELLOW}[!] Please ensure Java Development Kit (JDK) is installed and in PATH.{Style.RESET_ALL}")
            return False
        
        print(f"{Fore.CYAN}[*] Signing APK: {unsigned_apk_path.name}{Style.RESET_ALL}")
        
        # Generate a debug keystore if it doesn't exist
        keystore_path = Path(tempfile.gettempdir()) / 'debug.keystore'
        if not keystore_path.exists():
            print(f"{Fore.CYAN}[*] Generating debug keystore...{Style.RESET_ALL}")
            try:
                subprocess.run(
                    ['keytool', '-genkey', '-v', '-keystore', str(keystore_path),
                     '-alias', 'androiddebugkey', '-storepass', 'android', '-keypass', 'android',
                     '-keyalg', 'RSA', '-keysize', '2048', '-validity', '10000',
                     '-dname', 'CN=Android Debug,O=Android,C=US'],
                    capture_output=True, text=True, check=True, timeout=60
                )
                print(f"{Fore.GREEN}[+] Debug keystore generated.{Style.RESET_ALL}")
            except subprocess.CalledProcessError as e:
                print(f"{Fore.RED}[!] Keystore generation failed: {e.stderr}{Style.RESET_ALL}")
                return False
            except Exception as e:
                print(f"{Fore.RED}[!] Error generating keystore: {e}{Style.RESET_ALL}")
                return False

        try:
            # Sign the APK
            result = subprocess.run(
                [str(self.jarsigner_path), '-verbose', '-sigalg', 'SHA1withRSA',
                 '-digestalg', 'SHA1', '-keystore', str(keystore_path),
                 str(unsigned_apk_path), 'androiddebugkey', '-storepass', 'android',
                 '-keypass', 'android'],
                capture_output=True, text=True, check=True, timeout=120
            )
            # Rename to signed_apk_path
            shutil.move(unsigned_apk_path, signed_apk_path)
            print(f"{Fore.GREEN}[+] APK signed successfully: {signed_apk_path.name}{Style.RESET_ALL}")
            return True
        except subprocess.CalledProcessError as e:
            print(f"{Fore.RED}[!] APK signing failed: {e.stderr}{Style.RESET_ALL}")
            return False
        except Exception as e:
            print(f"{Fore.RED}[!] Error during APK signing: {e}{Style.RESET_ALL}")
            return False

    def patch_binary_file(self, exe_path: Path, patch_definitions: List[Dict]) -> bool:
        """Apply binary patches to executable file"""
        print(f"{Fore.CYAN}[*] Applying binary patches to {exe_path.name}...{Style.RESET_ALL}")
        
        # Create backup first
        backup = self.create_backup(exe_path)
        if not backup:
            return False
        
        try:
            with open(exe_path, 'rb') as f:
                data = bytearray(f.read())
            
            original_size = len(data)
            patches_applied = 0
            
            for patch in patch_definitions:
                try:
                    offset = patch.get('offset', 0)
                    if offset >= len(data):
                        continue
                    
                    # Validate original bytes if specified
                    original_bytes = patch.get('original')
                    if original_bytes:
                        current_bytes = data[offset:offset+len(original_bytes)]
                        if current_bytes != original_bytes:
                            if not self.stealth_mode:
                                print(f"{Fore.YELLOW}[!] {patch.get('name', 'Patch')}: Original bytes mismatch{Style.RESET_ALL}")
                    
                    # Apply patch
                    patch_bytes = patch.get('patch', b'\x90\x90')  # Default to NOP
                    data[offset:offset+len(patch_bytes)] = patch_bytes
                    patches_applied += 1
                    
                    if not self.stealth_mode:
                        print(f"{Fore.GREEN}[+] {patch.get('name', 'Patch')}: Applied at offset {hex(offset)}{Style.RESET_ALL}")
                    
                except Exception as e:
                    if not self.stealth_mode:
                        print(f"{Fore.RED}[!] Patch failed: {e}{Style.RESET_ALL}")
            
            # Write patched binary
            with open(exe_path, 'wb') as f:
                f.write(data)
            
            print(f"{Fore.GREEN}[+] Binary patching complete: {patches_applied} patches applied{Style.RESET_ALL}")
            return patches_applied > 0
            
        except Exception as e:
            print(f"{Fore.RED}[!] Binary patching failed: {e}{Style.RESET_ALL}")
            # Restore backup
            if backup and backup.exists():
                shutil.copy2(backup, exe_path)
            return False
    
    def patch_sqlite_database(self, db_path: Path, bypass_config: Dict) -> bool:
        """Patch SQLite database with bypass values"""
        print(f"{Fore.CYAN}[*] Patching SQLite database: {db_path.name}{Style.RESET_ALL}")
        
        # Create backup
        backup = self.create_backup(db_path)
        if not backup:
            return False
        
        try:
            conn = sqlite3.connect(str(db_path))
            cursor = conn.cursor()
            
            # Get all tables
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = [row[0] for row in cursor.fetchall()]
            
            patches_applied = 0
            
            for table in tables:
                # Get table schema
                cursor.execute(f"PRAGMA table_info({table})")
                columns = [col[1] for col in cursor.fetchall()]
                
                # Check for subscription-related columns
                subscription_columns = [col for col in columns 
                                      if any(keyword in col.lower() 
                                           for keyword in ['plan', 'subscription', 'pro', 'premium', 'license', 'tier'])]
                
                if subscription_columns:
                    # Build update statement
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
                                         for keyword in ['search', 'limit', 'count', 'quota'])]
                    
                    for col in search_columns:
                        updates.append(f"{col}=999999")
                    
                    if updates:
                        update_sql = f"UPDATE {table} SET {', '.join(updates)}"
                        cursor.execute(update_sql)
                        patches_applied += 1
                        
                        if not self.stealth_mode:
                            print(f"{Fore.GREEN}[+] Patched table: {table}{Style.RESET_ALL}")
            
            conn.commit()
            conn.close()
            
            print(f"{Fore.GREEN}[+] SQLite patching complete: {patches_applied} tables modified{Style.RESET_ALL}")
            return patches_applied > 0
            
        except Exception as e:
            print(f"{Fore.RED}[!] SQLite patching failed: {e}{Style.RESET_ALL}")
            # Restore backup
            if backup and backup.exists():
                shutil.copy2(backup, db_path)
            return False
    
    def patch_preferences_file(self, prefs_path: Path, bypass_config: Dict) -> bool:
        """Patch JSON preferences file with bypass settings"""
        print(f"{Fore.CYAN}[*] Patching preferences: {prefs_path.name}{Style.RESET_ALL}")
        
        # Create backup
        backup = self.create_backup(prefs_path)
        if not backup:
            return False
        
        try:
            # Read existing preferences
            try:
                with open(prefs_path, 'r', encoding='utf-8') as f:
                    prefs = json.load(f)
            except (json.JSONDecodeError, FileNotFoundError):
                prefs = {}
            
            # Apply bypass configuration
            target_key = self.target_name.lower()
            if target_key not in prefs:
                prefs[target_key] = {}
            
            # Add comprehensive bypass settings
            prefs[target_key].update({
                'subscription': {
                    'status': 'active',
                    'tier': 'pro',
                    'plan': 'pro',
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
                },
                'telemetry': {
                    'enabled': False,
                    'analytics': False,
                    'crash_reporting': False
                }
            })
            
            # Add base64 encoded versions for apps that use encoding
            if 'account_info' not in prefs[target_key]:
                prefs[target_key]['account_info'] = {}
            
            encoded_fields = {
                'subscription_status': 'active',
                'subscription_tier': 'pro',
                'plan': 'pro',
                'daily_searches': '999999'
            }
            
            for field, value in encoded_fields.items():
                prefs[target_key]['account_info'][field] = base64.b64encode(value.encode()).decode('utf-8')
            
            # Write patched preferences
            with open(prefs_path, 'w', encoding='utf-8') as f:
                json.dump(prefs, f, indent=2, ensure_ascii=False)
            
            print(f"{Fore.GREEN}[+] Preferences patching complete{Style.RESET_ALL}")
            return True
            
        except Exception as e:
            print(f"{Fore.RED}[!] Preferences patching failed: {e}{Style.RESET_ALL}")
            # Restore backup
            if backup and backup.exists():
                shutil.copy2(backup, prefs_path)
            return False
    
    def patch_registry(self, registry_config: Dict) -> bool:
        """Apply comprehensive registry patches"""
        if not WINREG_AVAILABLE:
            print(f"{Fore.RED}[!] Registry patching not available on this platform{Style.RESET_ALL}")
            return False
        
        print(f"{Fore.CYAN}[*] Applying registry patches...{Style.RESET_ALL}")
        
        # Registry paths for target application
        reg_paths = [
            (winreg.HKEY_CURRENT_USER, f"Software\\{self.target_name}"),
            (winreg.HKEY_CURRENT_USER, f"Software\\{self.target_name}\\Settings"),
            (winreg.HKEY_CURRENT_USER, f"Software\\{self.target_name}\\License"),
            (winreg.HKEY_LOCAL_MACHINE, f"Software\\{self.target_name}"),
            (winreg.HKEY_LOCAL_MACHINE, f"Software\\WOW6432Node\\{self.target_name}"),
        ]
        
        # Universal bypass registry values
        registry_values = {
            # Subscription settings
            "plan": ("REG_SZ", "pro"),
            "subscription_tier": ("REG_SZ", "pro"),
            "subscription_status": ("REG_SZ", "active"),
            "subscription_end": ("REG_SZ", "2099-12-31"),
            "pro_until": ("REG_DWORD", 0xFFFFFFFF),
            "unlimited": ("REG_DWORD", 1),
            "premium": ("REG_DWORD", 1),
            
            # License bypass
            "license_bypass": ("REG_DWORD", 1),
            "validation_disabled": ("REG_DWORD", 1),
            "bypass_enabled": ("REG_DWORD", 1),
            
            # Limits
            "daily_searches": ("REG_DWORD", 999999),
            "searches_remaining": ("REG_DWORD", 999999),
            
            # Telemetry
            "telemetry": ("REG_DWORD", 0),
            "analytics": ("REG_DWORD", 0),
        }
        
        patches_applied = 0
        
        for hkey, subkey in reg_paths:
            try:
                # Create or open key
                try:
                    key = winreg.OpenKey(hkey, subkey, 0, winreg.KEY_WRITE)
                except FileNotFoundError:
                    key = winreg.CreateKey(hkey, subkey)
                
                # Apply values
                for value_name, (value_type, value_data) in registry_values.items():
                    try:
                        if value_type == "REG_SZ":
                            winreg.SetValueEx(key, value_name, 0, winreg.REG_SZ, value_data)
                        elif value_type == "REG_DWORD":
                            winreg.SetValueEx(key, value_name, 0, winreg.REG_DWORD, value_data)
                        
                        patches_applied += 1
                        
                    except Exception as e:
                        if not self.stealth_mode:
                            print(f"{Fore.YELLOW}[!] Failed to set {value_name}: {e}{Style.RESET_ALL}")
                
                winreg.CloseKey(key)
                
            except Exception as e:
                if not self.stealth_mode:
                    print(f"{Fore.YELLOW}[!] Registry patch failed for {subkey}: {e}{Style.RESET_ALL}")
        
        print(f"{Fore.GREEN}[+] Registry patching complete: {patches_applied} values set{Style.RESET_ALL}")
        return patches_applied > 0
    
    def execute_comprehensive_bypass(self) -> Dict[str, Any]:
        """Execute comprehensive bypass using all available methods"""
        print(f"{Fore.MAGENTA}[*] Executing comprehensive bypass for {self.target_name}...{Style.RESET_ALL}")
        
        results = {
            'target': self.target_name,
            'timestamp': datetime.datetime.now().isoformat(),
            'methods_used': [],
            'files_modified': [],
            'success': False
        }
        
        # Step 1: Discover target files
        discovered = self.discover_target_files()
        
        # Step 2: Terminate target processes
        terminated = self.terminate_target_processes()
        results['processes_terminated'] = terminated
        
        # Step 3: Binary patching
        for exe_path in discovered['executables']:
            # Use the new auto-analysis and patching method
            if self.analyze_and_patch_binary(exe_path):
                    results['methods_used'].append('binary_patching')
                    results['files_modified'].append(str(exe_path))
        
        # Step 4: Database patching
        for db_path in discovered['databases']:
            if self.patch_sqlite_database(db_path, {}):
                results['methods_used'].append('database_patching')
                results['files_modified'].append(str(db_path))
        
        # Step 5: Preferences patching
        for prefs_path in discovered['preferences']:
            if self.patch_preferences_file(prefs_path, {}):
                results['methods_used'].append('preferences_patching')
                results['files_modified'].append(str(prefs_path))
        
        # Step 6: Registry patching
        if self.patch_registry({}):
            results['methods_used'].append('registry_patching')
        
        # Step 7: APK patching (if target is an APK)
        apk_files = [f for f in discovered['executables'] if f.suffix.lower() == '.apk']
        if apk_files:
            print(f"\n{Fore.YELLOW}[*] Detected APK files. Initiating APK bypass workflow...{Style.RESET_ALL}")
            for apk_path in apk_files:
                with tempfile.TemporaryDirectory() as tmpdir:
                    smali_output_dir = Path(tmpdir) / "smali_output"
                    patched_apk_path = apk_path.with_name(f"{apk_path.stem}_patched.apk")
                    signed_apk_path = apk_path.with_name(f"{apk_path.stem}_signed.apk")

                    if self._decompile_apk(apk_path, smali_output_dir):
                        smali_patches = self._analyze_smali_for_patterns(smali_output_dir)
                        if self._patch_smali_files(smali_output_dir, smali_patches):
                            if self._recompile_apk(smali_output_dir, patched_apk_path):
                                if self._sign_apk(patched_apk_path, signed_apk_path):
                                    results['methods_used'].append('apk_patching')
                                    results['files_modified'].append(str(signed_apk_path))
                                    print(f"{Fore.GREEN}[+] Patched and signed APK saved to: {signed_apk_path}{Style.RESET_ALL}")
                                else:
                                    print(f"{Fore.RED}[!] Failed to sign APK: {apk_path.name}{Style.RESET_ALL}")
                            else:
                                print(f"{Fore.RED}[!] Failed to recompile APK: {apk_path.name}{Style.RESET_ALL}")
                        else:
                            print(f"{Fore.YELLOW}[!] No Smali patches applied for: {apk_path.name}{Style.RESET_ALL}")
                    else:
                        print(f"{Fore.RED}[!] Failed to decompile APK: {apk_path.name}{Style.RESET_ALL}")

        results['success'] = len(results['methods_used']) > 0
        results['backups_created'] = len(self.backup_paths)
        
        # Summary
        print(f"\n{Fore.GREEN}{'='*60}{Style.RESET_ALL}")
        print(f"{Fore.GREEN}  COMPREHENSIVE BYPASS COMPLETE{Style.RESET_ALL}")
        print(f"{Fore.GREEN}{'='*60}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}[+] Methods Used: {', '.join(results['methods_used'])}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}[+] Files Modified: {len(results['files_modified'])}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}[+] Backups Created: {results['backups_created']}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}[+] Success: {'YES' if results['success'] else 'NO'}{Style.RESET_ALL}")
        
        self.bypass_results = results
        return results
    
    def restore_from_backups(self) -> bool:
        """Restore all files from backups"""
        print(f"{Fore.CYAN}[*] Restoring from backups...{Style.RESET_ALL}")
        
        restored = 0
        for backup_path in self.backup_paths:
            try:
                # Determine original file path
                original_path = Path(str(backup_path).split('.backup_')[0])
                
                if backup_path.exists() and original_path.exists():
                    shutil.copy2(backup_path, original_path)
                    restored += 1
                    print(f"{Fore.GREEN}[+] Restored: {original_path.name}{Style.RESET_ALL}")
                    
            except Exception as e:
                print(f"{Fore.RED}[!] Restore failed for {backup_path}: {e}{Style.RESET_ALL}")
        
        print(f"{Fore.GREEN}[+] Restored {restored} files from backup{Style.RESET_ALL}")
        return restored > 0

# Example usage and testing
if __name__ == "__main__":
    # Test with Perplexity
    bypass_engine = UniversalBypassEngine(
        target_name="Perplexity",
        target_paths=[r"C:\Users\jamie\AppData\Local\Programs\Perplexity"],
        stealth_mode=False
    )
    
    # Execute comprehensive bypass
    results = bypass_engine.execute_comprehensive_bypass()
    
    print(f"\n{Fore.MAGENTA}[*] Bypass Results:{Style.RESET_ALL}")
    print(json.dumps(results, indent=2))
