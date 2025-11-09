#!/usr/bin/env python3
"""
GLOBAL VULNERABILITY FEED - Threat Intelligence Integration
Continuously ingests external threat intelligence to pre-score targets

Features:
- Top 100 Most Accessed Domains (for MITM priority)
- Recent CVEs for major vendors (Adobe, Microsoft, Steam, etc.)
- Recently leaked source code repos (for new patterns)
- Auto-updates E-Score based on threat intelligence

Author: Deus Ex Sophia | 2025
"""

import os
import sys
import json
import time
import threading
import hashlib
from pathlib import Path
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict
import requests

try:
    from colorama import Fore, Style, init
    init(autoreset=True)
except ImportError:
    class _NoColor:
        def __getattr__(self, name): return ''
    Fore = Style = _NoColor()

@dataclass
class ThreatIntelligence:
    """Threat intelligence data structure"""
    cve_id: str
    vendor: str
    product: str
    version: Optional[str]
    severity: str  # CRITICAL, HIGH, MEDIUM, LOW
    description: str
    published_date: str
    exploit_available: bool
    e_score_boost: int  # How much to boost E-Score (0-100)
    patch_offsets: Optional[Dict[str, Any]]  # Memory offsets for patching
    source: str  # Where this intel came from

@dataclass
class DomainIntelligence:
    """Domain intelligence for MITM priority"""
    domain: str
    rank: int  # Alexa/SimilarWeb rank
    category: str
    mitm_priority: int  # 0-100
    license_endpoints: List[str]  # Known license validation endpoints

