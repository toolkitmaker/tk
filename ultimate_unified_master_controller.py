#!/usr/bin/env python3
"""
ULTIMATE UNIFIED MASTER CONTROLLER (UMC)
The SuperTool - Fusion of All Modules into Single Persistent Service

Architecture:
- Brain: Exploitability Scoring Engine (E-Score)
- Data Core: Unified Database Layer
- Recon: Social Ghost Engine
- Forensics: Crypto Master (with Anonymity Audit)
- Network: Online Bypass Interceptor (MITM Required)
- Controller: Persistent Service with TUI

Author: Deus Ex Sophia | 2025
"""

# Suppress bcrypt/passlib errors BEFORE any imports
import sys
import io
import warnings

# Redirect stderr to suppress bcrypt version errors
class SuppressBcryptErrors:
    def __init__(self):
        self.stderr = sys.stderr
        self.buffer = io.StringIO()
    
    def __enter__(self):
        sys.stderr = self.buffer
        return self
    
    def __exit__(self, *args):
        sys.stderr = self.stderr
        return True

# Suppress warnings
warnings.filterwarnings('ignore', category=UserWarning, module='passlib')

import os
import json
import threading
import time
import queue
import asyncio
from pathlib import Path
from typing import Dict, List, Optional, Any, Callable
from datetime import datetime
from dataclasses import asdict
import signal

# Core imports
sys.path.append(str(Path(__file__).parent))

# Suppress bcrypt errors during module imports
with SuppressBcryptErrors():
    try:
        from exploitability_scoring_engine import (
            ExploitabilityScoringEngine, ExploitVector, TargetComplexity
        )
        from unified_database_layer import UnifiedDatabaseLayer
        from anonymity_audit_module import AnonymityAuditModule
        from universal_bypass_engine import UniversalBypassEngine
        from online_bypass_interceptor import OnlineBypassInterceptor
        from drive_license_scanner import DriveLicenseScanner
        from master_bypass_controller import MasterBypassController
        from universal_bypass_library import UniversalBypassLibrary
        CORE_MODULES_AVAILABLE = True
    except ImportError as e:
        print(f"[!] Core module import error: {e}")
        CORE_MODULES_AVAILABLE = False

# Plugin imports (optional)
try:
    from plugins.crypto_master import CryptoMasterEngine
    CRYPTO_AVAILABLE = True
except ImportError:
    CRYPTO_AVAILABLE = False

try:
    from plugins.social_ghost import SocialGhostEngine
    SOCIAL_AVAILABLE = True
except ImportError:
    SOCIAL_AVAILABLE = False

try:
    from colorama import Fore, Style, init
    init(autoreset=True)
except ImportError:
    class _NoColor:
        def __getattr__(self, name): return ''
    Fore = Style = _NoColor()

