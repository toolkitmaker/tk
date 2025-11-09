#!/usr/bin/env python3
"""
CROSS-PLATFORM OS ABSTRACTION LAYER
Unified interface for Windows, Linux, and macOS operations

Replaces platform-specific code (winreg, taskkill) with unified API
Enables autonomous operation on any platform

Author: Deus Ex Sophia | 2025
"""

import os
import sys
import subprocess
import platform
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple
from enum import Enum

try:
    from colorama import Fore, Style, init
    init(autoreset=True)
except ImportError:
    class _NoColor:
        def __getattr__(self, name): return ''
    Fore = Style = _NoColor()

class Platform(Enum):
    """Supported platforms"""
    WINDOWS = 'win32'
    LINUX = 'linux'
    MACOS = 'darwin'
    UNKNOWN = 'unknown'

class PersistenceMethod(Enum):
    """Persistence methods"""
    REGISTRY = 'registry'
    STARTUP_FOLDER = 'startup_folder'
    SCHEDULED_TASK = 'scheduled_task'
    SYSTEMD_SERVICE = 'systemd_service'
    LAUNCHD_PLIST = 'launchd_plist'
    CRON_JOB = 'cron_job'

class OSAbstractionLayer:
    """
    Cross-platform OS abstraction layer
    Provides unified API for Windows, Linux, and macOS operations
    """
    
    def __init__(self):
        self.platform = self._detect_platform()
        self.is_admin = self._check_admin()
        
        print(f"{Fore.GREEN}[+] OS Abstraction Layer initialized ({self.platform.value}){Style.RESET_ALL}")
        if self.is_admin:
            print(f"{Fore.CYAN}[*] Running with elevated privileges{Style.RESET_ALL}")
    
    def _detect_platform(self) -> Platform:
        """Detect current platform"""
        system = sys.platform
        if system == 'win32':
            return Platform.WINDOWS
        elif system.startswith('linux'):
            return Platform.LINUX
        elif system == 'darwin':
            return Platform.MACOS
        else:
            return Platform.UNKNOWN
    
    def _check_admin(self) -> bool:
        """Check if running with administrator/root privileges"""
        if self.platform == Platform.WINDOWS:
            try:
                import ctypes
                return ctypes.windll.shell32.IsUserAnAdmin() != 0
            except:
                return False
        elif self.platform in [Platform.LINUX, Platform.MACOS]:
            return os.geteuid() == 0
        return False
    
    def terminate_process(self, process_name: str) -> bool:
        """
        Terminate process by name (cross-platform)
        
        Args:
            process_name: Name of process to terminate
            
        Returns:
            True if successful
        """
        try:
            if self.platform == Platform.WINDOWS:
                result = subprocess.run(
                    ['taskkill', '/F', '/IM', process_name],
                    capture_output=True,
                    timeout=10
                )
                return result.returncode == 0
            elif self.platform == Platform.LINUX:
                result = subprocess.run(
                    ['pkill', '-9', process_name],
                    capture_output=True,
                    timeout=10
                )
                return result.returncode == 0
            elif self.platform == Platform.MACOS:
                result = subprocess.run(
                    ['killall', '-9', process_name],
                    capture_output=True,
                    timeout=10
                )
                return result.returncode == 0
        except Exception as e:
            print(f"{Fore.RED}[!] Failed to terminate {process_name}: {e}{Style.RESET_ALL}")
            return False
        return False
    
    def install_persistence(
        self,
        script_path: Path,
        method: Optional[PersistenceMethod] = None
    ) -> Tuple[bool, Dict[str, Any]]:
        """
        Install persistence mechanism (cross-platform)
        
        Args:
            script_path: Path to script to run on startup
            method: Specific method to use (None = auto-select)
            
        Returns:
            (success, rollback_info)
        """
        rollback_info = {
            'method': None,
            'command': None,
            'platform': self.platform.value
        }
        
        if method is None:
            # Auto-select best method for platform
            if self.platform == Platform.WINDOWS:
                method = PersistenceMethod.REGISTRY if self.is_admin else PersistenceMethod.STARTUP_FOLDER
            elif self.platform == Platform.LINUX:
                method = PersistenceMethod.SYSTEMD_SERVICE if self.is_admin else PersistenceMethod.CRON_JOB
            elif self.platform == Platform.MACOS:
                method = PersistenceMethod.LAUNCHD_PLIST
        
        try:
            if self.platform == Platform.WINDOWS:
                return self._install_windows_persistence(script_path, method, rollback_info)
            elif self.platform == Platform.LINUX:
                return self._install_linux_persistence(script_path, method, rollback_info)
            elif self.platform == Platform.MACOS:
                return self._install_macos_persistence(script_path, method, rollback_info)
        except Exception as e:
            print(f"{Fore.RED}[!] Persistence installation failed: {e}{Style.RESET_ALL}")
            return False, rollback_info
        
        return False, rollback_info
    
    def _install_windows_persistence(
        self,
        script_path: Path,
        method: PersistenceMethod,
        rollback_info: Dict[str, Any]
    ) -> Tuple[bool, Dict[str, Any]]:
        """Install Windows persistence"""
        import winreg
        import random
        import string
        
        script_cmd = f'python "{script_path}" --service'
        
        if method == PersistenceMethod.REGISTRY:
            try:
                key_name = ''.join(random.choices(string.ascii_letters + string.digits, k=10))
                key = winreg.OpenKey(
                    winreg.HKEY_CURRENT_USER,
                    r"Software\Microsoft\Windows\CurrentVersion\Run",
                    0,
                    winreg.KEY_WRITE
                )
                winreg.SetValueEx(key, key_name, 0, winreg.REG_SZ, script_cmd)
                winreg.CloseKey(key)
                
                rollback_info['method'] = 'registry'
                rollback_info['command'] = f'reg delete HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Run /v {key_name} /f'
                rollback_info['key_name'] = key_name
                return True, rollback_info
            except Exception as e:
                print(f"{Fore.YELLOW}[!] Registry persistence failed: {e}{Style.RESET_ALL}")
        
        elif method == PersistenceMethod.STARTUP_FOLDER:
            try:
                startup_folder = Path(os.environ.get('APPDATA')) / "Microsoft" / "Windows" / "Start Menu" / "Programs" / "Startup"
                batch_file = startup_folder / f"startup_{random.randint(1000, 9999)}.bat"
                
                with open(batch_file, 'w') as f:
                    f.write(f'@echo off\n{script_cmd}')
                
                rollback_info['method'] = 'startup_folder'
                rollback_info['command'] = f'del "{batch_file}"'
                rollback_info['file_path'] = str(batch_file)
                return True, rollback_info
            except Exception as e:
                print(f"{Fore.YELLOW}[!] Startup folder persistence failed: {e}{Style.RESET_ALL}")
        
        elif method == PersistenceMethod.SCHEDULED_TASK:
            try:
                task_name = f"Task_{random.randint(1000, 9999)}"
                cmd = f'schtasks /create /tn "{task_name}" /tr "{script_cmd}" /sc onlogon /f'
                result = subprocess.run(cmd, shell=True, capture_output=True, timeout=10)
                
                if result.returncode == 0:
                    rollback_info['method'] = 'scheduled_task'
                    rollback_info['command'] = f'schtasks /delete /tn "{task_name}" /f'
                    rollback_info['task_name'] = task_name
                    return True, rollback_info
            except Exception as e:
                print(f"{Fore.YELLOW}[!] Scheduled task failed: {e}{Style.RESET_ALL}")
        
        return False, rollback_info
    
    def _install_linux_persistence(
        self,
        script_path: Path,
        method: PersistenceMethod,
        rollback_info: Dict[str, Any]
    ) -> Tuple[bool, Dict[str, Any]]:
        """Install Linux persistence"""
        import random
        
        script_cmd = f'python3 "{script_path}" --service'
        
        if method == PersistenceMethod.SYSTEMD_SERVICE:
            try:
                service_name = f"service_{random.randint(1000, 9999)}"
                service_file = Path(f"/etc/systemd/system/{service_name}.service")
                
                service_content = f"""[Unit]
Description={service_name}
After=network.target

[Service]
Type=simple
ExecStart={script_cmd}
Restart=always

[Install]
WantedBy=multi-user.target
"""
                
                with open(service_file, 'w') as f:
                    f.write(service_content)
                
                subprocess.run(['systemctl', 'daemon-reload'], check=True, timeout=10)
                subprocess.run(['systemctl', 'enable', service_name], check=True, timeout=10)
                subprocess.run(['systemctl', 'start', service_name], check=True, timeout=10)
                
                rollback_info['method'] = 'systemd_service'
                rollback_info['command'] = f'systemctl stop {service_name} && systemctl disable {service_name} && rm {service_file}'
                rollback_info['service_name'] = service_name
                return True, rollback_info
            except Exception as e:
                print(f"{Fore.YELLOW}[!] Systemd service failed: {e}{Style.RESET_ALL}")
        
        elif method == PersistenceMethod.CRON_JOB:
            try:
                cron_cmd = f"@reboot {script_cmd}\n"
                
                # Add to crontab
                result = subprocess.run(
                    ['crontab', '-l'],
                    capture_output=True,
                    text=True,
                    timeout=10
                )
                
                existing_crontab = result.stdout if result.returncode == 0 else ""
                new_crontab = existing_crontab + cron_cmd
                
                process = subprocess.Popen(
                    ['crontab', '-'],
                    stdin=subprocess.PIPE,
                    text=True,
                    timeout=10
                )
                process.communicate(input=new_crontab)
                
                rollback_info['method'] = 'cron_job'
                rollback_info['command'] = f'crontab -l | grep -v "{script_cmd}" | crontab -'
                return True, rollback_info
            except Exception as e:
                print(f"{Fore.YELLOW}[!] Cron job failed: {e}{Style.RESET_ALL}")
        
        return False, rollback_info
    
    def _install_macos_persistence(
        self,
        script_path: Path,
        method: PersistenceMethod,
        rollback_info: Dict[str, Any]
    ) -> Tuple[bool, Dict[str, Any]]:
        """Install macOS persistence"""
        import random
        
        script_cmd = f'python3 "{script_path}" --service'
        
        if method == PersistenceMethod.LAUNCHD_PLIST:
            try:
                plist_name = f"com.service.{random.randint(1000, 9999)}"
                plist_path = Path.home() / "Library" / "LaunchAgents" / f"{plist_name}.plist"
                
                plist_content = f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>{plist_name}</string>
    <key>ProgramArguments</key>
    <array>
        <string>python3</string>
        <string>{script_path}</string>
        <string>--service</string>
    </array>
    <key>RunAtLoad</key>
    <true/>
    <key>KeepAlive</key>
    <true/>