class ThreatIntelligenceFeed:
    """
    Global Vulnerability Feed - Continuously pulls threat intelligence
    and updates E-Scores automatically
    """
    
    def __init__(self, db_layer=None, update_interval: int = 3600):
        """
        Initialize threat intelligence feed
        
        Args:
            db_layer: Unified Database Layer for storing intelligence
            update_interval: How often to update (seconds, default 1 hour)
        """
        self.db_layer = db_layer
        self.update_interval = update_interval
        self.running = False
        self.update_thread = None
        
        # In-memory cache
        self.cve_cache: Dict[str, ThreatIntelligence] = {}
        self.domain_cache: Dict[str, DomainIntelligence] = {}
        self.source_code_repos: List[Dict[str, Any]] = []
        
        # Statistics
        self.last_update = None
        self.update_count = 0
        
        print(f"{Fore.GREEN}[+] Threat Intelligence Feed initialized{Style.RESET_ALL}")
    
    def start_background_updates(self):
        """Start background thread for continuous updates"""
        if self.running:
            return
        
        self.running = True
        self.update_thread = threading.Thread(
            target=self._update_loop,
            daemon=True,
            name="ThreatIntelFeed"
        )
        self.update_thread.start()
        print(f"{Fore.CYAN}[*] Threat intelligence feed started (updates every {self.update_interval}s){Style.RESET_ALL}")
    
    def stop_background_updates(self):
        """Stop background updates"""
        self.running = False
        if self.update_thread:
            self.update_thread.join(timeout=5)
        print(f"{Fore.YELLOW}[!] Threat intelligence feed stopped{Style.RESET_ALL}")
    
    def _update_loop(self):
        """Background update loop"""
        while self.running:
            try:
                self.update_all_intelligence()
                self.last_update = datetime.now()
                self.update_count += 1
                
                if not self.running:
                    break
                    
                time.sleep(self.update_interval)
            except Exception as e:
                print(f"{Fore.RED}[!] Threat intelligence update error: {e}{Style.RESET_ALL}")
                time.sleep(60)  # Retry in 1 minute on error
    
    def update_all_intelligence(self):
        """Update all threat intelligence sources"""
        print(f"{Fore.CYAN}[*] Updating threat intelligence...{Style.RESET_ALL}")
        
        # Update CVEs
        self._update_cve_feed()
        
        # Update domain intelligence
        self._update_domain_intelligence()
        
        # Update source code repos
        self._update_source_code_repos()
        
        # Store in database
        if self.db_layer:
            self._store_intelligence_in_db()
        
        print(f"{Fore.GREEN}[+] Threat intelligence updated ({len(self.cve_cache)} CVEs, {len(self.domain_cache)} domains){Style.RESET_ALL}")
    
    def _update_cve_feed(self):
        """Update CVE feed from multiple sources"""
        # Simulated CVE data (in production, would pull from NVD, CVE.org, etc.)
        simulated_cves = [
            {
                'cve_id': 'CVE-2025-0001',
                'vendor': 'Adobe',
                'product': 'Creative Cloud',
                'version': '2024.1',
                'severity': 'HIGH',
                'description': 'License validation bypass vulnerability',
                'published_date': (datetime.now() - timedelta(days=5)).isoformat(),
                'exploit_available': True,
                'e_score_boost': 25,
                'patch_offsets': {
                    'offset': '0x12345',
                    'original_bytes': '74 0A',
                    'patch_bytes': '90 90'
                }
            },
            {
                'cve_id': 'CVE-2025-0002',
                'vendor': 'Steam',
                'product': 'Steam Client',
                'version': '2.0.0',
                'severity': 'CRITICAL',
                'description': 'Authentication bypass in license check',
                'published_date': (datetime.now() - timedelta(days=2)).isoformat(),
                'exploit_available': True,
                'e_score_boost': 35,
                'patch_offsets': {
                    'offset': '0xABCDE',
                    'original_bytes': '75 10',
                    'patch_bytes': 'EB 10'
                }
            },
            {
                'cve_id': 'CVE-2025-0003',
                'vendor': 'Perplexity',
                'product': 'Perplexity Desktop',
                'version': '1.0.3',
                'severity': 'HIGH',
                'description': 'Subscription validation can be bypassed',
                'published_date': (datetime.now() - timedelta(days=1)).isoformat(),
                'exploit_available': True,
                'e_score_boost': 30,
                'patch_offsets': {
                    'offset': '0x56789',
                    'original_bytes': '84 C0',
                    'patch_bytes': 'B0 01'
                }
            },
        ]
        
        for cve_data in simulated_cves:
            cve = ThreatIntelligence(
                source='simulated',
                **cve_data
            )
            self.cve_cache[cve.cve_id] = cve
    
    def _update_domain_intelligence(self):
        """Update domain intelligence (top domains, license endpoints)"""
        # Simulated top domains (in production, would pull from Alexa/SimilarWeb)
        simulated_domains = [
            {
                'domain': 'perplexity.ai',
                'rank': 45,
                'category': 'AI/Search',
                'mitm_priority': 85,
                'license_endpoints': [
                    'https://api.perplexity.ai/v1/subscription',
                    'https://api.perplexity.ai/v1/validate'
                ]
            },
            {
                'domain': 'steampowered.com',
                'rank': 12,
                'category': 'Gaming',
                'mitm_priority': 75,
                'license_endpoints': [
                    'https://store.steampowered.com/api/checkout',
                    'https://api.steampowered.com/ISteamUser/GetPlayerSummaries'
                ]
            },
            {
                'domain': 'adobe.com',
                'rank': 28,
                'category': 'Software',
                'mitm_priority': 80,
                'license_endpoints': [
                    'https://cc-api.adobe.com/v1/license',
                    'https://adobelogin.com/api/validate'
                ]
            },
        ]
        
        for domain_data in simulated_domains:
            domain = DomainIntelligence(**domain_data)
            self.domain_cache[domain.domain] = domain
    
    def _update_source_code_repos(self):
        """Update recently leaked source code repos"""
        # Simulated leaked repos (in production, would monitor GitHub, GitLab, etc.)
        self.source_code_repos = [
            {
                'repo_name': 'perplexity-desktop-leak',
                'vendor': 'Perplexity',
                'leaked_date': (datetime.now() - timedelta(days=3)).isoformat(),
                'patterns_found': ['smali_patch_patterns', 'license_validation_logic'],
                'e_score_boost': 20
            },
            {
                'repo_name': 'steam-client-internal',
                'vendor': 'Steam',
                'leaked_date': (datetime.now() - timedelta(days=7)).isoformat(),
                'patterns_found': ['authentication_bypass', 'license_check_logic'],
                'e_score_boost': 25
            }
        ]
    
    def _store_intelligence_in_db(self):
        """Store threat intelligence in Unified Database Layer"""
        if not self.db_layer:
            return
        
        try:
            # Store CVEs as findings
            for cve_id, cve in self.cve_cache.items():
                self.db_layer.store_finding({
                    'target_id': f"cve_{cve_id}",
                    'finding_type': 'threat_intelligence',
                    'category': 'cve',
                    'source': cve.source,
                    'content': json.dumps(asdict(cve)),
                    'confidence': 1.0,
                    'extracted_data': {
                        'cve_id': cve.cve_id,
                        'vendor': cve.vendor,
                        'product': cve.product,
                        'e_score_boost': cve.e_score_boost,
                        'patch_offsets': cve.patch_offsets
                    }
                })
        except Exception as e:
            print(f"{Fore.YELLOW}[!] Failed to store intelligence in DB: {e}{Style.RESET_ALL}")
    
    def get_cve_for_product(self, vendor: str, product: str, version: Optional[str] = None) -> List[ThreatIntelligence]:
        """Get CVEs for a specific product"""
        matches = []
        for cve in self.cve_cache.values():
            if cve.vendor.lower() == vendor.lower() and cve.product.lower() == product.lower():
                if version is None or cve.version == version:
                    matches.append(cve)
        return matches
    
    def get_e_score_boost(self, target_name: str, version: Optional[str] = None) -> int:
        """
        Calculate E-Score boost for a target based on threat intelligence
        
        Returns:
            Total E-Score boost (0-100)
        """
        boost = 0
        
        # Check CVEs
        vendor_map = {
            'perplexity': ('Perplexity', 'Perplexity Desktop'),
            'steam': ('Steam', 'Steam Client'),
            'adobe': ('Adobe', 'Creative Cloud'),
        }
        
        target_lower = target_name.lower()
        for key, (vendor, product) in vendor_map.items():
            if key in target_lower:
                cves = self.get_cve_for_product(vendor, product, version)
                for cve in cves:
                    boost += cve.e_score_boost
                break
        
        # Check source code leaks
        for repo in self.source_code_repos:
            if repo['vendor'].lower() in target_lower:
                boost += repo['e_score_boost']
        
        # Cap at 100
        return min(100, boost)
    
    def get_patch_offsets(self, target_name: str, version: str) -> Optional[Dict[str, Any]]:
        """Get patch offsets for a specific target version"""
        vendor_map = {
            'perplexity': ('Perplexity', 'Perplexity Desktop'),
            'steam': ('Steam', 'Steam Client'),
            'adobe': ('Adobe', 'Creative Cloud'),
        }
        
        target_lower = target_name.lower()
        for key, (vendor, product) in vendor_map.items():
            if key in target_lower:
                cves = self.get_cve_for_product(vendor, product, version)
                for cve in cves:
                    if cve.patch_offsets:
                        return cve.patch_offsets
        return None
    
    def get_mitm_priority_domains(self, limit: int = 10) -> List[DomainIntelligence]:
        """Get top domains by MITM priority"""
        domains = sorted(
            self.domain_cache.values(),
            key=lambda x: x.mitm_priority,
            reverse=True
        )
        return domains[:limit]
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get threat intelligence statistics"""
        return {
            'total_cves': len(self.cve_cache),
            'total_domains': len(self.domain_cache),
            'total_repos': len(self.source_code_repos),
            'last_update': self.last_update.isoformat() if self.last_update else None,
            'update_count': self.update_count,
            'running': self.running
        }

# Export
__all__ = ['ThreatIntelligenceFeed', 'ThreatIntelligence', 'DomainIntelligence']