class UltimateUnifiedMasterController:
    """
    The SuperTool: Ultimate Unified Master Controller
    
    Integrates all modules into single persistent service with:
    - E-Score prioritization
    - Unified database storage
    - Autonomous target exploitation
    - Real-time monitoring
    - TUI interface
    """
    
    def __init__(
        self,
        db_type: str = 'sqlite',
        db_path: str = 'pull_reports/umc_unified.db',
        stealth_mode: bool = True,
        max_concurrent_targets: int = 5
    ):
        if not CORE_MODULES_AVAILABLE:
            raise RuntimeError("Core modules not available - cannot initialize UMC")
        
        self.stealth_mode = stealth_mode
        self.max_concurrent_targets = max_concurrent_targets
        self.running = False
        
        # Core components
        print(f"{Fore.CYAN}[*] Initializing UMC core components...{Style.RESET_ALL}")
        
        self.e_score_engine = ExploitabilityScoringEngine()
        self.db_layer = UnifiedDatabaseLayer(db_type=db_type, db_path=db_path)
        self.anonymity_audit = AnonymityAuditModule()
        
        # Master Bypass Controller - Single execution point
        self.master_controller = None
        if CORE_MODULES_AVAILABLE:
            try:
                self.master_controller = MasterBypassController(
                    c2_host="127.0.0.1",
                    c2_port=4444,
                    stealth_mode=stealth_mode,
                    db_layer=self.db_layer
                )
                print(f"{Fore.GREEN}[+] Master Bypass Controller initialized{Style.RESET_ALL}")
            except Exception as e:
                print(f"{Fore.YELLOW}[!] Master Controller unavailable: {e}{Style.RESET_ALL}")
        
        # Module instances
        self.bypass_engine = None
        self.network_interceptor = None
        self.crypto_engine = None
        self.social_engine = None
        self.license_scanner = None
        
        # Operation state
        self.target_queue = queue.PriorityQueue()  # Priority queue for targets
        self.active_exploits = {}  # target_id -> exploit_thread
        self.live_findings = queue.Queue()  # Real-time findings queue
        self.exploit_results = {}  # target_id -> result
        
        # Threads
        self.discovery_thread = None
        self.exploit_worker_threads = []
        self.monitoring_thread = None
        
        # Statistics
        self.stats = {
            'targets_discovered': 0,
            'targets_exploited': 0,
            'successful_exploits': 0,
            'findings_collected': 0,
            'start_time': datetime.now()
        }
        
        self._initialize_banner()
        self._initialize_modules()
    
    def _initialize_banner(self):
        """Display UMC initialization banner"""
        if not self.stealth_mode:
            # Use ASCII-safe banner for Windows compatibility
            print(f"\n{Fore.MAGENTA}{'='*80}{Style.RESET_ALL}")
            print(f"{Fore.MAGENTA}  ULTIMATE UNIFIED MASTER CONTROLLER (UMC){Style.RESET_ALL}")
            print(f"{Fore.MAGENTA}  The SuperTool - Production-Grade Autonomous Service{Style.RESET_ALL}")
            print(f"{Fore.MAGENTA}{'='*80}{Style.RESET_ALL}\n")
    
    def _initialize_modules(self):
        """Initialize all available modules"""
        print(f"{Fore.CYAN}[*] Loading modules...{Style.RESET_ALL}")
        
        # Bypass Engine
        try:
            self.bypass_engine = UniversalBypassEngine
            print(f"{Fore.GREEN}[+] Universal Bypass Engine loaded{Style.RESET_ALL}")
        except Exception as e:
            print(f"{Fore.YELLOW}[!] Bypass Engine unavailable: {e}{Style.RESET_ALL}")
        
        # Network Interceptor (requires MITM)
        try:
            # Will be initialized when needed (requires MITM check)
            print(f"{Fore.GREEN}[+] Network Interceptor module loaded{Style.RESET_ALL}")
        except Exception as e:
            print(f"{Fore.YELLOW}[!] Network Interceptor unavailable: {e}{Style.RESET_ALL}")
        
        # Crypto Engine
        if CRYPTO_AVAILABLE:
            try:
                self.crypto_engine = CryptoMasterEngine()
                print(f"{Fore.GREEN}[+] Crypto Master Engine loaded{Style.RESET_ALL}")
            except Exception as e:
                print(f"{Fore.YELLOW}[!] Crypto Engine unavailable: {e}{Style.RESET_ALL}")
        
        # Social Engine
        if SOCIAL_AVAILABLE:
            try:
                self.social_engine = SocialGhostEngine()
                print(f"{Fore.GREEN}[+] Social Ghost Engine loaded{Style.RESET_ALL}")
            except Exception as e:
                print(f"{Fore.YELLOW}[!] Social Engine unavailable: {e}{Style.RESET_ALL}")
        
        # License Scanner
        try:
            self.license_scanner = DriveLicenseScanner(stealth=self.stealth_mode)
            print(f"{Fore.GREEN}[+] License Scanner loaded{Style.RESET_ALL}")
        except Exception as e:
            print(f"{Fore.YELLOW}[!] License Scanner unavailable: {e}{Style.RESET_ALL}")
    
    def discover_targets(self) -> List[Dict]:
        """Discover potential targets and calculate E-Scores"""
        print(f"{Fore.CYAN}[*] Discovering targets...{Style.RESET_ALL}")
        
        discovered = []
        
        # Common target applications
        common_targets = [
            "Perplexity", "Discord", "Spotify", "Adobe", "Steam",
            "Netflix", "YouTube Premium", "Plugin Alliance", "Warp",
            "Epic Games", "Ubisoft", "Origin", "Microsoft Office"
        ]
        
        # Discover installed applications
        for target_name in common_targets:
            target_data = self._check_target_installation(target_name)
            if target_data:
                # Calculate E-Score
                vectors = self._identify_exploit_vectors(target_name)
                complexity = self._assess_complexity(target_name)
                
                score = self.e_score_engine.calculate_e_score(
                    target_name=target_name,
                    available_vectors=vectors,
                    complexity=complexity,
                    data_value=self._estimate_data_value(target_name),
                    resource_cost=1.0,
                    exploit_metadata=target_data
                )
                
                # Store in database
                target_id = self.db_layer.store_target({
                    'target_id': score.target_id,
                    'target_name': target_name,
                    'target_type': 'application',
                    'discovery_method': 'filesystem_scan',
                    'installation_path': target_data.get('path'),
                    'version': target_data.get('version'),
                    'e_score': score.e_score,
                    'priority': score.priority,
                    'status': 'discovered',
                    'metadata': target_data
                })
                
                # Add to priority queue
                self.target_queue.put((-score.priority, score))  # Negative for max-heap
                
                discovered.append({
                    'target_id': score.target_id,
                    'target_name': target_name,
                    'e_score': score.e_score,
                    'priority': score.priority,
                    'vectors': [v.value for v in vectors]
                })
                
                self.stats['targets_discovered'] += 1
        
        # The TUI is responsible for printing this now.
        return discovered
    
    def _check_target_installation(self, target_name: str) -> Optional[Dict]:
        """Check if target is installed"""
        search_paths = [
            Path(os.environ.get('LOCALAPPDATA', '')) / "Programs",
            Path(os.environ.get('APPDATA', '')),
            Path(r"C:\Program Files"),
            Path(r"C:\Program Files (x86)"),
        ]
        
        for search_path in search_paths:
            if not search_path.exists():
                continue
            
            try:
                for item in search_path.iterdir():
                    if item.is_dir() and target_name.lower() in item.name.lower():
                        return {
                            'path': str(item),
                            'version': 'unknown',
                            'found': True
                        }
            except (PermissionError, OSError):
                continue
        
        return None
    
    def _identify_exploit_vectors(self, target_name: str) -> List[ExploitVector]:
        """Identify available exploit vectors for target"""
        vectors = []
        
        # Most applications support these basic vectors
        vectors.extend([
            ExploitVector.REGISTRY_MANIPULATION,
            ExploitVector.DATABASE_MODIFICATION,
            ExploitVector.LICENSE_BYPASS
        ])
        
        # Check for network-based vectors
        if 'online' in target_name.lower() or 'cloud' in target_name.lower():
            vectors.append(ExploitVector.NETWORK_INTERCEPTION)
            vectors.append(ExploitVector.API_MANIPULATION)
        
        # Check for binary patching opportunities
        vectors.append(ExploitVector.BINARY_PATCHING)
        
        return vectors
    
    def _assess_complexity(self, target_name: str) -> TargetComplexity:
        """Assess target complexity"""
        # Simple heuristic based on target name
        enterprise_targets = ['Adobe', 'Microsoft Office', 'Autodesk']
        
        if any(et in target_name for et in enterprise_targets):
            return TargetComplexity.HIGH
        elif 'Premium' in target_name or 'Pro' in target_name:
            return TargetComplexity.MEDIUM
        else:
            return TargetComplexity.LOW
    
    def _estimate_data_value(self, target_name: str) -> float:
        """Estimate data value for target"""
        # Value scoring (0.0 - 1.0)
        value_map = {
            'Adobe': 0.9,
            'Microsoft Office': 0.8,
            'Steam': 0.7,
            'Discord': 0.6,
            'Spotify': 0.5,
            'Perplexity': 0.7
        }
        
        for key, value in value_map.items():
            if key in target_name:
                return value
        
        return 0.5  # Default
    
    def start_autonomous_service(self):
        """Start UMC as autonomous persistent service"""
        print(f"{Fore.GREEN}[+] Starting UMC autonomous service...{Style.RESET_ALL}")
        
        self.running = True
        
        # Start discovery thread
        self.discovery_thread = threading.Thread(
            target=self._discovery_loop,
            daemon=True
        )
        self.discovery_thread.start()
        
        # Start exploit worker threads
        for i in range(self.max_concurrent_targets):
            worker = threading.Thread(
                target=self._exploit_worker_loop,
                daemon=True,
                name=f"ExploitWorker-{i}"
            )
            worker.start()
            self.exploit_worker_threads.append(worker)
        
        # Start monitoring thread
        self.monitoring_thread = threading.Thread(
            target=self._monitoring_loop,
            daemon=True
        )
        self.monitoring_thread.start()
        
        print(f"{Fore.GREEN}[+] UMC service running ({self.max_concurrent_targets} workers){Style.RESET_ALL}")
    
    def _discovery_loop(self):
        """Continuous target discovery loop"""
        while self.running:
            try:
                self.discover_targets()
                time.sleep(300)  # Discover every 5 minutes
            except Exception as e:
                if not self.stealth_mode:
                    print(f"{Fore.RED}[!] Discovery error: {e}{Style.RESET_ALL}")
                time.sleep(60)
    
    def _exploit_worker_loop(self):
        """Worker thread for autonomous exploitation"""
        while self.running:
            try:
                # Get next target from priority queue
                if not self.target_queue.empty():
                    priority, score = self.target_queue.get_nowait()
                    target_id = score.target_id
                    
                    # Check if already being exploited
                    if target_id in self.active_exploits:
                        continue
                    
                    # Execute exploit
                    self._execute_exploit(score)
                else:
                    time.sleep(5)  # Wait if queue empty
            except queue.Empty:
                time.sleep(5)
            except Exception as e:
                if not self.stealth_mode:
                    print(f"{Fore.RED}[!] Exploit worker error: {e}{Style.RESET_ALL}")
                time.sleep(10)
    
    def _execute_exploit(self, score):
        """
        Execute exploit on target using Master Controller's single execution method
        
        SINGLE EXECUTION POINT - Uses Master Controller's execute_comprehensive_bypass
        """
        target_id = score.target_id
        target_name = score.target_name
        
        print(f"{Fore.CYAN}[*] Exploiting {target_name} (E-Score: {score.e_score:.1f}){Style.RESET_ALL}")
        
        # Mark as active
        self.active_exploits[target_id] = True
        
        try:
            # Use Master Controller's single execution method
            if self.master_controller:
                result = self.master_controller.execute_comprehensive_bypass(targets=[target_name])
            else:
                # Fallback to direct bypass engine
                if self.bypass_engine:
                    bypass = self.bypass_engine(
                        target_name=target_name,
                        stealth_mode=self.stealth_mode
                    )
                    result = bypass.execute_comprehensive_bypass()
                else:
                    result = {'success': False, 'error': 'No bypass method available'}
            
            # Store result
            self.exploit_results[target_id] = result
            self.db_layer.store_exploit_result({
                'target_id': target_id,
                'exploit_method': 'comprehensive_bypass',
                'success': result.get('successful_bypasses', 0) > 0 if isinstance(result, dict) else result.get('success', False),
                'result_data': result,
                'execution_time': result.get('execution_time', 0.0) if isinstance(result, dict) else 0.0
            })
            
            success = result.get('successful_bypasses', 0) > 0 if isinstance(result, dict) else result.get('success', False)
            if success:
                self.stats['successful_exploits'] += 1
                print(f"{Fore.GREEN}[+] {target_name}: Exploit successful{Style.RESET_ALL}")
            else:
                print(f"{Fore.YELLOW}[!] {target_name}: Exploit failed{Style.RESET_ALL}")
            
            self.stats['targets_exploited'] += 1
            
        except Exception as e:
            if not self.stealth_mode:
                print(f"{Fore.RED}[!] Exploit error for {target_name}: {e}{Style.RESET_ALL}")
        finally:
            # Remove from active
            self.active_exploits.pop(target_id, None)
    
    def _monitoring_loop(self):
        """Monitoring loop for live findings"""
        while self.running:
            try:
                # Process live findings queue
                while not self.live_findings.empty():
                    finding = self.live_findings.get_nowait()
                    self.db_layer.store_finding(finding)
                    self.stats['findings_collected'] += 1
                
                time.sleep(1)
            except Exception as e:
                if not self.stealth_mode:
                    print(f"{Fore.RED}[!] Monitoring error: {e}{Style.RESET_ALL}")
                time.sleep(5)
    
    def stop_service(self):
        """Stop UMC service"""
        print(f"{Fore.YELLOW}[*] Stopping UMC service...{Style.RESET_ALL}")
        self.running = False
        
        # Wait for threads
        if self.discovery_thread:
            self.discovery_thread.join(timeout=5)
        for worker in self.exploit_worker_threads:
            worker.join(timeout=5)
        if self.monitoring_thread:
            self.monitoring_thread.join(timeout=5)
        
        print(f"{Fore.GREEN}[+] UMC service stopped{Style.RESET_ALL}")
    
    def get_status(self) -> Dict[str, Any]:
        """Get UMC status"""
        return {
            'running': self.running,
            'stats': self.stats,
            'queue_size': self.target_queue.qsize(),
            'active_exploits': len(self.active_exploits),
            'e_score_stats': self.e_score_engine.get_statistics(),
            'db_stats': self.db_layer.get_statistics()
        }

# Export
__all__ = ['UltimateUnifiedMasterController']

def main():
    """Main entry point for UMC"""
    print(f"{Fore.CYAN}[*] Initializing Ultimate Unified Master Controller...{Style.RESET_ALL}")
    
    try:
        umc = UltimateUnifiedMasterController(stealth_mode=False)
        
        print(f"\n{Fore.GREEN}[+] UMC initialized successfully!{Style.RESET_ALL}")
        print(f"{Fore.CYAN}[*] Use umc_tui.py for interactive interface{Style.RESET_ALL}")
        print(f"{Fore.CYAN}[*] Or start service: umc.start_autonomous_service(){Style.RESET_ALL}\n")
        
        # Show status
        status = umc.get_status()
        print(f"{Fore.YELLOW}Status:{Style.RESET_ALL}")
        print(f"  Running: {status['running']}")
        print(f"  Targets Discovered: {status['stats']['targets_discovered']}")
        print(f"  Queue Size: {status['queue_size']}")
        
        return umc
        
    except Exception as e:
        print(f"{Fore.RED}[!] UMC initialization failed: {e}{Style.RESET_ALL}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    umc = main()
