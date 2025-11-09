#!/usr/bin/env python3
"""
HARDWARE ID SPOOFER - Advanced System Fingerprint Manipulation
Comprehensive hardware identification spoofing for license bypass
"""

import os
import sys
import json
import time
import random
import string
import winreg
import subprocess
import ctypes
import uuid
import hashlib
from pathlib import Path
from typing import Dict, List, Optional, Any
from datetime import datetime

class HardwareIDSpoofer:
    """Advanced hardware ID spoofing for license bypass"""
    
    def __init__(self):
        self.original_ids = {}
        self.spoofed_ids = {}
        self.backup_created = False
        
    def get_current_hardware_ids(self) -> Dict:
        """Get current hardware identifiers"""
        hardware_ids = {}
        
        try:
            # CPU ID
            hardware_ids['cpu_id'] = self._get_cpu_id()
            
            # Motherboard Serial
            hardware_ids['motherboard_serial'] = self._get_motherboard_serial()
            
            # BIOS Serial
            hardware_ids['bios_serial'] = self._get_bios_serial()
            
            # MAC Addresses
            hardware_ids['mac_addresses'] = self._get_mac_addresses()
            
            # Disk Serial Numbers
            hardware_ids['disk_serials'] = self._get_disk_serials()
            
            # Windows Machine GUID
            hardware_ids['machine_guid'] = self._get_machine_guid()
            
            # System UUID
            hardware_ids['system_uuid'] = self._get_system_uuid()
            
            # Graphics Card ID
            hardware_ids['gpu_id'] = self._get_gpu_id()
            
            # Memory Configuration
            hardware_ids['memory_config'] = self._get_memory_config()
            
        except Exception as e:
            print(f"[!] Error getting hardware IDs: {e}")
        
        return hardware_ids
    
    def _get_cpu_id(self) -> str:
        """Get CPU identifier"""
        try:
            result = subprocess.run(['wmic', 'cpu', 'get', 'ProcessorId', '/value'], 
                                  capture_output=True, text=True)
            for line in result.stdout.split('\n'):
                if 'ProcessorId=' in line:
                    return line.split('=')[1].strip()
        except:
            pass
        return "UNKNOWN_CPU_ID"
    
    def _get_motherboard_serial(self) -> str:
        """Get motherboard serial number"""
        try:
            result = subprocess.run(['wmic', 'baseboard', 'get', 'SerialNumber', '/value'], 
                                  capture_output=True, text=True)
            for line in result.stdout.split('\n'):
                if 'SerialNumber=' in line:
                    return line.split('=')[1].strip()
        except:
            pass
        return "UNKNOWN_MB_SERIAL"
    
    def _get_bios_serial(self) -> str:
        """Get BIOS serial number"""
        try:
            result = subprocess.run(['wmic', 'bios', 'get', 'SerialNumber', '/value'], 
                                  capture_output=True, text=True)
            for line in result.stdout.split('\n'):
                if 'SerialNumber=' in line:
                    return line.split('=')[1].strip()
        except:
            pass
        return "UNKNOWN_BIOS_SERIAL"
    
    def _get_mac_addresses(self) -> List[str]:
        """Get MAC addresses"""
        mac_addresses = []
        try:
            result = subprocess.run(['getmac', '/fo', 'csv', '/nh'], 
                                  capture_output=True, text=True)
            for line in result.stdout.split('\n'):
                if line.strip():
                    mac = line.split(',')[0].strip('"')
                    if mac and mac != 'N/A':
                        mac_addresses.append(mac)
        except:
            pass
        return mac_addresses
    
    def _get_disk_serials(self) -> List[str]:
        """Get disk serial numbers"""
        disk_serials = []
        try:
            result = subprocess.run(['wmic', 'diskdrive', 'get', 'SerialNumber', '/value'], 
                                  capture_output=True, text=True)
            for line in result.stdout.split('\n'):
                if 'SerialNumber=' in line:
                    serial = line.split('=')[1].strip()
                    if serial:
                        disk_serials.append(serial)
        except:
            pass
        return disk_serials
    
    def _get_machine_guid(self) -> str:
        """Get Windows machine GUID"""
        try:
            key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, 
                               r'SOFTWARE\Microsoft\Cryptography')
            guid, _ = winreg.QueryValueEx(key, 'MachineGuid')
            winreg.CloseKey(key)
            return guid
        except:
            return "UNKNOWN_MACHINE_GUID"
    
    def _get_system_uuid(self) -> str:
        """Get system UUID"""
        try:
            result = subprocess.run(['wmic', 'csproduct', 'get', 'UUID', '/value'], 
                                  capture_output=True, text=True)
            for line in result.stdout.split('\n'):
                if 'UUID=' in line:
                    return line.split('=')[1].strip()
        except:
            pass
        return "UNKNOWN_SYSTEM_UUID"
    
    def _get_gpu_id(self) -> str:
        """Get graphics card identifier"""
        try:
            result = subprocess.run(['wmic', 'path', 'win32_VideoController', 'get', 'PNPDeviceID', '/value'], 
                                  capture_output=True, text=True)
            for line in result.stdout.split('\n'):
                if 'PNPDeviceID=' in line:
                    return line.split('=')[1].strip()
        except:
            pass
        return "UNKNOWN_GPU_ID"
    
    def _get_memory_config(self) -> str:
        """Get memory configuration"""
        try:
            result = subprocess.run(['wmic', 'memorychip', 'get', 'SerialNumber,PartNumber', '/value'], 
                                  capture_output=True, text=True)
            memory_info = []
            for line in result.stdout.split('\n'):
                if '=' in line and line.strip():
                    memory_info.append(line.strip())
            return '|'.join(memory_info)
        except:
            pass
        return "UNKNOWN_MEMORY_CONFIG"
    
    def generate_spoofed_ids(self) -> Dict:
        """Generate realistic spoofed hardware IDs"""
        spoofed = {}
        
        # Generate spoofed CPU ID (Intel/AMD format)
        spoofed['cpu_id'] = self._generate_cpu_id()
        
        # Generate spoofed motherboard serial
        spoofed['motherboard_serial'] = self._generate_motherboard_serial()
        
        # Generate spoofed BIOS serial
        spoofed['bios_serial'] = self._generate_bios_serial()
        
        # Generate spoofed MAC addresses
        spoofed['mac_addresses'] = self._generate_mac_addresses()
        
        # Generate spoofed disk serials
        spoofed['disk_serials'] = self._generate_disk_serials()
        
        # Generate spoofed machine GUID
        spoofed['machine_guid'] = str(uuid.uuid4())
        
        # Generate spoofed system UUID
        spoofed['system_uuid'] = str(uuid.uuid4())
        
        # Generate spoofed GPU ID
        spoofed['gpu_id'] = self._generate_gpu_id()
        
        # Generate spoofed memory config
        spoofed['memory_config'] = self._generate_memory_config()
        
        return spoofed
    
    def _generate_cpu_id(self) -> str:
        """Generate realistic CPU ID"""
        # Intel/AMD CPU ID format
        cpu_families = [
            'BFEBFBFF000906E9',  # Intel Core i7
            'BFEBFBFF000A0671',  # Intel Core i9
            'BFEBFBFF00800F82',  # AMD Ryzen 7
            'BFEBFBFF00870F10'   # AMD Ryzen 9
        ]
        base_id = random.choice(cpu_families)
        # Modify last 4 characters for uniqueness
        return base_id[:-4] + ''.join(random.choices('0123456789ABCDEF', k=4))
    
    def _generate_motherboard_serial(self) -> str:
        """Generate realistic motherboard serial"""
        manufacturers = ['ASUS', 'MSI', 'GIGABYTE', 'ASROCK', 'EVGA']
        manufacturer = random.choice(manufacturers)
        serial_num = ''.join(random.choices(string.ascii_uppercase + string.digits, k=10))
        return f"{manufacturer}{serial_num}"
    
    def _generate_bios_serial(self) -> str:
        """Generate realistic BIOS serial"""
        bios_vendors = ['AMI', 'AWARD', 'PHOENIX', 'INSYDE']
        vendor = random.choice(bios_vendors)
        serial_num = ''.join(random.choices(string.ascii_uppercase + string.digits, k=12))
        return f"{vendor}_{serial_num}"
    
    def _generate_mac_addresses(self) -> List[str]:
        """Generate realistic MAC addresses"""
        # Common OUI prefixes for major manufacturers
        oui_prefixes = [
            '00:1B:21',  # Intel
            '00:50:56',  # VMware
            '00:0C:29',  # VMware
            '08:00:27',  # VirtualBox
            '00:15:5D',  # Microsoft Hyper-V
            '00:1C:42',  # Parallels
            'AC:DE:48',  # Intel
            '00:E0:4C'   # Realtek
        ]
        
        mac_addresses = []
        for _ in range(random.randint(1, 3)):
            oui = random.choice(oui_prefixes)
            nic_specific = ':'.join(['%02X' % random.randint(0, 255) for _ in range(3)])
            mac_addresses.append(f"{oui}:{nic_specific}")
        
        return mac_addresses
    
    def _generate_disk_serials(self) -> List[str]:
        """Generate realistic disk serial numbers"""
        disk_manufacturers = ['WDC', 'ST', 'SAMSUNG', 'TOSHIBA', 'HGST', 'SEAGATE']
        disk_serials = []
        
        for _ in range(random.randint(1, 3)):
            manufacturer = random.choice(disk_manufacturers)
            model = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
            serial = ''.join(random.choices(string.ascii_uppercase + string.digits, k=10))
            disk_serials.append(f"{manufacturer}_{model}_{serial}")
        
        return disk_serials
    
    def _generate_gpu_id(self) -> str:
        """Generate realistic GPU device ID"""
        gpu_vendors = [
            'VEN_10DE',  # NVIDIA
            'VEN_1002',  # AMD
            'VEN_8086'   # Intel
        ]
        vendor = random.choice(gpu_vendors)
        device_id = ''.join(random.choices('0123456789ABCDEF', k=4))
        subsys_id = ''.join(random.choices('0123456789ABCDEF', k=8))
        return f"PCI\\{vendor}&DEV_{device_id}&SUBSYS_{subsys_id}"
    
    def _generate_memory_config(self) -> str:
        """Generate realistic memory configuration"""
        memory_manufacturers = ['Samsung', 'SK Hynix', 'Micron', 'Kingston', 'Corsair']
        memory_parts = []
        
        for _ in range(random.randint(2, 4)):
            manufacturer = random.choice(memory_manufacturers)
            part_number = ''.join(random.choices(string.ascii_uppercase + string.digits, k=12))
            serial_number = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
            memory_parts.append(f"PartNumber={manufacturer}_{part_number}|SerialNumber={serial_number}")
        
        return '|'.join(memory_parts)
    
    def create_backup(self) -> bool:
        """Create backup of original hardware IDs"""
        try:
            self.original_ids = self.get_current_hardware_ids()
            
            backup_file = Path(os.path.expandvars(r'%TEMP%\hardware_id_backup.json'))
            with open(backup_file, 'w') as f:
                json.dump(self.original_ids, f, indent=2)
            
            self.backup_created = True
            print(f"[+] Hardware ID backup created: {backup_file}")
            return True
        except Exception as e:
            print(f"[!] Failed to create backup: {e}")
            return False
    
    def apply_spoofed_ids(self, spoofed_ids: Dict = None) -> Dict:
        """Apply spoofed hardware IDs to system"""
        if not spoofed_ids:
            spoofed_ids = self.generate_spoofed_ids()
        
        self.spoofed_ids = spoofed_ids
        result = {
            'applied_changes': [],
            'failed_changes': [],
            'status': 'initiated'
        }
        
        try:
            # Apply machine GUID spoofing
            if self._spoof_machine_guid(spoofed_ids.get('machine_guid')):
                result['applied_changes'].append('machine_guid')
            else:
                result['failed_changes'].append('machine_guid')
            
            # Apply MAC address spoofing
            if self._spoof_mac_addresses(spoofed_ids.get('mac_addresses', [])):
                result['applied_changes'].append('mac_addresses')
            else:
                result['failed_changes'].append('mac_addresses')
            
            # Apply disk serial spoofing
            if self._spoof_disk_serials(spoofed_ids.get('disk_serials', [])):
                result['applied_changes'].append('disk_serials')
            else:
                result['failed_changes'].append('disk_serials')
            
            # Apply system UUID spoofing
            if self._spoof_system_uuid(spoofed_ids.get('system_uuid')):
                result['applied_changes'].append('system_uuid')
            else:
                result['failed_changes'].append('system_uuid')
            
            result['status'] = 'completed'
            result['success_rate'] = len(result['applied_changes']) / (len(result['applied_changes']) + len(result['failed_changes'])) * 100
            
        except Exception as e:
            result['error'] = str(e)
            result['status'] = 'failed'
        
        return result
    
    def _spoof_machine_guid(self, new_guid: str) -> bool:
        """Spoof Windows machine GUID"""
        try:
            key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, 
                               r'SOFTWARE\Microsoft\Cryptography', 
                               0, winreg.KEY_SET_VALUE)
            winreg.SetValueEx(key, 'MachineGuid', 0, winreg.REG_SZ, new_guid)
            winreg.CloseKey(key)
            print(f"[+] Machine GUID spoofed: {new_guid}")
            return True
        except Exception as e:
            print(f"[!] Failed to spoof machine GUID: {e}")
            return False
    
    def _spoof_mac_addresses(self, new_macs: List[str]) -> bool:
        """Spoof MAC addresses via registry"""
        try:
            # This is a simplified approach - real MAC spoofing requires driver-level changes
            network_key_path = r'SYSTEM\CurrentControlSet\Control\Class\{4d36e972-e325-11ce-bfc1-08002be10318}'
            
            try:
                network_key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, network_key_path)
                
                # Enumerate network adapters
                adapter_count = 0
                for i in range(100):  # Reasonable limit
                    try:
                        adapter_subkey_name = winreg.EnumKey(network_key, i)
                        if adapter_subkey_name.isdigit():
                            adapter_key_path = f"{network_key_path}\\{adapter_subkey_name}"
                            adapter_key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, adapter_key_path, 0, winreg.KEY_SET_VALUE)
                            
                            if adapter_count < len(new_macs):
                                # Set NetworkAddress (MAC) for this adapter
                                mac_no_colons = new_macs[adapter_count].replace(':', '')
                                winreg.SetValueEx(adapter_key, 'NetworkAddress', 0, winreg.REG_SZ, mac_no_colons)
                                adapter_count += 1
                            
                            winreg.CloseKey(adapter_key)
                    except WindowsError:
                        break
                
                winreg.CloseKey(network_key)
                print(f"[+] MAC addresses spoofed for {adapter_count} adapters")
                return True
            except Exception as e:
                print(f"[!] Failed to spoof MAC addresses: {e}")
                return False
        except Exception as e:
            print(f"[!] MAC spoofing error: {e}")
            return False
    
    def _spoof_disk_serials(self, new_serials: List[str]) -> bool:
        """Spoof disk serial numbers (registry approach)"""
        try:
            # This modifies registry entries that some software checks
            disk_key_path = r'SYSTEM\CurrentControlSet\Services\Disk\Enum'
            
            try:
                disk_key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, disk_key_path, 0, winreg.KEY_SET_VALUE)
                
                for i, serial in enumerate(new_serials):
                    winreg.SetValueEx(disk_key, str(i), 0, winreg.REG_SZ, f"SCSI\\Disk&Ven_SPOOFED&Prod_DISK&Rev_1.0\\{serial}")
                
                winreg.SetValueEx(disk_key, 'Count', 0, winreg.REG_DWORD, len(new_serials))
                winreg.CloseKey(disk_key)
                
                print(f"[+] Disk serials spoofed: {len(new_serials)} disks")
                return True
            except Exception as e:
                print(f"[!] Failed to spoof disk serials: {e}")
                return False
        except Exception as e:
            print(f"[!] Disk serial spoofing error: {e}")
            return False
    
    def _spoof_system_uuid(self, new_uuid: str) -> bool:
        """Spoof system UUID"""
        try:
            # Modify BIOS UUID in registry
            uuid_key_path = r'SYSTEM\CurrentControlSet\Control\IDConfigDB\Hardware Profiles\0001'
            
            try:
                uuid_key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, uuid_key_path, 0, winreg.KEY_SET_VALUE)
                winreg.SetValueEx(uuid_key, 'HwProfileGuid', 0, winreg.REG_SZ, f"{{{new_uuid}}}")
                winreg.CloseKey(uuid_key)
                
                print(f"[+] System UUID spoofed: {new_uuid}")
                return True
            except Exception as e:
                print(f"[!] Failed to spoof system UUID: {e}")
                return False
        except Exception as e:
            print(f"[!] System UUID spoofing error: {e}")
            return False
    
    def restore_original_ids(self) -> bool:
        """Restore original hardware IDs from backup"""
        if not self.backup_created:
            print("[!] No backup available to restore from")
            return False
        
        try:
            backup_file = Path(os.path.expandvars(r'%TEMP%\hardware_id_backup.json'))
            if not backup_file.exists():
                print("[!] Backup file not found")
                return False
            
            with open(backup_file, 'r') as f:
                original_ids = json.load(f)
            
            # Restore machine GUID
            if 'machine_guid' in original_ids:
                self._spoof_machine_guid(original_ids['machine_guid'])
            
            # Restore MAC addresses
            if 'mac_addresses' in original_ids:
                self._spoof_mac_addresses(original_ids['mac_addresses'])
            
            # Restore system UUID
            if 'system_uuid' in original_ids:
                self._spoof_system_uuid(original_ids['system_uuid'])
            
            print("[+] Original hardware IDs restored")
            return True
        except Exception as e:
            print(f"[!] Failed to restore original IDs: {e}")
            return False
    
    def get_spoofing_status(self) -> Dict:
        """Get current spoofing status"""
        current_ids = self.get_current_hardware_ids()
        
        status = {
            'spoofing_active': False,
            'spoofed_components': [],
            'original_backup_exists': self.backup_created,
            'current_ids': current_ids,
            'spoofed_ids': self.spoofed_ids if hasattr(self, 'spoofed_ids') else {}
        }
        
        # Check if current IDs match spoofed IDs
        if self.spoofed_ids:
            for component, spoofed_value in self.spoofed_ids.items():
                if component in current_ids:
                    if current_ids[component] == spoofed_value:
                        status['spoofed_components'].append(component)
        
        status['spoofing_active'] = len(status['spoofed_components']) > 0
        
        return status

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Hardware ID Spoofer")
    parser.add_argument("--action", choices=['spoof', 'restore', 'status', 'backup'], 
                       required=True, help="Action to perform")
    parser.add_argument("--generate-new", action="store_true", 
                       help="Generate new spoofed IDs")
    parser.add_argument("--show-current", action="store_true", 
                       help="Show current hardware IDs")
    
    args = parser.parse_args()
    
    spoofer = HardwareIDSpoofer()
    
    if args.show_current:
        current_ids = spoofer.get_current_hardware_ids()
        print(json.dumps(current_ids, indent=2))
    
    if args.action == 'backup':
        spoofer.create_backup()
    
    elif args.action == 'spoof':
        spoofer.create_backup()
        if args.generate_new:
            spoofed_ids = spoofer.generate_spoofed_ids()
            print("Generated spoofed IDs:")
            print(json.dumps(spoofed_ids, indent=2))
        else:
            spoofed_ids = None
        
        result = spoofer.apply_spoofed_ids(spoofed_ids)
        print("Spoofing result:")
        print(json.dumps(result, indent=2))
    
    elif args.action == 'restore':
        result = spoofer.restore_original_ids()
        print(f"Restore result: {result}")
    
    elif args.action == 'status':
        status = spoofer.get_spoofing_status()
        print(json.dumps(status, indent=2))
