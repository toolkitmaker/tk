#!/usr/bin/env python3
"""
Targeted Registry Bypass - Filmora-Style Technique
Uses specific registry keys like Filmora does (no network needed)
Author: Deus Ex Sophia | 2025
"""

import os
import sys
import json
import winreg
import shutil
import base64
from pathlib import Path
from colorama import Fore, Style, init
import datetime

init(autoreset=True)

class TargetedRegistryBypass:
    """
    Targeted bypass using Filmora-style registry manipulation
    Sets specific registry keys that applications check locally
    """
    
    def __init__(self, target_name: str):
        self.target_name = target_name
        
        print(f"{Fore.MAGENTA}{'='*70}{Style.RESET_ALL}")
        print(f"{Fore.MAGENTA}  TARGETED REGISTRY BYPASS - {target_name.upper()}{Style.RESET_ALL}")
        print(f"{Fore.MAGENTA}  Filmora-Style Technique (No Network Required){Style.RESET_ALL}")
        print(f"{Fore.MAGENTA}{'='*70}{Style.RESET_ALL}")
    
    def bypass_perplexity_registry(self) -> bool:
        """Bypass Perplexity using Filmora-style registry keys"""
        print(f"{Fore.CYAN}[*] Applying Filmora-style registry bypass to Perplexity...{Style.RESET_ALL}")
        
        try:
            # Create registry key structure like Filmora
            reg_paths = [
                r"Software\Perplexity",
                r"Software\Perplexity\License",
                r"Software\Perplexity\Settings",
            ]
            
            success = False
            
            for reg_path in reg_paths:
                try:
                    key = winreg.CreateKey(winreg.HKEY_CURRENT_USER, reg_path)
                    
                    # Filmora-style keys adapted for Perplexity
                    registry_values = {
                        # License status (like Filmora's Licensed=1)
                        'Licensed': (winreg.REG_DWORD, 1),
                        'HasLicense': (winreg.REG_DWORD, 1),
                        'LicenseStatus': (winreg.REG_DWORD, 1),
                        'IsTrial': (winreg.REG_DWORD, 0),
                        'TrialMode': (winreg.REG_DWORD, 0),
                        
                        # License type (like Filmora's LicenseType=Premium)
                        'LicenseType': (winreg.REG_SZ, 'Premium'),
                        'SubscriptionTier': (winreg.REG_SZ, 'Pro'),
                        'Plan': (winreg.REG_SZ, 'Premium'),
                        'Tier': (winreg.REG_SZ, 'Pro'),
                        
                        # Expiry (like Filmora's LicenseExpiry=2099-12-31)
                        'LicenseExpiry': (winreg.REG_SZ, '2099-12-31'),
                        'SubscriptionEnd': (winreg.REG_SZ, '2099-12-31'),
                        'TrialEndDate': (winreg.REG_SZ, '2099-12-31'),
                        'Expires': (winreg.REG_SZ, '2099-12-31'),
                        
                        # Trial days (like Filmora's TrialDays=9999)
                        'TrialDays': (winreg.REG_DWORD, 9999),
                        'DaysRemaining': (winreg.REG_DWORD, 9999),
                        
                        # Premium flags
                        'Premium': (winreg.REG_DWORD, 1),
                        'Pro': (winreg.REG_DWORD, 1),
                        'Unlimited': (winreg.REG_DWORD, 1),
                        
                        # Search limits
                        'DailySearches': (winreg.REG_DWORD, 999999),
                        'SearchesRemaining': (winreg.REG_DWORD, 999999),
                        'SearchesLimit': (winreg.REG_DWORD, 999999),
                    }
                    
                    for name, (reg_type, value) in registry_values.items():
                        try:
                            if reg_type == winreg.REG_DWORD:
                                winreg.SetValueEx(key, name, 0, winreg.REG_DWORD, value)
                            else:
                                winreg.SetValueEx(key, name, 0, winreg.REG_SZ, str(value))
                            success = True
                        except Exception as e:
                            pass
                    
                    winreg.CloseKey(key)
                    
                except Exception as e:
                    continue
            
            if success:
                print(f"{Fore.GREEN}[+] Perplexity registry bypass applied (Filmora-style){Style.RESET_ALL}")
            
            return success
            
        except Exception as e:
            print(f"{Fore.RED}[!] Registry bypass failed: {e}{Style.RESET_ALL}")
            return False
    
    def bypass_steam_registry(self) -> bool:
        """Bypass Steam using Filmora-style registry keys"""
        print(f"{Fore.CYAN}[*] Applying Filmora-style registry bypass to Steam...{Style.RESET_ALL}")
        
        try:
            reg_paths = [
                r"Software\Valve\Steam",
                r"Software\Valve\Steam\Settings",
            ]
            
            success = False
            
            for reg_path in reg_paths:
                try:
                    key = winreg.CreateKey(winreg.HKEY_CURRENT_USER, reg_path)
                    
                    registry_values = {
                        'Licensed': (winreg.REG_DWORD, 1),
                        'HasLicense': (winreg.REG_DWORD, 1),
                        'LicenseType': (winreg.REG_SZ, 'Premium'),
                        'Premium': (winreg.REG_DWORD, 1),
                        'Pro': (winreg.REG_DWORD, 1),
                        'LicenseExpiry': (winreg.REG_SZ, '2099-12-31'),
                        'IsTrial': (winreg.REG_DWORD, 0),
                        'TrialMode': (winreg.REG_DWORD, 0),
                    }
                    
                    for name, (reg_type, value) in registry_values.items():
                        try:
                            if reg_type == winreg.REG_DWORD:
                                winreg.SetValueEx(key, name, 0, winreg.REG_DWORD, value)
                            else:
                                winreg.SetValueEx(key, name, 0, winreg.REG_SZ, str(value))
                            success = True
                        except:
                            pass
                    
                    winreg.CloseKey(key)
                    
                except:
                    continue
            
            if success:
                print(f"{Fore.GREEN}[+] Steam registry bypass applied (Filmora-style){Style.RESET_ALL}")
            
            return success
            
        except Exception as e:
            print(f"{Fore.RED}[!] Registry bypass failed: {e}{Style.RESET_ALL}")
            return False
    
    def bypass_adobe_registry(self) -> bool:
        """Bypass Adobe using Filmora-style registry keys"""
        print(f"{Fore.CYAN}[*] Applying Filmora-style registry bypass to Adobe...{Style.RESET_ALL}")
        
        try:
            reg_paths = [
                r"Software\Adobe",
                r"Software\Adobe\Adobe Creative Cloud",
                r"Software\Adobe\Settings",
            ]
            
            success = False
            
            for reg_path in reg_paths:
                try:
                    key = winreg.CreateKey(winreg.HKEY_CURRENT_USER, reg_path)
                    
                    registry_values = {
                        'Licensed': (winreg.REG_DWORD, 1),
                        'HasLicense': (winreg.REG_DWORD, 1),
                        'LicenseStatus': (winreg.REG_DWORD, 1),
                        'LicenseType': (winreg.REG_SZ, 'Premium'),
                        'SubscriptionTier': (winreg.REG_SZ, 'Pro'),
                        'LicenseExpiry': (winreg.REG_SZ, '2099-12-31'),
                        'IsTrial': (winreg.REG_DWORD, 0),
                        'TrialMode': (winreg.REG_DWORD, 0),
                        'Premium': (winreg.REG_DWORD, 1),
                        'Pro': (winreg.REG_DWORD, 1),
                    }
                    
                    for name, (reg_type, value) in registry_values.items():
                        try:
                            if reg_type == winreg.REG_DWORD:
                                winreg.SetValueEx(key, name, 0, winreg.REG_DWORD, value)
                            else:
                                winreg.SetValueEx(key, name, 0, winreg.REG_SZ, str(value))
                            success = True
                        except:
                            pass
                    
                    winreg.CloseKey(key)
                    
                except:
                    continue
            
            if success:
                print(f"{Fore.GREEN}[+] Adobe registry bypass applied (Filmora-style){Style.RESET_ALL}")
            
            return success
            
        except Exception as e:
            print(f"{Fore.RED}[!] Registry bypass failed: {e}{Style.RESET_ALL}")
            return False
    
    def execute_bypass(self) -> bool:
        """Execute targeted registry bypass"""
        target_lower = self.target_name.lower()
        
        if target_lower == "perplexity":
            return self.bypass_perplexity_registry()
        elif target_lower == "steam":
            return self.bypass_steam_registry()
        elif target_lower == "adobe":
            return self.bypass_adobe_registry()
        else:
            print(f"{Fore.YELLOW}[!] No bypass for {self.target_name}{Style.RESET_ALL}")
            return False

def main():
    """Main entry point"""
    import sys
    
    if len(sys.argv) < 2:
        print(f"{Fore.RED}[!] Usage: python targeted_registry_bypass.py <target_name>{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}[*] Example: python targeted_registry_bypass.py Perplexity{Style.RESET_ALL}")
        return
    
    target_name = sys.argv[1]
    
    bypass = TargetedRegistryBypass(target_name)
    success = bypass.execute_bypass()
    
    if success:
        print(f"\n{Fore.GREEN}{'='*70}{Style.RESET_ALL}")
        print(f"{Fore.GREEN}  BYPASS APPLIED SUCCESSFULLY{Style.RESET_ALL}")
        print(f"{Fore.GREEN}{'='*70}{Style.RESET_ALL}")
        print(f"\n{Fore.YELLOW}[!] Restart {target_name} to apply changes{Style.RESET_ALL}")
        print(f"{Fore.CYAN}[*] This uses the same technique as Filmora (registry keys){Style.RESET_ALL}")
        print(f"{Fore.CYAN}[*] No network interception required{Style.RESET_ALL}")
    else:
        print(f"\n{Fore.RED}[!] Bypass failed - may need additional methods{Style.RESET_ALL}")

if __name__ == "__main__":
    main()
