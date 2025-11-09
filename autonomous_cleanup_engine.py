#!/usr/bin/env python3
"""
AUTONOMOUS CLEANUP ENGINE
Tracks all system modifications and provides automatic rollback

Every action that modifies the system is logged with exact rollback commands.
When cleanup is called, it executes all rollback commands sequentially.

Author: Deus Ex Sophia | 2025
"""

import os
import sys
import json
import subprocess
from pathlib import Path
from typing import Dict, List, Optional, Any
from datetime import datetime
import hashlib

try:
    from colorama import Fore, Style, init
    init(autoreset=True)
except ImportError:
    class _NoColor:
        def __getattr__(self, name): return ''
    Fore = Style = _NoColor()

class ActionType:
    """Types of system modifications"""
    REGISTRY_MODIFICATION = 'registry_modification'
    HOSTS_FILE_MODIFICATION = 'hosts_file_modification'
    SERVICE_INSTALLATION = 'service_installation'
    SCHEDULED_TASK = 'scheduled_task'
    FILE_MODIFICATION = 'file_modification'
    PROCESS_TERMINATION = 'process_termination'
    FIREWALL_RULE = 'firewall_rule'
    STARTUP_ENTRY = 'startup_entry'

class CleanupAction:
    """Represents a single cleanup action"""
    def __init__(
        self,
        action_type: str,
        rollback_command: str,
        description: str,
        timestamp: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ):
        self.action_id = hashlib.md5(
            f"{action_type}_{rollback_command}_{datetime.now().isoformat()}".encode()
        ).hexdigest()[:16]
        self.action_type = action_type
        self.rollback_command = rollback_command
        self.description = description
        self.timestamp = timestamp or datetime.now().isoformat()
        self.metadata = metadata or {}
        self.executed = False
        self.success = False
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for storage"""
        return {
            'action_id': self.action_id,
            'action_type': self.action_type,
            'rollback_command': self.rollback_command,
            'description': self.description,
            'timestamp': self.timestamp,
            'metadata': self.metadata,
            'executed': self.executed,
            'success': self.success
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'CleanupAction':
        """Create from dictionary"""
        action = cls(
            action_type=data['action_type'],
            rollback_command=data['rollback_command'],
            description=data['description'],
            timestamp=data.get('timestamp'),
            metadata=data.get('metadata', {})
        )
        action.action_id = data['action_id']
        action.executed = data.get('executed', False)
        action.success = data.get('success', False)
        return action

class AutonomousCleanupEngine:
    """
    Autonomous Cleanup Engine
    Tracks all system modifications and provides automatic rollback
    """
    
    def __init__(self, db_layer=None, session_id: Optional[str] = None):
        """
        Initialize cleanup engine
        
        Args:
            db_layer: Unified Database Layer for persistent storage
            session_id: Session ID for tracking actions
        """
        self.db_layer = db_layer
        self.session_id = session_id or self._generate_session_id()
        self.actions: List[CleanupAction] = []
        
        print(f"{Fore.GREEN}[+] Autonomous Cleanup Engine initialized (Session: {self.session_id[:8]}){Style.RESET_ALL}")
    
    def _generate_session_id(self) -> str:
        """Generate unique session ID"""
        import time
        timestamp = str(int(time.time()))
        hostname = os.environ.get('COMPUTERNAME', os.environ.get('HOSTNAME', 'unknown'))
        return hashlib.md5(f"{timestamp}_{hostname}".encode()).hexdigest()[:16]
    
    def register_action(
        self,
        action_type: str,
        rollback_command: str,
        description: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Register a system modification action
        
        Args:
            action_type: Type of action (from ActionType)
            rollback_command: Command to execute for rollback
            description: Human-readable description
            metadata: Additional metadata
            
        Returns:
            Action ID
        """
        action = CleanupAction(
            action_type=action_type,
            rollback_command=rollback_command,
            description=description,
            metadata=metadata or {}
        )
        
        self.actions.append(action)
        
        # Store in database if available
        if self.db_layer:
            try:
                self.db_layer.store_finding({
                    'target_id': self.session_id,
                    'finding_type': 'cleanup_action',
                    'category': 'system_modification',
                    'source': 'autonomous_cleanup_engine',
                    'content': json.dumps(action.to_dict()),
                    'confidence': 1.0,
                    'extracted_data': action.to_dict()
                })
            except Exception as e:
                print(f"{Fore.YELLOW}[!] Failed to store cleanup action in DB: {e}{Style.RESET_ALL}")
        
        print(f"{Fore.CYAN}[*] Registered cleanup action: {description}{Style.RESET_ALL}")
        return action.action_id
    
    def register_registry_modification(
        self,
        key_path: str,
        value_name: str,
        rollback_command: str,
        metadata: Optional[Dict[str, Any]] = None
    ):
        """Register registry modification"""
        return self.register_action(
            action_type=ActionType.REGISTRY_MODIFICATION,
            rollback_command=rollback_command,
            description=f"Registry modification: {key_path}\\{value_name}",
            metadata={
                'key_path': key_path,
                'value_name': value_name,
                **(metadata or {})
            }
        )
    
    def register_hosts_modification(
        self,
        entries: List[tuple],
        backup_path: str,
        metadata: Optional[Dict[str, Any]] = None
    ):
        """Register hosts file modification"""
        import shutil
        hosts_file = self._get_hosts_file_path()
        
        rollback_command = f'cp "{backup_path}" "{hosts_file}"'
        
        return self.register_action(
            action_type=ActionType.HOSTS_FILE_MODIFICATION,
            rollback_command=rollback_command,
            description=f"Hosts file modification: {len(entries)} entries",
            metadata={
                'entries': entries,
                'backup_path': backup_path,
                'hosts_file': str(hosts_file),
                **(metadata or {})
            }
        )
    
    def register_service_installation(
        self,
        service_name: str,
        rollback_command: str,
        metadata: Optional[Dict[str, Any]] = None
    ):
        """Register service installation"""
        return self.register_action(
            action_type=ActionType.SERVICE_INSTALLATION,
            rollback_command=rollback_command,
            description=f"Service installation: {service_name}",
            metadata={
                'service_name': service_name,
                **(metadata or {})
            }
        )
    
    def register_scheduled_task(
        self,
        task_name: str,
        rollback_command: str,
        metadata: Optional[Dict[str, Any]] = None
    ):
        """Register scheduled task"""
        return self.register_action(
            action_type=ActionType.SCHEDULED_TASK,
            rollback_command=rollback_command,
            description=f"Scheduled task: {task_name}",
            metadata={
                'task_name': task_name,
                **(metadata or {})
            }
        )
    
    def register_file_modification(
        self,
        file_path: str,
        backup_path: str,
        metadata: Optional[Dict[str, Any]] = None
    ):
        """Register file modification"""
        import shutil
        rollback_command = f'cp "{backup_path}" "{file_path}"'
        
        return self.register_action(
            action_type=ActionType.FILE_MODIFICATION,
            rollback_command=rollback_command,
            description=f"File modification: {Path(file_path).name}",
            metadata={
                'file_path': file_path,
                'backup_path': backup_path,
                **(metadata or {})
            }
        )
    
    def _get_hosts_file_path(self) -> Path:
        """Get hosts file path for current platform"""
        if sys.platform == 'win32':
            return Path(r"C:\Windows\System32\drivers\etc\hosts")
        else:
            return Path("/etc/hosts")
    
    def execute_cleanup(self, dry_run: bool = False) -> Dict[str, Any]:
        """
        Execute all registered cleanup actions
        
        Args:
            dry_run: If True, only show what would be executed
            
        Returns:
            Cleanup results
        """
        print(f"\n{Fore.CYAN}{'='*70}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}  AUTONOMOUS CLEANUP ENGINE - EXECUTING ROLLBACK{Style.RESET_ALL}")
        print(f"{Fore.CYAN}{'='*70}{Style.RESET_ALL}")
        
        if dry_run:
            print(f"{Fore.YELLOW}[*] DRY RUN MODE - No changes will be made{Style.RESET_ALL}\n")
        
        results = {
            'session_id': self.session_id,
            'total_actions': len(self.actions),
            'executed': 0,
            'successful': 0,
            'failed': 0,
            'skipped': 0,
            'details': []
        }
        
        # Execute actions in reverse order (LIFO)
        for action in reversed(self.actions):
            if action.executed:
                results['skipped'] += 1
                continue
            
            print(f"{Fore.CYAN}[*] {action.description}{Style.RESET_ALL}")
            print(f"    Command: {action.rollback_command}")
            
            if dry_run:
                print(f"{Fore.YELLOW}[*] Would execute (dry run){Style.RESET_ALL}\n")
                results['executed'] += 1
                continue
            
            try:
                # Execute rollback command
                result = subprocess.run(
                    action.rollback_command,
                    shell=True,
                    capture_output=True,
                    text=True,
                    timeout=30
                )
                
                action.executed = True
                results['executed'] += 1
                
                if result.returncode == 0:
                    action.success = True
                    results['successful'] += 1
                    print(f"{Fore.GREEN}[+] Cleanup successful{Style.RESET_ALL}\n")
                else:
                    action.success = False
                    results['failed'] += 1
                    print(f"{Fore.RED}[!] Cleanup failed: {result.stderr}{Style.RESET_ALL}\n")
                
                results['details'].append({
                    'action_id': action.action_id,
                    'description': action.description,
                    'success': action.success,
                    'error': result.stderr if result.returncode != 0 else None
                })
                
            except subprocess.TimeoutExpired:
                action.executed = True
                action.success = False
                results['executed'] += 1
                results['failed'] += 1
                print(f"{Fore.RED}[!] Cleanup timed out{Style.RESET_ALL}\n")
            except Exception as e:
                action.executed = True
                action.success = False
                results['executed'] += 1
                results['failed'] += 1
                print(f"{Fore.RED}[!] Cleanup error: {e}{Style.RESET_ALL}\n")
        
        # Summary
        print(f"{Fore.GREEN}{'='*70}{Style.RESET_ALL}")
        print(f"{Fore.GREEN}  CLEANUP COMPLETE{Style.RESET_ALL}")
        print(f"{Fore.GREEN}{'='*70}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}[+] Total Actions: {results['total_actions']}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}[+] Executed: {results['executed']}{Style.RESET_ALL}")
        print(f"{Fore.GREEN}[+] Successful: {results['successful']}{Style.RESET_ALL}")
        print(f"{Fore.RED}[!] Failed: {results['failed']}{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}[*] Skipped: {results['skipped']}{Style.RESET_ALL}")
        
        return results
    
    def get_actions_by_type(self, action_type: str) -> List[CleanupAction]:
        """Get all actions of a specific type"""
        return [a for a in self.actions if a.action_type == action_type]
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get cleanup engine statistics"""
        return {
            'session_id': self.session_id,
            'total_actions': len(self.actions),
            'executed_actions': sum(1 for a in self.actions if a.executed),
            'successful_actions': sum(1 for a in self.actions if a.success),
            'action_types': {
                action_type: len(self.get_actions_by_type(action_type))
                for action_type in [
                    ActionType.REGISTRY_MODIFICATION,
                    ActionType.HOSTS_FILE_MODIFICATION,
                    ActionType.SERVICE_INSTALLATION,
                    ActionType.SCHEDULED_TASK,
                    ActionType.FILE_MODIFICATION
                ]
            }
        }
    
    def save_to_file(self, file_path: Path):
        """Save cleanup actions to file"""
        data = {
            'session_id': self.session_id,
            'actions': [a.to_dict() for a in self.actions]
        }
        
        with open(file_path, 'w') as f:
            json.dump(data, f, indent=2)
        
        print(f"{Fore.GREEN}[+] Cleanup actions saved to {file_path}{Style.RESET_ALL}")
    
    def load_from_file(self, file_path: Path):
        """Load cleanup actions from file"""
        with open(file_path, 'r') as f:
            data = json.load(f)
        
        self.session_id = data['session_id']
        self.actions = [CleanupAction.from_dict(a) for a in data['actions']]
        
        print(f"{Fore.GREEN}[+] Loaded {len(self.actions)} cleanup actions from {file_path}{Style.RESET_ALL}")

# Export
__all__ = ['AutonomousCleanupEngine', 'CleanupAction', 'ActionType']

