#!/usr/bin/env python3
"""
UNIFIED DATABASE LAYER
Centralized data storage for Ultimate Unified Master Controller

Supports both PostgreSQL (production) and SQLite (development)
Integrates findings from all modules into single schema

Author: Deus Ex Sophia | 2025
"""

import os
import sys
import json
import sqlite3
from pathlib import Path
from typing import Dict, List, Optional, Any, Union
from datetime import datetime
from contextlib import contextmanager

try:
    import psycopg2
    from psycopg2.extras import RealDictCursor
    POSTGRESQL_AVAILABLE = True
except ImportError:
    POSTGRESQL_AVAILABLE = False

try:
    from colorama import Fore, Style, init
    init(autoreset=True)
except ImportError:
    class _NoColor:
        def __getattr__(self, name): return ''
    Fore = Style = _NoColor()

class UnifiedDatabaseLayer:
    """
    Unified database layer supporting PostgreSQL and SQLite
    Centralizes all findings from bypass, crypto, social, and network modules
    """
    
    def __init__(
        self,
        db_type: str = 'sqlite',  # 'sqlite' or 'postgresql'
        db_path: str = 'pull_reports/umc_unified.db',
        postgres_config: Dict[str, str] = None
    ):
        self.db_type = db_type.lower()
        self.db_path = Path(db_path)
        self.postgres_config = postgres_config or {}
        
        if self.db_type == 'postgresql' and not POSTGRESQL_AVAILABLE:
            print(f"{Fore.YELLOW}[!] PostgreSQL not available, falling back to SQLite{Style.RESET_ALL}")
            self.db_type = 'sqlite'
        
        # Initialize database schema
        self._init_schema()
        
        print(f"{Fore.GREEN}[+] Unified Database Layer initialized ({self.db_type}){Style.RESET_ALL}")
    
    @contextmanager
    def _get_connection(self):
        """Get database connection with proper context management"""
        if self.db_type == 'postgresql':
            conn = psycopg2.connect(
                host=self.postgres_config.get('host', 'localhost'),
                port=self.postgres_config.get('port', 5432),
                database=self.postgres_config.get('database', 'umc'),
                user=self.postgres_config.get('user', 'postgres'),
                password=self.postgres_config.get('password', '')
            )
            conn.autocommit = False
            try:
                yield conn
                conn.commit()
            except Exception:
                conn.rollback()
                raise
            finally:
                conn.close()
        else:
            # SQLite
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            try:
                yield conn
                conn.commit()
            except Exception:
                conn.rollback()
                raise
            finally:
                conn.close()
    
    def _init_schema(self):
        """Initialize unified database schema"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            
            # Targets table (discovered applications/targets)
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS targets (
                    target_id TEXT PRIMARY KEY,
                    target_name TEXT NOT NULL,
                    target_type TEXT,
                    discovery_method TEXT,
                    installation_path TEXT,
                    version TEXT,
                    e_score REAL,
                    priority INTEGER,
                    status TEXT,
                    discovered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    metadata TEXT
                )
            ''')
            
            # Findings table (all discovered data)
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS findings (
                    finding_id TEXT PRIMARY KEY,
                    target_id TEXT,
                    finding_type TEXT NOT NULL,
                    category TEXT,
                    source TEXT,
                    content TEXT,
                    file_path TEXT,
                    registry_path TEXT,
                    network_endpoint TEXT,
                    confidence REAL,
                    extracted_data TEXT,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (target_id) REFERENCES targets(target_id)
                )
            ''')
            
            # Exploit results table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS exploit_results (
                    exploit_id TEXT PRIMARY KEY,
                    target_id TEXT,
                    exploit_method TEXT,
                    success BOOLEAN,
                    result_data TEXT,
                    error_message TEXT,
                    execution_time REAL,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (target_id) REFERENCES targets(target_id)
                )
            ''')
            
            # Crypto findings table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS crypto_findings (
                    crypto_id TEXT PRIMARY KEY,
                    finding_id TEXT,
                    address TEXT,
                    private_key TEXT,
                    seed_phrase TEXT,
                    coin_type TEXT,
                    wallet_type TEXT,
                    balance REAL,
                    privacy_score REAL,
                    traceability_risk REAL,
                    source TEXT,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (finding_id) REFERENCES findings(finding_id)
                )
            ''')
            
            # Network intercepts table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS network_intercepts (
                    intercept_id TEXT PRIMARY KEY,
                    target_id TEXT,
                    endpoint TEXT,
                    method TEXT,
                    request_data TEXT,
                    response_data TEXT,
                    modified_response TEXT,
                    intercepted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (target_id) REFERENCES targets(target_id)
                )
            ''')
            
            # Social engineering results
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS social_results (
                    social_id TEXT PRIMARY KEY,
                    target_id TEXT,
                    platform TEXT,
                    method TEXT,
                    credentials_harvested TEXT,
                    success BOOLEAN,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (target_id) REFERENCES targets(target_id)
                )
            ''')
            
            # Create indexes
            indexes = [
                'CREATE INDEX IF NOT EXISTS idx_targets_name ON targets(target_name)',
                'CREATE INDEX IF NOT EXISTS idx_targets_priority ON targets(priority DESC)',
                'CREATE INDEX IF NOT EXISTS idx_findings_target ON findings(target_id)',
                'CREATE INDEX IF NOT EXISTS idx_findings_type ON findings(finding_type)',
                'CREATE INDEX IF NOT EXISTS idx_crypto_address ON crypto_findings(address)',
                'CREATE INDEX IF NOT EXISTS idx_intercepts_target ON network_intercepts(target_id)',
            ]
            
            for idx_sql in indexes:
                try:
                    cursor.execute(idx_sql)
                except Exception:
                    pass  # Index might already exist
    
    def store_target(self, target_data: Dict[str, Any]) -> str:
        """Store discovered target"""
        target_id = target_data.get('target_id') or self._generate_id()
        
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT OR REPLACE INTO targets
                (target_id, target_name, target_type, discovery_method,
                 installation_path, version, e_score, priority, status, metadata)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                target_id,
                target_data.get('target_name'),
                target_data.get('target_type'),
                target_data.get('discovery_method'),
                target_data.get('installation_path'),
                target_data.get('version'),
                target_data.get('e_score'),
                target_data.get('priority'),
                target_data.get('status', 'discovered'),
                json.dumps(target_data.get('metadata', {}))
            ))
        
        return target_id
    
    def store_finding(self, finding_data: Dict[str, Any]) -> str:
        """Store finding from any module"""
        finding_id = finding_data.get('finding_id') or self._generate_id()
        
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO findings
                (finding_id, target_id, finding_type, category, source,
                 content, file_path, registry_path, network_endpoint,
                 confidence, extracted_data)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                finding_id,
                finding_data.get('target_id'),
                finding_data.get('finding_type'),
                finding_data.get('category'),
                finding_data.get('source'),
                finding_data.get('content'),
                finding_data.get('file_path'),
                finding_data.get('registry_path'),
                finding_data.get('network_endpoint'),
                finding_data.get('confidence', 0.5),
                json.dumps(finding_data.get('extracted_data', {}))
            ))
        
        return finding_id
    
    def store_crypto_finding(self, crypto_data: Dict[str, Any]) -> str:
        """Store cryptocurrency finding"""
        crypto_id = crypto_data.get('crypto_id') or self._generate_id()
        
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO crypto_findings
                (crypto_id, finding_id, address, private_key, seed_phrase,
                 coin_type, wallet_type, balance, privacy_score,
                 traceability_risk, source)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                crypto_id,
                crypto_data.get('finding_id'),
                crypto_data.get('address'),
                crypto_data.get('private_key'),
                crypto_data.get('seed_phrase'),
                crypto_data.get('coin_type'),
                crypto_data.get('wallet_type'),
                crypto_data.get('balance'),
                crypto_data.get('privacy_score'),
                crypto_data.get('traceability_risk'),
                crypto_data.get('source')
            ))
        
        return crypto_id
    
    def store_exploit_result(self, exploit_data: Dict[str, Any]) -> str:
        """Store exploit execution result"""
        exploit_id = exploit_data.get('exploit_id') or self._generate_id()
        
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO exploit_results
                (exploit_id, target_id, exploit_method, success,
                 result_data, error_message, execution_time)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                exploit_id,
                exploit_data.get('target_id'),
                exploit_data.get('exploit_method'),
                exploit_data.get('success', False),
                json.dumps(exploit_data.get('result_data', {})),
                exploit_data.get('error_message'),
                exploit_data.get('execution_time')
            ))
        
        return exploit_id
    
    def get_top_targets(self, limit: int = 10) -> List[Dict]:
        """Get top priority targets"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT * FROM targets
                ORDER BY priority DESC, e_score DESC
                LIMIT ?
            ''', (limit,))
            
            return [dict(row) for row in cursor.fetchall()]
    
    def get_target_findings(self, target_id: str) -> List[Dict]:
        """Get all findings for a target"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT * FROM findings
                WHERE target_id = ?
                ORDER BY timestamp DESC
            ''', (target_id,))
            
            return [dict(row) for row in cursor.fetchall()]
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get database statistics"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            
            stats = {}
            
            # Count targets
            cursor.execute('SELECT COUNT(*) FROM targets')
            stats['total_targets'] = cursor.fetchone()[0]
            
            # Count findings
            cursor.execute('SELECT COUNT(*) FROM findings')
            stats['total_findings'] = cursor.fetchone()[0]
            
            # Count successful exploits
            cursor.execute('SELECT COUNT(*) FROM exploit_results WHERE success = 1')
            stats['successful_exploits'] = cursor.fetchone()[0]
            
            # Count crypto findings
            cursor.execute('SELECT COUNT(*) FROM crypto_findings')
            stats['crypto_findings'] = cursor.fetchone()[0]
            
            return stats
    
    def _generate_id(self) -> str:
        """Generate unique ID"""
        import hashlib
        import time
        return hashlib.md5(f"{time.time()}{os.urandom(16)}".encode()).hexdigest()[:16]

# Export
__all__ = ['UnifiedDatabaseLayer']

