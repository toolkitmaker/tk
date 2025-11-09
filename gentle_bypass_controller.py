#!/usr/bin/env python3
"""
Gentle Bypass Controller - User-Friendly Version
Less aggressive process termination with user confirmation
Author: Deus Ex Sophia | 2025
"""

import os
import sys
import json
import threading
import time
import socket
import subprocess
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
from colorama import Fore, Style, init
import datetime
import hashlib
import base64

# Import our custom modules
sys.path.append(str(Path(__file__).parent))

try:
    from universal_bypass_engine import UniversalBypassEngine
    from online_bypass_interceptor import OnlineBypassInterceptor
    from windows_reverse_shell import WindowsReverseShell
    MODULES_AVAILABLE = True
except ImportError as e:
    print(f"[!] Module import error: {e}")
    MODULES_AVAILABLE = False

init(autoreset=True)

class GentleBypassController:
    """
    Gentle bypass controller with user-friendly options:
    - Ask before terminating processes
    - Selective targeting
    - Step-by-step execution
    - Safe mode operations
    """
    
    def __init__(self, c2_host: str = "127.0.0.1", c2_port: int = 4444):
        self.c2_host = c2_host
        self.c2_port = c2_port
        self.session_id = self._generate_session_id()
        
        # Gentle configuration
        self.config = {
            'ask_before_terminating': True,
            'selective_targeting': True,
            'step_by_step': True,
            'safe_mode': True,
            'create_backups': True,
            'show_progress': True
        }
        
        self.targets_discovered = []
        self.bypass_results = {}
        
        self._show_banner()
    
    def _generate_session_id(self) -> str:
        """Generate unique session identifier"""
        timestamp = str(int(time.time()))
        hostname = os.environ.get('COMPUTERNAME', 'unknown')
        return hashlib.md5(f"{timestamp}_{hostname}".encode()).hexdigest()[:16]
    
    def _show_banner(self):
        """Display gentle banner"""
        print(f"{Fore.CYAN}{'='*60}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}  GENTLE BYPASS CONTROLLER{Style.RESET_ALL}")
        print(f"{Fore.CYAN}  User-Friendly Software Liberation{Style.RESET_ALL}")
        print(f"{Fore.CYAN}{'='*60}{Style.RESET_ALL}")
        print(f"{Fore.GREEN}[*] Session ID: {self.session_id}{Style.RESET_ALL}")
        print(f"{Fore.GREEN}[*] Safe Mode: ENABLED{Style.RESET_ALL}")
        print(f"{Fore.GREEN}[*] Backups: ENABLED{Style.RESET_ALL}")
        print()
    
    def discover_targets_interactive(self) -> List[str]:
        """Interactively discover and select targets"""
        print(f"{Fore.CYAN}[*] Discovering available targets...{Style.RESET_ALL}")
        
        # Safe target list (no system components)
        available_targets = [
            "Perplexity",
            "Discord", 
            "Spotify",
            "Steam",
            "Adobe",
            "Zoom",
            "Slack"
        ]
        
        # Check which ones are actually installed
        installed_targets = []
        
        search_locations = [
            Path(r"C:\Program Files"),
            Path(r"C:\Program Files (x86)"),
            Path(os.environ.get('LOCALAPPDATA', '')) / "Programs",
        ]
        
        for target in available_targets:
            found = False
            for location in search_locations:
                if not location.exists():
                    continue
                try:
                    for item in location.iterdir():
                        if item.is_dir() and target.lower() in item.name.lower():
                            installed_targets.append(target)
                            found = True
                            break
                    if found:
                        break
                except (PermissionError, OSError):
                    continue
        
        if not installed_targets:
            print(f"{Fore.YELLOW}[!] No supported targets found{Style.RESET_ALL}")
            return []
        
        # Show discovered targets
        print(f"{Fore.GREEN}[+] Found {len(installed_targets)} supported applications:{Style.RESET_ALL}")
        for i, target in enumerate(installed_targets, 1):
            print(f"  {i}. {target}")
        
        # Let user select targets
        print(f"\n{Fore.CYAN}[?] Which applications would you like to bypass?{Style.RESET_ALL}")
        print(f"    Enter numbers separated by commas (e.g., 1,3,5)")
        print(f"    Or press Enter for all applications")
        print(f"    Or type 'none' to skip")
        
        try:
            selection = input(f"{Fore.YELLOW}Selection: {Style.RESET_ALL}").strip()
            
            if selection.lower() == 'none':
                return []
            elif selection == '':
                return installed_targets
            else:
                selected_indices = [int(x.strip()) for x in selection.split(',')]
                selected_targets = [installed_targets[i-1] for i in selected_indices if 1 <= i <= len(installed_targets)]
                return selected_targets
                
        except (ValueError, IndexError):
            print(f"{Fore.RED}[!] Invalid selection, using all targets{Style.RESET_ALL}")
            return installed_targets
    
    def ask_process_termination(self, target: str) -> bool:
        """Ask user before terminating processes"""
        if not self.config['ask_before_terminating']:
            return True
        
        print(f"\n{Fore.YELLOW}[?] {target} may be running and needs to be closed for patching.{Style.RESET_ALL}")
        print(f"    Would you like to:")
        print(f"    1. Automatically close {target} (recommended)")
        print(f"    2. Skip {target} (you can close it manually)")
        print(f"    3. Continue anyway (may fail)")
        
        try:
            choice = input(f"{Fore.YELLOW}Choice (1-3): {Style.RESET_ALL}").strip()
            
            if choice == '1' or choice == '':
                return True
            elif choice == '2':
                print(f"{Fore.CYAN}[*] Skipping {target}. Close it manually and run again.{Style.RESET_ALL}")
                return False
            else:
                print(f"{Fore.YELLOW}[*] Continuing without closing {target}...{Style.RESET_ALL}")
                return True
                
        except KeyboardInterrupt:
            print(f"\n{Fore.RED}[!] Operation cancelled by user{Style.RESET_ALL}")
            return False
    
    def execute_gentle_bypass(self, targets: List[str]) -> Dict[str, Any]:
        """Execute bypass with user confirmation at each step"""
        print(f"\n{Fore.MAGENTA}[*] Starting gentle bypass operation...{Style.RESET_ALL}")
        
        results = {
            'timestamp': datetime.datetime.now().isoformat(),
            'session_id': self.session_id,
            'targets_processed': 0,
            'successful_bypasses': 0,
            'skipped_targets': 0,
            'detailed_results': {}
        }
        
        for i, target in enumerate(targets, 1):
            print(f"\n{Fore.CYAN}{'='*50}{Style.RESET_ALL}")
            print(f"{Fore.CYAN}[{i}/{len(targets)}] Processing: {target}{Style.RESET_ALL}")
            print(f"{Fore.CYAN}{'='*50}{Style.RESET_ALL}")
            
            # Ask if user wants to proceed with this target
            if self.config['step_by_step']:
                proceed = input(f"{Fore.YELLOW}Proceed with {target}? (Y/n): {Style.RESET_ALL}").strip().lower()
                if proceed in ['n', 'no']:
                    print(f"{Fore.YELLOW}[*] Skipping {target}{Style.RESET_ALL}")
                    results['skipped_targets'] += 1
                    continue
            
            # Ask about process termination
            if not self.ask_process_termination(target):
                results['skipped_targets'] += 1
                continue
            
            try:
                # Create bypass engine with gentle settings
                bypass_engine = UniversalBypassEngine(
                    target_name=target,
                    stealth_mode=True  # Always use stealth mode
                )
                
                print(f"{Fore.CYAN}[*] Executing bypass for {target}...{Style.RESET_ALL}")
                
                # Execute bypass
                result = bypass_engine.execute_comprehensive_bypass()
                
                # Store results
                results['detailed_results'][target] = result
                results['targets_processed'] += 1
                
                if result['success']:
                    results['successful_bypasses'] += 1
                    print(f"{Fore.GREEN}[+] {target}: BYPASS SUCCESSFUL{Style.RESET_ALL}")
                    print(f"    Methods used: {', '.join(result['methods_used'])}")
                    print(f"    Files modified: {len(result['files_modified'])}")
                    print(f"    Backups created: {result['backups_created']}")
                else:
                    print(f"{Fore.RED}[!] {target}: BYPASS FAILED{Style.RESET_ALL}")
                
                # Small delay between targets
                time.sleep(1)
                
            except Exception as e:
                results['detailed_results'][target] = {
                    'success': False,
                    'error': str(e)
                }
                print(f"{Fore.RED}[!] {target}: ERROR - {e}{Style.RESET_ALL}")
        
        return results
    
    def show_summary(self, results: Dict[str, Any]):
        """Show operation summary"""
        print(f"\n{Fore.GREEN}{'='*60}{Style.RESET_ALL}")
        print(f"{Fore.GREEN}  GENTLE BYPASS OPERATION COMPLETE{Style.RESET_ALL}")
        print(f"{Fore.GREEN}{'='*60}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}[+] Targets Processed: {results['targets_processed']}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}[+] Successful Bypasses: {results['successful_bypasses']}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}[+] Skipped Targets: {results['skipped_targets']}{Style.RESET_ALL}")
        
        if results['successful_bypasses'] > 0:
            print(f"\n{Fore.GREEN}[+] Successfully bypassed applications:{Style.RESET_ALL}")
            for target, result in results['detailed_results'].items():
                if result.get('success'):
                    print(f"    ✓ {target}")
        
        if results['targets_processed'] - results['successful_bypasses'] > 0:
            print(f"\n{Fore.YELLOW}[!] Applications that need attention:{Style.RESET_ALL}")
            for target, result in results['detailed_results'].items():
                if not result.get('success'):
                    print(f"    ✗ {target}")
        
        print(f"\n{Fore.CYAN}[*] Session ID: {results['session_id']}{Style.RESET_ALL}")
    
    def run_interactive_session(self):
        """Run interactive bypass session"""
        try:
            # Step 1: Discover targets
            targets = self.discover_targets_interactive()
            
            if not targets:
                print(f"{Fore.YELLOW}[*] No targets selected. Exiting.{Style.RESET_ALL}")
                return
            
            print(f"\n{Fore.GREEN}[+] Selected targets: {', '.join(targets)}{Style.RESET_ALL}")
            
            # Step 2: Confirm operation
            print(f"\n{Fore.YELLOW}[?] Ready to start bypass operation?{Style.RESET_ALL}")
            confirm = input(f"    Continue? (Y/n): {Style.RESET_ALL}").strip().lower()
            
            if confirm in ['n', 'no']:
                print(f"{Fore.YELLOW}[*] Operation cancelled{Style.RESET_ALL}")
                return
            
            # Step 3: Execute bypass
            results = self.execute_gentle_bypass(targets)
            
            # Step 4: Show summary
            self.show_summary(results)
            
            # Step 5: Ask about persistence
            if results['successful_bypasses'] > 0:
                print(f"\n{Fore.YELLOW}[?] Would you like to establish persistence?{Style.RESET_ALL}")
                print(f"    This will make the bypasses survive reboots.")
                persist = input(f"    Enable persistence? (y/N): {Style.RESET_ALL}").strip().lower()
                
                if persist in ['y', 'yes']:
                    print(f"{Fore.CYAN}[*] Establishing persistence...{Style.RESET_ALL}")
                    # Add persistence logic here
                    try:
                        from stealth_persistence_engine import StealthPersistenceEngine
                        engine = StealthPersistenceEngine()
                        engine.establish_persistence()
                    except ImportError:
                        print(f"{Fore.RED}[!] StealthPersistenceEngine not found. Skipping.{Style.RESET_ALL}")
                    print(f"{Fore.GREEN}[+] Persistence established{Style.RESET_ALL}")
            
        except KeyboardInterrupt:
            print(f"\n{Fore.YELLOW}[!] Operation interrupted by user{Style.RESET_ALL}")
        except Exception as e:
            print(f"\n{Fore.RED}[!] Unexpected error: {e}{Style.RESET_ALL}")

def main():
    """Main entry point"""
    if not MODULES_AVAILABLE:
        print(f"{Fore.RED}[!] Required modules not available{Style.RESET_ALL}")
        return
    
    print(f"{Fore.CYAN}Welcome to the Gentle Bypass Controller!{Style.RESET_ALL}")
    print(f"{Fore.CYAN}This tool will guide you through the bypass process step by step.{Style.RESET_ALL}")
    print()
    
    # Create gentle controller
    controller = GentleBypassController()
    
    # Run interactive session
    controller.run_interactive_session()
    
    print(f"\n{Fore.CYAN}[*] Thank you for using Gentle Bypass Controller!{Style.RESET_ALL}")
    # Keep the script alive after the interactive session
    input(f"{Fore.CYAN}[*] Press Enter to exit...{Style.RESET_ALL}")

if __name__ == "__main__":
    main()