</dict>
</plist>
"""
                
                with open(plist_path, 'w') as f:
                    f.write(plist_content)
                
                subprocess.run(['launchctl', 'load', str(plist_path)], check=True, timeout=10)
                
                rollback_info['method'] = 'launchd_plist'
                rollback_info['command'] = f'launchctl unload {plist_path} && rm {plist_path}'
                rollback_info['plist_path'] = str(plist_path)
                return True, rollback_info
            except Exception as e:
                print(f"{Fore.YELLOW}[!] Launchd plist failed: {e}{Style.RESET_ALL}")
        
        return False, rollback_info
    
    def modify_hosts_file(self, entries: List[Tuple[str, str]]) -> Tuple[bool, Dict[str, Any]]:
        """
        Modify hosts file (cross-platform)
        
        Args:
            entries: List of (domain, ip) tuples
            
        Returns:
            (success, rollback_info)
        """
        rollback_info = {
            'platform': self.platform.value,
            'entries_added': entries,
            'backup_path': None
        }
        
        try:
            if self.platform == Platform.WINDOWS:
                hosts_file = Path(r"C:\Windows\System32\drivers\etc\hosts")
            elif self.platform == Platform.LINUX:
                hosts_file = Path("/etc/hosts")
            elif self.platform == Platform.MACOS:
                hosts_file = Path("/etc/hosts")
            else:
                return False, rollback_info
            
            # Backup hosts file
            backup_path = hosts_file.with_suffix(f'{hosts_file.suffix}.backup')
            import shutil
            shutil.copy2(hosts_file, backup_path)
            rollback_info['backup_path'] = str(backup_path)
            
            # Read current hosts
            with open(hosts_file, 'r') as f:
                content = f.read()
            
            # Add entries
            additions = []
            for domain, ip in entries:
                entry = f"{ip} {domain}"
                if entry not in content:
                    additions.append(entry)
            
            if additions:
                with open(hosts_file, 'a') as f:
                    f.write("\n# UMC Bypass Entries\n")
                    for addition in additions:
                        f.write(f"{addition}\n")
                
                rollback_info['command'] = f'cp {backup_path} {hosts_file}'
                return True, rollback_info
            
        except PermissionError:
            print(f"{Fore.RED}[!] Permission denied for hosts file (run as admin/root){Style.RESET_ALL}")
        except Exception as e:
            print(f"{Fore.RED}[!] Hosts file modification failed: {e}{Style.RESET_ALL}")
        
        return False, rollback_info
    
    def get_platform_info(self) -> Dict[str, Any]:
        """Get platform information"""
        return {
            'platform': self.platform.value,
            'is_admin': self.is_admin,
            'system': platform.system(),
            'release': platform.release(),
            'version': platform.version(),
            'machine': platform.machine()
        }

# Export
__all__ = ['OSAbstractionLayer', 'Platform', 'PersistenceMethod']

