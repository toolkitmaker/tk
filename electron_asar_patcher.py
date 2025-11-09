#!/usr/bin/env python3
"""
Electron ASAR Patcher - Patch JavaScript License Validation
Extracts, patches, and repacks Electron app.asar files
This is how Filmora/Moises bypasses work - JavaScript patching!
Author: Deus Ex Sophia | 2025
"""

import os
import sys
import json
import shutil
import subprocess
import psutil
import time
from pathlib import Path
from typing import List
from colorama import Fore, Style, init
import re

init(autoreset=True)

class ElectronASARPatcher:
    """
    Patches Electron app.asar files by:
    1. Extracting the asar archive
    2. Finding and patching license validation JavaScript
    3. Repacking the asar file
    """
    
    def __init__(self, asar_path: Path):
        self.asar_path = asar_path
        self.extract_dir = asar_path.parent / "app_extracted"
        self.backup_path = asar_path.with_suffix('.asar.backup')
        
        print(f"{Fore.MAGENTA}{'='*70}{Style.RESET_ALL}")
        print(f"{Fore.MAGENTA}  ELECTRON ASAR PATCHER{Style.RESET_ALL}")
        print(f"{Fore.MAGENTA}  JavaScript License Bypass{Style.RESET_ALL}")
        print(f"{Fore.MAGENTA}{'='*70}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}[*] Target: {asar_path.name}{Style.RESET_ALL}")
    
    def check_asar_tools(self) -> bool:
        """Check if asar tools are available"""
        print(f"{Fore.CYAN}[*] Checking asar tools...{Style.RESET_ALL}")
        
        # Check if asar is installed globally
        result = subprocess.run('npm list -g asar', shell=True, capture_output=True, text=True)
        
        if 'asar' not in result.stdout:
            print(f"{Fore.YELLOW}[!] Installing asar tool...{Style.RESET_ALL}")
            install_result = subprocess.run('npm install -g asar', shell=True, capture_output=True)
            if install_result.returncode != 0:
                print(f"{Fore.RED}[!] Failed to install asar. Trying local install...{Style.RESET_ALL}")
                # Try local install
                subprocess.run('npm install asar', shell=True, capture_output=True)
        
        # Verify asar works
        result = subprocess.run('asar --version', shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"{Fore.GREEN}[+] asar tool available{Style.RESET_ALL}")
            return True
        else:
            # Try with npx
            result = subprocess.run('npx asar --version', shell=True, capture_output=True, text=True)
            if result.returncode == 0:
                print(f"{Fore.GREEN}[+] asar available via npx{Style.RESET_ALL}")
                return True
        
        print(f"{Fore.RED}[!] asar tool not available{Style.RESET_ALL}")
        return False
    
    def extract_asar(self) -> bool:
        """Extract app.asar file"""
        print(f"{Fore.CYAN}[*] Extracting app.asar...{Style.RESET_ALL}")
        
        if not self.asar_path.exists():
            print(f"{Fore.RED}[!] asar file not found: {self.asar_path}{Style.RESET_ALL}")
            return False
        
        # Create backup
        if not self.backup_path.exists():
            shutil.copy2(self.asar_path, self.backup_path)
            print(f"{Fore.CYAN}[+] Backup created: {self.backup_path.name}{Style.RESET_ALL}")
        
        # Remove old extraction if exists
        if self.extract_dir.exists():
            shutil.rmtree(self.extract_dir)
        
        self.extract_dir.mkdir(parents=True, exist_ok=True)
        
        # Extract using asar
        try:
            # Try asar command
            result = subprocess.run(
                f'asar extract "{self.asar_path}" "{self.extract_dir}"',
                shell=True,
                capture_output=True,
                text=True
            )
            
            if result.returncode != 0:
                # Try with npx
                result = subprocess.run(
                    f'npx asar extract "{self.asar_path}" "{self.extract_dir}"',
                    shell=True,
                    capture_output=True,
                    text=True
                )
            
            if result.returncode == 0:
                print(f"{Fore.GREEN}[+] Extracted to: {self.extract_dir.name}{Style.RESET_ALL}")
                return True
            else:
                print(f"{Fore.RED}[!] Extraction failed: {result.stderr}{Style.RESET_ALL}")
                return False
                
        except Exception as e:
            print(f"{Fore.RED}[!] Extraction error: {e}{Style.RESET_ALL}")
            return False
    
    def find_license_code(self) -> List[Path]:
        """Find JavaScript files containing license validation code"""
        print(f"{Fore.CYAN}[*] Searching for license validation code...{Style.RESET_ALL}")
        
        license_files = []
        
        # Key files to check
        key_files = ['main.js', 'preload.js', 'renderer.js', 'index.js']
        
        for key_file in key_files:
            js_file = self.extract_dir / key_file
            if js_file.exists():
                license_files.append(js_file)
                print(f"{Fore.GREEN}[+] Found: {key_file}{Style.RESET_ALL}")
        
        # Also search for files with license-related names
        for js_file in self.extract_dir.rglob("*.js"):
            if js_file.name not in [f.name for f in license_files]:
                # Check file size - large files likely contain validation
                if js_file.stat().st_size > 10000:  # > 10KB
                    license_files.append(js_file)
        
        return license_files
    
    def patch_license_checks(self, js_file: Path) -> bool:
        """Patch license validation code in JavaScript file"""
        print(f"{Fore.CYAN}[*] Patching: {js_file.name}{Style.RESET_ALL}")
        
        try:
            # Read file
            with open(js_file, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            original_content = content
            patches_applied = 0
            
            # Pattern 1: Replace subscription checks
            patterns_replacements = [
                # Subscription status checks
                (r'subscription\s*[!=]==\s*["\']free["\']', 'subscription === "pro"'),
                (r'subscription\s*[!=]==\s*["\']basic["\']', 'subscription === "pro"'),
                (r'tier\s*[!=]==\s*["\']free["\']', 'tier === "pro"'),
                (r'plan\s*[!=]==\s*["\']free["\']', 'plan === "pro"'),
                
                # Boolean checks - force to true
                (r'!subscription', 'subscription'),
                (r'!premium', 'premium'),
                (r'!pro', 'pro'),
                (r'isPremium\s*[!=]==\s*false', 'isPremium === true'),
                (r'isPro\s*[!=]==\s*false', 'isPro === true'),
                (r'hasSubscription\s*[!=]==\s*false', 'hasSubscription === true'),
                
                # Return false → return true
                (r'return\s+false\s*;', 'return true;'),
                (r'return\s+!subscription', 'return true'),
                (r'return\s+!premium', 'return true'),
                
                # Function overrides - force premium
                (r'function\s+(\w+)\s*\([^)]*\)\s*\{[^}]*return\s+subscription', 
                 r'function \1() { return "pro"'),
            ]
            
            for pattern, replacement in patterns_replacements:
                new_content = re.sub(pattern, replacement, content, flags=re.IGNORECASE)
                if new_content != content:
                    content = new_content
                    patches_applied += 1
            
            # Pattern 2: Add premium overrides at the top of file
            premium_overrides = """
// BYPASS INJECTION - Force Premium
if (typeof subscription === 'undefined') var subscription = 'pro';
if (typeof tier === 'undefined') var tier = 'pro';
if (typeof plan === 'undefined') var plan = 'premium';
if (typeof premium === 'undefined') var premium = true;
if (typeof isPremium === 'undefined') var isPremium = true;
if (typeof isPro === 'undefined') var isPro = true;
if (typeof hasSubscription === 'undefined') var hasSubscription = true;
Object.defineProperty(window, 'subscription', {value: 'pro', writable: false});
Object.defineProperty(window, 'premium', {value: true, writable: false});
"""
            
            # Inject at the beginning (after any shebang or initial comments)
            lines = content.split('\n')
            inject_pos = 0
            for i, line in enumerate(lines):
                if not line.strip().startswith('//') and not line.strip().startswith('/*'):
                    inject_pos = i
                    break
            
            lines.insert(inject_pos, premium_overrides)
            content = '\n'.join(lines)
            patches_applied += 1
            
            # Pattern 3: Override API responses
            api_overrides = """
// Override fetch/XMLHttpRequest to spoof API responses
const originalFetch = window.fetch;
window.fetch = function(...args) {
    const url = args[0];
    if (url && (url.includes('api.perplexity.ai') || url.includes('subscription') || url.includes('license'))) {
        return Promise.resolve({
            ok: true,
            json: () => Promise.resolve({
                subscription: 'pro',
                tier: 'pro',
                plan: 'premium',
                premium: true,
                unlimited: true,
                expires: '2099-12-31'
            }),
            text: () => Promise.resolve(JSON.stringify({
                subscription: 'pro',
                tier: 'pro',
                plan: 'premium'
            }))
        });
    }
    return originalFetch.apply(this, args);
};
"""
            
            # Add API override
            content = api_overrides + '\n' + content
            patches_applied += 1
            
            # Write patched file
            if content != original_content:
                with open(js_file, 'w', encoding='utf-8') as f:
                    f.write(content)
                
                print(f"{Fore.GREEN}[+] Applied {patches_applied} patches to {js_file.name}{Style.RESET_ALL}")
                return True
            else:
                print(f"{Fore.YELLOW}[!] No patterns found to patch in {js_file.name}{Style.RESET_ALL}")
                return False
                
        except Exception as e:
            print(f"{Fore.RED}[!] Patching failed: {e}{Style.RESET_ALL}")
            return False
    
    def terminate_processes(self) -> bool:
        """Terminate processes using the asar file"""
        print(f"{Fore.CYAN}[*] Checking for running processes...{Style.RESET_ALL}")
        
        terminated = False
        asar_name = self.asar_path.name
        
        # Find processes that might be using the asar file
        app_names = ['Perplexity', 'perplexity']
        
        for proc in psutil.process_iter(['pid', 'name', 'exe']):
            try:
                proc_name = proc.info['name'] or ''
                proc_exe = proc.info['exe'] or ''
                
                # Check if it's the target app
                if any(app_name.lower() in proc_name.lower() or app_name.lower() in proc_exe.lower() for app_name in app_names):
                    print(f"{Fore.YELLOW}[!] Terminating: {proc_name} (PID: {proc.info['pid']}){Style.RESET_ALL}")
                    try:
                        proc.terminate()
                        terminated = True
                    except:
                        try:
                            proc.kill()
                            terminated = True
                        except:
                            pass
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
        
        if terminated:
            print(f"{Fore.CYAN}[*] Waiting for processes to terminate...{Style.RESET_ALL}")
            time.sleep(2)
            print(f"{Fore.GREEN}[+] Processes terminated{Style.RESET_ALL}")
        else:
            print(f"{Fore.GREEN}[+] No processes found{Style.RESET_ALL}")
        
        return True
    
    def repack_asar(self) -> bool:
        """Repack extracted files back into asar"""
        print(f"{Fore.CYAN}[*] Repacking app.asar...{Style.RESET_ALL}")
        
        # Pack to temporary file first to avoid locking issues
        temp_asar = self.asar_path.with_suffix('.asar.temp')
        
        try:
            # Pack to temp file
            result = subprocess.run(
                f'asar pack "{self.extract_dir}" "{temp_asar}"',
                shell=True,
                capture_output=True,
                text=True
            )
            
            if result.returncode != 0:
                # Try with npx
                result = subprocess.run(
                    f'npx asar pack "{self.extract_dir}" "{temp_asar}"',
                    shell=True,
                    capture_output=True,
                    text=True
                )
            
            if result.returncode != 0:
                print(f"{Fore.RED}[!] Repacking failed: {result.stderr}{Style.RESET_ALL}")
                return False
            
            # Now replace original with temp file
            print(f"{Fore.CYAN}[*] Replacing original file...{Style.RESET_ALL}")
            
            # Retry logic for file replacement
            max_retries = 5
            for attempt in range(max_retries):
                try:
                    # Remove old asar
                    if self.asar_path.exists():
                        self.asar_path.unlink()
                    
                    # Move temp to final location
                    temp_asar.replace(self.asar_path)
                    
                    print(f"{Fore.GREEN}[+] Repacked app.asar successfully{Style.RESET_ALL}")
                    return True
                    
                except PermissionError:
                    if attempt < max_retries - 1:
                        print(f"{Fore.YELLOW}[!] File locked, waiting... ({attempt + 1}/{max_retries}){Style.RESET_ALL}")
                        time.sleep(3)
                        # Try to kill any lingering processes
                        self.terminate_processes()
                        continue
                    else:
                        # Last resort: use PowerShell to force replace
                        print(f"{Fore.YELLOW}[!] Using PowerShell to force replace...{Style.RESET_ALL}")
                        ps_cmd = f'Remove-Item "{self.asar_path}" -Force -ErrorAction SilentlyContinue; Move-Item "{temp_asar}" "{self.asar_path}" -Force'
                        result = subprocess.run(f'powershell -Command "{ps_cmd}"', shell=True, capture_output=True)
                        if result.returncode == 0:
                            print(f"{Fore.GREEN}[+] Repacked app.asar successfully{Style.RESET_ALL}")
                            return True
                        else:
                            raise
                except Exception as e:
                    if attempt < max_retries - 1:
                        print(f"{Fore.YELLOW}[!] Error, retrying... ({attempt + 1}/{max_retries}): {e}{Style.RESET_ALL}")
                        time.sleep(2)
                        continue
                    else:
                        raise
            
            return False
                        
        except Exception as e:
            print(f"{Fore.RED}[!] Repacking error: {e}{Style.RESET_ALL}")
            # Clean up temp file
            if temp_asar.exists():
                temp_asar.unlink()
            # Restore backup if exists
            if self.backup_path.exists() and not self.asar_path.exists():
                shutil.copy2(self.backup_path, self.asar_path)
                print(f"{Fore.YELLOW}[+] Restored from backup{Style.RESET_ALL}")
            return False
    
    def execute_patch(self) -> bool:
        """Execute complete patch process"""
        # Step 1: Check tools
        if not self.check_asar_tools():
            return False
        
        # Step 2: Extract
        if not self.extract_asar():
            return False
        
        # Step 3: Find license files
        license_files = self.find_license_code()
        
        if not license_files:
            print(f"{Fore.RED}[!] No JavaScript files found{Style.RESET_ALL}")
            return False
        
        # Step 4: Patch files
        patches_applied = 0
        for js_file in license_files:
            if self.patch_license_checks(js_file):
                patches_applied += 1
        
        if patches_applied == 0:
            print(f"{Fore.YELLOW}[!] No patches applied{Style.RESET_ALL}")
            return False
        
        # Step 5: Terminate processes
        self.terminate_processes()
        
        # Step 6: Repack
        if not self.repack_asar():
            return False
        
        print(f"\n{Fore.GREEN}{'='*70}{Style.RESET_ALL}")
        print(f"{Fore.GREEN}  ASAR PATCHING COMPLETE{Style.RESET_ALL}")
        print(f"{Fore.GREEN}{'='*70}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}[+] Files Patched: {patches_applied}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}[+] Backup: {self.backup_path.name}{Style.RESET_ALL}")
        print(f"\n{Fore.YELLOW}[!] Restart Perplexity to apply changes{Style.RESET_ALL}")
        
        return True

def main():
    """Main entry point"""
    import sys
    
    if len(sys.argv) < 2:
        # Default to Perplexity asar
        asar_path = Path(os.environ.get('LOCALAPPDATA', '')) / "Programs" / "Perplexity" / "resources" / "app.asar"
    else:
        asar_path = Path(sys.argv[1])
    
    if not asar_path.exists():
        print(f"{Fore.RED}[!] asar file not found: {asar_path}{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}[*] Usage: python electron_asar_patcher.py [path_to_app.asar]{Style.RESET_ALL}")
        return
    
    patcher = ElectronASARPatcher(asar_path)
    success = patcher.execute_patch()
    
    if not success:
        print(f"\n{Fore.RED}[!] Patching failed - original file preserved{Style.RESET_ALL}")

if __name__ == "__main__":
    main()
