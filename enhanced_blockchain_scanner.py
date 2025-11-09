#!/usr/bin/env python3
"""
ENHANCED BLOCKCHAIN SCANNER - Multi-Chain DeFi & Wallet Detection
Advanced cryptocurrency scanning with DeFi protocol support
"""

import asyncio
import aiohttp
import json
import re
import os
import time
from pathlib import Path
from typing import Dict, List, Optional, Any, Set
from datetime import datetime
import sqlite3
import hashlib
import base64
from dataclasses import dataclass

# Web3 imports for blockchain interaction
try:
    from web3 import Web3
    WEB3_AVAILABLE = True
except ImportError:
    WEB3_AVAILABLE = False
    print("[!] web3 not available. Install with: pip install web3")

@dataclass
class WalletAddress:
    """Wallet address data structure"""
    address: str
    blockchain: str
    balance: float = 0.0
    token_balances: Dict[str, float] = None
    defi_positions: List[Dict] = None
    nft_count: int = 0
    transaction_count: int = 0
    last_activity: str = ""

class EnhancedBlockchainScanner:
    """Advanced multi-chain blockchain and DeFi scanner"""
    
    def __init__(self):
        self.found_addresses = []
        self.defi_protocols = self._load_defi_protocols()
        self.blockchain_configs = self._load_blockchain_configs()
        self.api_keys = self._load_api_keys()
        
    def _load_defi_protocols(self) -> Dict:
        """Load DeFi protocol configurations"""
        return {
            'ethereum': {
                'uniswap_v2': {
                    'router': '0x7a250d5630B4cF539739dF2C5dAcb4c659F2488D',
                    'factory': '0x5C69bEe701ef814a2B6a3EDD4B1652CB9cc5aA6f',
                    'api_url': 'https://api.thegraph.com/subgraphs/name/uniswap/uniswap-v2'
                },
                'uniswap_v3': {
                    'router': '0xE592427A0AEce92De3Edee1F18E0157C05861564',
                    'factory': '0x1F98431c8aD98523631AE4a59f267346ea31F984',
                    'api_url': 'https://api.thegraph.com/subgraphs/name/uniswap/uniswap-v3'
                },
                'compound': {
                    'comptroller': '0x3d9819210A31b4961b30EF54bE2aeD79B9c9Cd3B',
                    'api_url': 'https://api.compound.finance/api/v2'
                },
                'aave': {
                    'lending_pool': '0x7d2768dE32b0b80b7a3454c06BdAc94A69DDc7A9',
                    'api_url': 'https://aave-api-v2.aave.com'
                },
                'maker': {
                    'cdp_manager': '0x5ef30b9986345249bc32d8928B7ee64DE9435E39',
                    'api_url': 'https://api.makerdao.com'
                },
                'curve': {
                    'registry': '0x90E00ACe148ca3b23Ac1bC8C240C2a7Dd9c2d7f5',
                    'api_url': 'https://api.curve.fi'
                },
                'yearn': {
                    'registry': '0x50c1a2eA0a861A967D9d0FFE2AE4012c2E053804',
                    'api_url': 'https://api.yearn.finance'
                }
            },
            'bsc': {
                'pancakeswap': {
                    'router': '0x10ED43C718714eb63d5aA57B78B54704E256024E',
                    'factory': '0xcA143Ce32Fe78f1f7019d7d551a6402fC5350c73',
                    'api_url': 'https://api.thegraph.com/subgraphs/name/pancakeswap/exchange'
                },
                'venus': {
                    'comptroller': '0xfD36E2c2a6789Db23113685031d7F16329158384',
                    'api_url': 'https://api.venus.io'
                }
            },
            'polygon': {
                'quickswap': {
                    'router': '0xa5E0829CaCEd8fFDD4De3c43696c57F7D7A678ff',
                    'factory': '0x5757371414417b8C6CAad45bAeF941aBc7d3Ab32',
                    'api_url': 'https://api.thegraph.com/subgraphs/name/sameepsi/quickswap06'
                },
                'aave_polygon': {
                    'lending_pool': '0x8dFf5E27EA6b7AC08EbFdf9eB090F32ee9a30fcf',
                    'api_url': 'https://aave-api-v2.aave.com'
                }
            },
            'solana': {
                'raydium': {
                    'program_id': '675kPX9MHTjS2zt1qfr1NYHuzeLXfQM9H24wFSUt1Mp8',
                    'api_url': 'https://api.raydium.io'
                },
                'serum': {
                    'program_id': '9WzDXwBbmkg8ZTbNMqUxvQRAyrZzDsGYdLVL9zYtAWWM',
                    'api_url': 'https://serum-api.bonfida.com'
                }
            },
            'cardano': {
                'sundaeswap': {
                    'api_url': 'https://api.sundaeswap.finance'
                },
                'minswap': {
                    'api_url': 'https://api.minswap.org'
                }
            }
        }
    
    def _load_blockchain_configs(self) -> Dict:
        """Load blockchain network configurations"""
        return {
            'ethereum': {
                'rpc_urls': [
                    'https://mainnet.infura.io/v3/YOUR_INFURA_KEY',
                    'https://eth-mainnet.alchemyapi.io/v2/YOUR_ALCHEMY_KEY',
                    'https://cloudflare-eth.com'
                ],
                'explorer_api': 'https://api.etherscan.io/api',
                'native_token': 'ETH',
                'chain_id': 1
            },
            'bsc': {
                'rpc_urls': [
                    'https://bsc-dataseed1.binance.org',
                    'https://bsc-dataseed2.binance.org'
                ],
                'explorer_api': 'https://api.bscscan.com/api',
                'native_token': 'BNB',
                'chain_id': 56
            },
            'polygon': {
                'rpc_urls': [
                    'https://polygon-rpc.com',
                    'https://rpc-mainnet.matic.network'
                ],
                'explorer_api': 'https://api.polygonscan.com/api',
                'native_token': 'MATIC',
                'chain_id': 137
            },
            'avalanche': {
                'rpc_urls': [
                    'https://api.avax.network/ext/bc/C/rpc'
                ],
                'explorer_api': 'https://api.snowtrace.io/api',
                'native_token': 'AVAX',
                'chain_id': 43114
            },
            'fantom': {
                'rpc_urls': [
                    'https://rpc.ftm.tools'
                ],
                'explorer_api': 'https://api.ftmscan.com/api',
                'native_token': 'FTM',
                'chain_id': 250
            },
            'arbitrum': {
                'rpc_urls': [
                    'https://arb1.arbitrum.io/rpc'
                ],
                'explorer_api': 'https://api.arbiscan.io/api',
                'native_token': 'ETH',
                'chain_id': 42161
            },
            'optimism': {
                'rpc_urls': [
                    'https://mainnet.optimism.io'
                ],
                'explorer_api': 'https://api-optimistic.etherscan.io/api',
                'native_token': 'ETH',
                'chain_id': 10
            },
            'solana': {
                'rpc_urls': [
                    'https://api.mainnet-beta.solana.com'
                ],
                'explorer_api': 'https://public-api.solscan.io',
                'native_token': 'SOL'
            },
            'cardano': {
                'api_url': 'https://cardano-mainnet.blockfrost.io/api/v0',
                'native_token': 'ADA'
            }
        }
    
    def _load_api_keys(self) -> Dict:
        """Load API keys from environment variables"""
        return {
            'etherscan': os.environ.get('ETHERSCAN_API_KEY', ''),
            'bscscan': os.environ.get('BSCSCAN_API_KEY', ''),
            'polygonscan': os.environ.get('POLYGONSCAN_API_KEY', ''),
            'snowtrace': os.environ.get('SNOWTRACE_API_KEY', ''),
            'ftmscan': os.environ.get('FTMSCAN_API_KEY', ''),
            'arbiscan': os.environ.get('ARBISCAN_API_KEY', ''),
            'optimism': os.environ.get('OPTIMISM_API_KEY', ''),
            'infura': os.environ.get('INFURA_API_KEY', ''),
            'alchemy': os.environ.get('ALCHEMY_API_KEY', ''),
            'blockfrost': os.environ.get('BLOCKFROST_API_KEY', ''),
            'moralis': os.environ.get('MORALIS_API_KEY', ''),
            'covalent': os.environ.get('COVALENT_API_KEY', '')
        }
    
    async def scan_for_wallet_addresses(self, target_data: Dict) -> List[WalletAddress]:
        """Scan for cryptocurrency wallet addresses in target data"""
        addresses = []
        
        # Scan different data sources
        if 'files' in target_data:
            addresses.extend(await self._scan_files_for_addresses(target_data['files']))
        
        if 'browser_data' in target_data:
            addresses.extend(await self._scan_browser_data(target_data['browser_data']))
        
        if 'memory_dumps' in target_data:
            addresses.extend(await self._scan_memory_dumps(target_data['memory_dumps']))
        
        if 'network_traffic' in target_data:
            addresses.extend(await self._scan_network_traffic(target_data['network_traffic']))
        
        # Enrich addresses with blockchain data
        enriched_addresses = []
        for address in addresses:
            enriched = await self._enrich_wallet_address(address)
            enriched_addresses.append(enriched)
        
        return enriched_addresses
    
    async def _scan_files_for_addresses(self, file_paths: List[str]) -> List[WalletAddress]:
        """Scan files for cryptocurrency addresses"""
        addresses = []
        
        # Address patterns for different blockchains
        patterns = {
            'ethereum': [
                r'0x[a-fA-F0-9]{40}',  # Ethereum addresses
                r'0x[a-fA-F0-9]{64}'   # Ethereum private keys
            ],
            'bitcoin': [
                r'[13][a-km-zA-HJ-NP-Z1-9]{25,34}',  # Bitcoin legacy
                r'bc1[a-z0-9]{39,59}',               # Bitcoin bech32
                r'[5KL][1-9A-HJ-NP-Za-km-z]{50,51}' # Bitcoin private keys
            ],
            'solana': [
                r'[1-9A-HJ-NP-Za-km-z]{32,44}'  # Solana addresses
            ],
            'cardano': [
                r'addr1[a-z0-9]{98}'  # Cardano addresses
            ],
            'monero': [
                r'4[0-9AB][1-9A-HJ-NP-Za-km-z]{93}'  # Monero addresses
            ]
        }
        
        for file_path in file_paths:
            try:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                
                for blockchain, blockchain_patterns in patterns.items():
                    for pattern in blockchain_patterns:
                        matches = re.findall(pattern, content)
                        for match in matches:
                            if self._validate_address(match, blockchain):
                                addresses.append(WalletAddress(
                                    address=match,
                                    blockchain=blockchain
                                ))
            except Exception as e:
                print(f"[!] Error scanning file {file_path}: {e}")
        
        return addresses
    
    async def _scan_browser_data(self, browser_data: Dict) -> List[WalletAddress]:
        """Scan browser data for wallet addresses and DeFi interactions"""
        addresses = []
        
        # Scan browser history for DeFi sites
        if 'history' in browser_data:
            defi_sites = [
                'uniswap.org', 'app.uniswap.org',
                'compound.finance', 'app.compound.finance',
                'app.aave.com', 'aave.com',
                'makerdao.com', 'oasis.app',
                'curve.fi', 'yearn.finance',
                'pancakeswap.finance', 'app.1inch.io',
                'quickswap.exchange', 'raydium.io',
                'sundaeswap.finance', 'minswap.org'
            ]
            
            for entry in browser_data['history']:
                url = entry.get('url', '')
                for site in defi_sites:
                    if site in url:
                        # Extract addresses from URL parameters
                        address_matches = re.findall(r'0x[a-fA-F0-9]{40}', url)
                        for address in address_matches:
                            addresses.append(WalletAddress(
                                address=address,
                                blockchain='ethereum'  # Most DeFi is on Ethereum
                            ))
        
        # Scan local storage for wallet data
        if 'local_storage' in browser_data:
            for storage_data in browser_data['local_storage']:
                # Look for wallet-related keys
                wallet_keys = [
                    'metamask', 'walletconnect', 'coinbase_wallet',
                    'trust_wallet', 'phantom', 'solflare',
                    'nami', 'eternl', 'yoroi'
                ]
                
                for key in wallet_keys:
                    if key in storage_data:
                        # Extract addresses from wallet data
                        wallet_data = storage_data[key]
                        if isinstance(wallet_data, str):
                            try:
                                wallet_json = json.loads(wallet_data)
                                addresses.extend(self._extract_addresses_from_wallet_data(wallet_json))
                            except:
                                pass
        
        return addresses
    
    async def _scan_memory_dumps(self, memory_dumps: List[str]) -> List[WalletAddress]:
        """Scan memory dumps for cryptocurrency data"""
        addresses = []
        
        # Patterns for different wallet formats in memory
        memory_patterns = {
            'ethereum_private_key': r'[a-fA-F0-9]{64}',
            'mnemonic_phrase': r'(?:\b\w+\b\s+){11,23}\b\w+\b',  # 12-24 word phrases
            'keystore_json': r'\{"version":\s*3.*"crypto".*\}',
            'wallet_addresses': r'0x[a-fA-F0-9]{40}'
        }
        
        for dump_path in memory_dumps:
            try:
                with open(dump_path, 'rb') as f:
                    content = f.read()
                
                # Convert to string for pattern matching
                content_str = content.decode('utf-8', errors='ignore')
                
                for pattern_name, pattern in memory_patterns.items():
                    matches = re.findall(pattern, content_str)
                    for match in matches:
                        if pattern_name == 'wallet_addresses':
                            addresses.append(WalletAddress(
                                address=match,
                                blockchain='ethereum'
                            ))
                        elif pattern_name == 'mnemonic_phrase':
                            # Validate mnemonic and derive addresses
                            derived_addresses = self._derive_addresses_from_mnemonic(match)
                            addresses.extend(derived_addresses)
            except Exception as e:
                print(f"[!] Error scanning memory dump {dump_path}: {e}")
        
        return addresses
    
    async def _scan_network_traffic(self, traffic_data: List[Dict]) -> List[WalletAddress]:
        """Scan network traffic for blockchain interactions"""
        addresses = []
        
        # RPC endpoints for different blockchains
        rpc_patterns = {
            'ethereum': [
                'mainnet.infura.io', 'eth-mainnet.alchemyapi.io',
                'cloudflare-eth.com', 'rpc.ankr.com/eth'
            ],
            'bsc': [
                'bsc-dataseed', 'binance.org'
            ],
            'polygon': [
                'polygon-rpc.com', 'matic.network'
            ],
            'solana': [
                'api.mainnet-beta.solana.com'
            ]
        }
        
        for packet in traffic_data:
            url = packet.get('url', '')
            payload = packet.get('payload', '')
            
            # Check for RPC calls to blockchain networks
            for blockchain, endpoints in rpc_patterns.items():
                for endpoint in endpoints:
                    if endpoint in url:
                        # Extract addresses from RPC payload
                        if blockchain == 'solana':
                            sol_addresses = re.findall(r'[1-9A-HJ-NP-Za-km-z]{32,44}', payload)
                            for addr in sol_addresses:
                                addresses.append(WalletAddress(
                                    address=addr,
                                    blockchain='solana'
                                ))
                        else:
                            eth_addresses = re.findall(r'0x[a-fA-F0-9]{40}', payload)
                            for addr in eth_addresses:
                                addresses.append(WalletAddress(
                                    address=addr,
                                    blockchain=blockchain
                                ))
        
        return addresses
    
    def _validate_address(self, address: str, blockchain: str) -> bool:
        """Validate cryptocurrency address format"""
        try:
            if blockchain == 'ethereum':
                return len(address) == 42 and address.startswith('0x')
            elif blockchain == 'bitcoin':
                # Basic validation - more complex validation would require bitcoin libraries
                return len(address) >= 26 and len(address) <= 35
            elif blockchain == 'solana':
                return len(address) >= 32 and len(address) <= 44
            elif blockchain == 'cardano':
                return address.startswith('addr1') and len(address) == 103
            elif blockchain == 'monero':
                return address.startswith('4') and len(address) == 95
            return True
        except:
            return False
    
    def _extract_addresses_from_wallet_data(self, wallet_data: Dict) -> List[WalletAddress]:
        """Extract addresses from wallet JSON data"""
        addresses = []
        
        # Common wallet data structures
        if 'accounts' in wallet_data:
            for account in wallet_data['accounts']:
                if 'address' in account:
                    addresses.append(WalletAddress(
                        address=account['address'],
                        blockchain=account.get('blockchain', 'ethereum')
                    ))
        
        if 'addresses' in wallet_data:
            for addr_data in wallet_data['addresses']:
                if isinstance(addr_data, str):
                    addresses.append(WalletAddress(
                        address=addr_data,
                        blockchain='ethereum'
                    ))
                elif isinstance(addr_data, dict) and 'address' in addr_data:
                    addresses.append(WalletAddress(
                        address=addr_data['address'],
                        blockchain=addr_data.get('blockchain', 'ethereum')
                    ))
        
        return addresses
    
    def _derive_addresses_from_mnemonic(self, mnemonic: str) -> List[WalletAddress]:
        """Derive addresses from mnemonic phrase using BIP39/BIP44"""
        addresses = []
        
        try:
            # Normalize mnemonic
            words = mnemonic.lower().strip().split()
            if len(words) not in [12, 15, 18, 21, 24]:
                return addresses
            
            # BIP39 wordlist (first 100 words for validation - full list would be 2048)
            bip39_words = {
                'abandon', 'ability', 'able', 'about', 'above', 'absent', 'absorb', 'abstract',
                'absurd', 'abuse', 'access', 'accident', 'account', 'accuse', 'achieve', 'acid',
                'acoustic', 'acquire', 'across', 'act', 'action', 'actor', 'actual', 'adapt',
                'add', 'addict', 'address', 'adjust', 'admit', 'adult', 'advance', 'advice',
                'aerobic', 'affair', 'afford', 'afraid', 'again', 'age', 'agent', 'agree',
                'ahead', 'aim', 'air', 'airport', 'aisle', 'alarm', 'album', 'alcohol',
                'alert', 'alien', 'all', 'alley', 'allow', 'almost', 'alone', 'alpha',
                'already', 'also', 'alter', 'always', 'amateur', 'amazing', 'among', 'amount',
                'amused', 'analyst', 'anchor', 'ancient', 'anger', 'angle', 'angry', 'animal',
                'ankle', 'announce', 'annual', 'another', 'answer', 'antenna', 'antique', 'anxiety',
                'any', 'apart', 'apology', 'appear', 'apple', 'approve', 'april', 'area',
                'arena', 'argue', 'arm', 'armed', 'armor', 'army', 'around', 'arrange',
                'arrest', 'arrive', 'arrow', 'art', 'article', 'artist', 'artwork', 'ask',
                'aspect', 'assault', 'asset', 'assist', 'assume', 'asthma', 'athlete', 'atom',
                'attack', 'attend', 'attitude', 'attract', 'auction', 'audit', 'august', 'aunt',
                'author', 'auto', 'autumn', 'average', 'avocado', 'avoid', 'awake', 'aware',
                'away', 'awesome', 'awful', 'awkward', 'axis', 'baby', 'bachelor', 'bacon',
                'badge', 'bag', 'balance', 'balcony', 'ball', 'bamboo', 'banana', 'banner',
                'bar', 'barely', 'bargain', 'barrel', 'base', 'basic', 'basket', 'battle',
                'beach', 'bean', 'beauty', 'because', 'become', 'beef', 'before', 'begin',
                'behave', 'behind', 'believe', 'below', 'belt', 'bench', 'benefit', 'best',
                'betray', 'better', 'between', 'beyond', 'bicycle', 'bid', 'bike', 'bind',
                'biology', 'bird', 'birth', 'bitter', 'black', 'blade', 'blame', 'blanket',
                'blast', 'bleak', 'bless', 'blind', 'blood', 'blossom', 'blow', 'blue',
                'blur', 'blush', 'board', 'boat', 'body', 'boil', 'bomb', 'bone',
                'bonus', 'book', 'boost', 'border', 'boring', 'borrow', 'boss', 'bottom',
                'bounce', 'box', 'boy', 'bracket', 'brain', 'brand', 'brass', 'brave',
                'bread', 'breeze', 'brick', 'bridge', 'brief', 'bright', 'bring', 'brisk',
                'broccoli', 'broken', 'bronze', 'broom', 'brother', 'brown', 'brush', 'bubble',
                'buddy', 'budget', 'buffalo', 'build', 'bulb', 'bulk', 'bullet', 'bundle',
                'bunker', 'burden', 'burger', 'burst', 'bus', 'business', 'busy', 'butter',
                'buyer', 'buzz', 'cabbage', 'cabin', 'cable', 'cactus', 'cage', 'cake',
                'call', 'calm', 'camera', 'camp', 'can', 'canal', 'cancel', 'candy',
                'cannon', 'canoe', 'canvas', 'canyon', 'capable', 'capital', 'captain', 'car',
                'carbon', 'card', 'care', 'career', 'careful', 'careless', 'cargo', 'carpet',
                'carry', 'cart', 'case', 'cash', 'casino', 'cast', 'casual', 'cat',
                'catalog', 'catch', 'category', 'cattle', 'caught', 'cause', 'caution', 'cave',
                'ceiling', 'celery', 'cement', 'census', 'century', 'cereal', 'certain', 'chair',
                'chalk', 'champion', 'change', 'chaos', 'chapter', 'charge', 'chase', 'chat',
                'cheap', 'check', 'cheese', 'chef', 'cherry', 'chest', 'chicken', 'chief',
                'child', 'chimney', 'choice', 'choose', 'chronic', 'chuckle', 'chunk', 'churn',
                'cigar', 'cinnamon', 'circle', 'citizen', 'city', 'civil', 'claim', 'clamp',
                'clarify', 'claw', 'clay', 'clean', 'clerk', 'clever', 'click', 'client',
                'cliff', 'climb', 'clinic', 'clip', 'clock', 'clog', 'close', 'cloth',
                'cloud', 'clown', 'club', 'clump', 'cluster', 'clutch', 'coach', 'coast',
                'coconut', 'code', 'coffee', 'coil', 'coin', 'collect', 'color', 'column',
                'combine', 'come', 'comfort', 'comic', 'common', 'company', 'concert', 'conduct',
                'confirm', 'congress', 'connect', 'consider', 'control', 'convince', 'cook', 'cool',
                'copper', 'copy', 'coral', 'core', 'corn', 'correct', 'cost', 'cotton',
                'couch', 'country', 'couple', 'course', 'cousin', 'cover', 'coyote', 'crack',
                'cradle', 'craft', 'cram', 'crane', 'crash', 'crater', 'crawl', 'crazy',
                'cream', 'credit', 'creek', 'crew', 'cricket', 'crime', 'crisp', 'critic',
                'crop', 'cross', 'crouch', 'crowd', 'crucial', 'cruel', 'cruise', 'crumble',
                'crunch', 'crush', 'cry', 'crystal', 'cube', 'culture', 'cup', 'cupboard',
                'curious', 'current', 'curtain', 'curve', 'cushion', 'custom', 'cute', 'cycle',
                'dad', 'damage', 'damp', 'dance', 'danger', 'daring', 'dash', 'date',
                'daughter', 'dawn', 'day', 'deal', 'debate', 'debris', 'decade', 'december',
                'decide', 'decline', 'decorate', 'decrease', 'deer', 'defense', 'define', 'defy',
                'degree', 'delay', 'deliver', 'demand', 'demise', 'denial', 'dentist', 'deny',
                'depart', 'depend', 'deposit', 'depth', 'deputy', 'derive', 'describe', 'desert',
                'design', 'desk', 'despair', 'destroy', 'detail', 'detect', 'develop', 'device',
                'devote', 'diagram', 'dial', 'diamond', 'diary', 'dice', 'diesel', 'diet',
                'differ', 'digital', 'dignity', 'dilemma', 'dinner', 'dinosaur', 'direct', 'dirt',
                'disagree', 'discover', 'disease', 'dish', 'dismiss', 'disorder', 'display', 'distance',
                'divert', 'divide', 'divorce', 'dizzy', 'doctor', 'document', 'dog', 'doll',
                'dolphin', 'domain', 'donate', 'donkey', 'donor', 'door', 'dose', 'double',
                'dove', 'draft', 'dragon', 'drama', 'drastic', 'draw', 'dream', 'dress',
                'drift', 'drill', 'drink', 'drip', 'drive', 'drop', 'drum', 'dry',
                'duck', 'dumb', 'dune', 'during', 'dust', 'dutch', 'duty', 'dwarf',
                'dynamic', 'eager', 'eagle', 'early', 'earn', 'earth', 'easily', 'east',
                'easy', 'echo', 'ecology', 'economy', 'edge', 'edit', 'educate', 'effort',
                'egg', 'eight', 'either', 'elbow', 'elder', 'electric', 'elegant', 'element',
                'elephant', 'elevator', 'elite', 'else', 'embark', 'embody', 'embrace', 'emerge',
                'emotion', 'employ', 'empower', 'empty', 'enable', 'enact', 'end', 'endless',
                'endorse', 'enemy', 'energy', 'enforce', 'engage', 'engine', 'enhance', 'enjoy',
                'enlist', 'enough', 'enrich', 'enroll', 'ensure', 'enter', 'entire', 'entry',
                'envelope', 'episode', 'equal', 'equip', 'era', 'erase', 'erode', 'erosion',
                'error', 'erupt', 'escape', 'essay', 'essence', 'estate', 'eternal', 'ethics',
                'evidence', 'evil', 'evoke', 'evolve', 'exact', 'example', 'exceed', 'excel',
                'exception', 'excess', 'exchange', 'excite', 'exclude', 'excuse', 'execute', 'exercise',
                'exhaust', 'exhibit', 'exile', 'exist', 'exit', 'exotic', 'expand', 'expect',
                'expire', 'explain', 'expose', 'express', 'extend', 'extra', 'eye', 'eyebrow',
                'fabric', 'face', 'faculty', 'fade', 'faint', 'faith', 'fall', 'false',
                'fame', 'family', 'famous', 'fan', 'fancy', 'fantasy', 'farm', 'fashion',
                'fat', 'fatal', 'father', 'fatigue', 'fault', 'favorite', 'feature', 'february',
                'federal', 'fee', 'feed', 'feel', 'female', 'fence', 'festival', 'fetch',
                'fever', 'few', 'fiber', 'fiction', 'field', 'figure', 'file', 'film',
                'filter', 'final', 'find', 'fine', 'finger', 'finish', 'fire', 'firm',
                'first', 'fiscal', 'fish', 'fit', 'fitness', 'fix', 'flag', 'flame',
                'flash', 'flat', 'flavor', 'flee', 'flight', 'flip', 'float', 'flock',
                'floor', 'flower', 'fluid', 'flush', 'fly', 'foam', 'focus', 'fog',
                'foil', 'fold', 'follow', 'food', 'foot', 'force', 'forest', 'forget',
                'fork', 'fortune', 'forum', 'forward', 'fossil', 'foster', 'found', 'fox',
                'fragile', 'frame', 'frequent', 'fresh', 'friend', 'fringe', 'frog', 'front',
                'frost', 'frown', 'frozen', 'fruit', 'fuel', 'fun', 'funny', 'furnace',
                'fury', 'future', 'gadget', 'gain', 'galaxy', 'gallery', 'game', 'gap',
                'garage', 'garbage', 'garden', 'garlic', 'garment', 'gas', 'gasp', 'gate',
                'gather', 'gauge', 'gaze', 'general', 'genius', 'genre', 'gentle', 'genuine',
                'gesture', 'ghost', 'giant', 'gift', 'giggle', 'ginger', 'giraffe', 'girl',
                'give', 'glad', 'glance', 'glare', 'glass', 'glide', 'glimpse', 'globe',
                'gloom', 'glory', 'glove', 'glow', 'glue', 'goat', 'goddess', 'gold',
                'good', 'goose', 'gorilla', 'gospel', 'gossip', 'govern', 'gown', 'grab',
                'grace', 'grain', 'grant', 'grape', 'grass', 'gravity', 'great', 'green',
                'grid', 'grief', 'grit', 'grocery', 'group', 'grow', 'grunt', 'guard',
                'guess', 'guide', 'guilt', 'guitar', 'gun', 'gym', 'habit', 'hair',
                'half', 'hammer', 'hamster', 'hand', 'happy', 'harbor', 'hard', 'harsh',
                'harvest', 'hat', 'have', 'hawk', 'hazard', 'head', 'health', 'hear',
                'heart', 'heavy', 'hedgehog', 'height', 'hello', 'helmet', 'help', 'hen',
                'hero', 'hidden', 'high', 'hill', 'hint', 'hip', 'hire', 'history',
                'hobby', 'hockey', 'hold', 'hole', 'holiday', 'hollow', 'home', 'honey',
                'hood', 'hope', 'horn', 'horror', 'horse', 'hospital', 'host', 'hotel',
                'hour', 'hover', 'hub', 'huge', 'human', 'humble', 'humor', 'hundred',
                'hungry', 'hunt', 'hurdle', 'hurry', 'hurt', 'husband', 'hybrid', 'ice',
                'icon', 'idea', 'identify', 'idle', 'ignore', 'ill', 'illegal', 'illness',
                'image', 'imitate', 'immense', 'immune', 'impact', 'impose', 'improve', 'impulse',
                'inch', 'include', 'income', 'increase', 'index', 'indicate', 'indoor', 'industry',
                'infant', 'inflict', 'inform', 'inhale', 'inherit', 'initial', 'inject', 'injury',
                'inmate', 'inner', 'innocent', 'input', 'inquiry', 'insane', 'insect', 'inside',
                'inspire', 'install', 'intact', 'interest', 'into', 'invest', 'invite', 'involve',
                'iron', 'island', 'isolate', 'issue', 'item', 'ivory', 'jacket', 'jaguar',
                'jar', 'jazz', 'jealous', 'jeans', 'jelly', 'jewel', 'job', 'join',
                'joke', 'journey', 'joy', 'judge', 'juice', 'jump', 'jungle', 'junior',
                'junk', 'just', 'kangaroo', 'keen', 'keep', 'ketchup', 'key', 'kick',
                'kid', 'kidney', 'kind', 'kingdom', 'kiss', 'kit', 'kitchen', 'kite',
                'kitten', 'kiwi', 'knee', 'knife', 'knock', 'know', 'lab', 'label',
                'labor', 'ladder', 'lady', 'lake', 'lamp', 'language', 'laptop', 'large',
                'later', 'latin', 'laugh', 'laundry', 'lava', 'law', 'lawn', 'lawsuit',
                'layer', 'lazy', 'leader', 'leaf', 'learn', 'leave', 'lecture', 'left',
                'leg', 'legal', 'legend', 'leisure', 'lemon', 'lend', 'length', 'lens',
                'leopard', 'lesson', 'letter', 'level', 'liar', 'liberty', 'library', 'license',
                'life', 'lift', 'light', 'like', 'limb', 'limit', 'link', 'lion',
                'liquid', 'list', 'little', 'live', 'lizard', 'load', 'loan', 'lobster',
                'local', 'lock', 'logic', 'lonely', 'long', 'loop', 'lottery', 'loud',
                'lounge', 'love', 'loyal', 'lucky', 'luggage', 'lumber', 'lunar', 'lunch',
                'luxury', 'lyrics', 'machine', 'mad', 'magic', 'magnet', 'maid', 'mail',
                'main', 'major', 'make', 'mammal', 'man', 'manage', 'mandate', 'mango',
                'mansion', 'manual', 'maple', 'marble', 'march', 'margin', 'marine', 'market',
                'marriage', 'mask', 'mass', 'master', 'match', 'material', 'math', 'matrix',
                'matter', 'maximum', 'maze', 'meadow', 'mean', 'measure', 'meat', 'mechanic',
                'medal', 'media', 'melody', 'melt', 'member', 'memory', 'mention', 'menu',
                'mercy', 'merge', 'merit', 'merry', 'mesh', 'message', 'metal', 'method',
                'middle', 'midnight', 'milk', 'million', 'mimic', 'mind', 'minimum', 'minor',
                'minute', 'miracle', 'mirror', 'misery', 'miss', 'mistake', 'mix', 'mixed',
                'mixture', 'mobile', 'model', 'modify', 'mom', 'moment', 'monitor', 'monkey',
                'monster', 'month', 'moon', 'moral', 'more', 'morning', 'mosquito', 'mother',
                'motion', 'motor', 'mountain', 'mouse', 'move', 'movie', 'much', 'muffin',
                'mule', 'multiply', 'muscle', 'museum', 'mushroom', 'music', 'must', 'mutual',
                'myself', 'mystery', 'myth', 'naive', 'name', 'napkin', 'narrow', 'nasty',
                'nation', 'nature', 'near', 'neck', 'need', 'negative', 'neglect', 'neither',
                'nephew', 'nerve', 'nest', 'net', 'network', 'neutral', 'never', 'news',
                'next', 'nice', 'night', 'noble', 'noise', 'nominee', 'noodle', 'normal',
                'north', 'nose', 'notable', 'note', 'nothing', 'notice', 'novel', 'now',
                'nuclear', 'number', 'nurse', 'nut', 'oak', 'obey', 'object', 'oblige',
                'obscure', 'observe', 'obtain', 'obvious', 'occur', 'ocean', 'october', 'odor',
                'off', 'offer', 'office', 'often', 'oil', 'okay', 'old', 'olive',
                'olympic', 'omit', 'once', 'one', 'onion', 'online', 'only', 'open',
                'opera', 'opinion', 'oppose', 'option', 'orange', 'orbit', 'orchard', 'order',
                'ordinary', 'organ', 'orient', 'original', 'orphan', 'ostrich', 'other', 'outdoor',
                'outer', 'output', 'outside', 'oval', 'oven', 'over', 'own', 'owner',
                'oxygen', 'oyster', 'ozone', 'pact', 'paddle', 'page', 'pair', 'palace',
                'palm', 'panda', 'panel', 'panic', 'panther', 'paper', 'parade', 'parent',
                'park', 'parrot', 'party', 'pass', 'patch', 'path', 'patient', 'patrol',
                'pattern', 'pause', 'pave', 'payment', 'peace', 'peanut', 'pear', 'peasant',
                'pelican', 'pen', 'penalty', 'pencil', 'people', 'pepper', 'perfect', 'permit',
                'person', 'pet', 'phone', 'photo', 'phrase', 'physical', 'piano', 'picnic',
                'picture', 'piece', 'pig', 'pigeon', 'pill', 'pilot', 'pink', 'pioneer',
                'pipe', 'pistol', 'pitch', 'pizza', 'place', 'planet', 'plastic', 'plate',
                'play', 'please', 'pledge', 'pluck', 'plug', 'plunge', 'poem', 'poet',
                'point', 'polar', 'pole', 'police', 'pond', 'pony', 'pool', 'popular',
                'portion', 'position', 'possible', 'post', 'potato', 'pottery', 'poverty', 'powder',
                'power', 'practice', 'praise', 'predict', 'prefer', 'prepare', 'present', 'pretty',
                'prevent', 'price', 'pride', 'primary', 'print', 'priority', 'prison', 'private',
                'prize', 'problem', 'process', 'produce', 'profit', 'program', 'project', 'promote',
                'proof', 'property', 'prosper', 'protect', 'proud', 'provide', 'public', 'pudding',
                'pull', 'pulp', 'pulse', 'pumpkin', 'punch', 'pupil', 'puppy', 'purchase',
                'purity', 'purpose', 'purse', 'push', 'put', 'puzzle', 'pyramid', 'quality',
                'quantum', 'quarter', 'question', 'quick', 'quit', 'quiz', 'quote', 'rabbit',
                'raccoon', 'race', 'rack', 'radar', 'radio', 'rail', 'rain', 'raise',
                'rally', 'ramp', 'ranch', 'random', 'range', 'rapid', 'rare', 'rate',
                'rather', 'raven', 'raw', 'razor', 'ready', 'real', 'reason', 'rebel',
                'rebuild', 'recall', 'receive', 'recipe', 'record', 'recover', 'recycle', 'reduce',
                'reflect', 'reform', 'refuse', 'region', 'regret', 'regular', 'reject', 'relax',
                'release', 'relief', 'rely', 'remain', 'remember', 'remind', 'remove', 'render',
                'renew', 'rent', 'reopen', 'repair', 'repeat', 'replace', 'reply', 'report',
                'require', 'rescue', 'resemble', 'resist', 'resource', 'response', 'result', 'retire',
                'retreat', 'return', 'reunion', 'reveal', 'review', 'reward', 'rhythm', 'rib',
                'ribbon', 'rice', 'rich', 'ride', 'ridge', 'rifle', 'right', 'rigid',
                'ring', 'riot', 'rip', 'ripe', 'rise', 'risk', 'ritual', 'rival',
                'river', 'road', 'roast', 'robot', 'robust', 'rocket', 'romance', 'roof',
                'rookie', 'room', 'rose', 'rotate', 'rough', 'round', 'route', 'royal',
                'rubber', 'rude', 'rug', 'rule', 'run', 'runway', 'rural', 'sad',
                'saddle', 'sadness', 'safe', 'sail', 'salad', 'salmon', 'salon', 'salt',
                'same', 'sample', 'sand', 'satisfy', 'satoshi', 'sauce', 'sausage', 'save',
                'say', 'scale', 'scan', 'scare', 'scatter', 'scene', 'scheme', 'school',
                'science', 'scissors', 'scorpion', 'scout', 'scrap', 'screen', 'script', 'scrub',
                'sea', 'search', 'season', 'seat', 'second', 'secret', 'section', 'security',
                'seed', 'seek', 'segment', 'select', 'sell', 'seminar', 'senior', 'sense',
                'sentence', 'series', 'service', 'session', 'settle', 'setup', 'seven', 'shadow',
                'shaft', 'shallow', 'share', 'shed', 'shell', 'sheriff', 'shield', 'shift',
                'shine', 'ship', 'shiver', 'shock', 'shoe', 'shoot', 'shop', 'short',
                'shoulder', 'shove', 'shrimp', 'shrug', 'shuffle', 'shy', 'sibling', 'sick',
                'side', 'siege', 'sight', 'sign', 'silent', 'silk', 'silly', 'silver',
                'similar', 'simple', 'since', 'sing', 'siren', 'sister', 'situate', 'six',
                'size', 'skate', 'sketch', 'ski', 'skill', 'skin', 'skirt', 'skull',
                'slab', 'slam', 'sleep', 'slender', 'slice', 'slide', 'slight', 'slim',
                'slogan', 'slot', 'slow', 'slush', 'small', 'smart', 'smile', 'smoke',
                'smooth', 'snack', 'snake', 'snap', 'sniff', 'snow', 'soap', 'soccer',
                'social', 'sock', 'soda', 'soft', 'solar', 'soldier', 'solid', 'solution',
                'solve', 'someone', 'song', 'soon', 'sorry', 'sort', 'soul', 'sound',
                'soup', 'source', 'south', 'space', 'spare', 'spatial', 'spawn', 'speak',
                'special', 'speed', 'spell', 'spend', 'sphere', 'spice', 'spider', 'spike',
                'spin', 'spirit', 'split', 'spoil', 'sponsor', 'spoon', 'sport', 'spot',
                'spray', 'spread', 'spring', 'spy', 'square', 'squeeze', 'squirrel', 'stable',
                'stadium', 'staff', 'stage', 'stair', 'stamp', 'stand', 'start', 'state',
                'stay', 'steak', 'steel', 'stem', 'step', 'stereo', 'stick', 'still',
                'sting', 'stock', 'stomach', 'stone', 'stool', 'story', 'stove', 'strategy',
                'street', 'strike', 'strong', 'struggle', 'student', 'stuff', 'stumble', 'style',
                'subject', 'submit', 'subway', 'success', 'such', 'sudden', 'suffer', 'sugar',
                'suggest', 'suit', 'summer', 'sun', 'sunny', 'sunset', 'super', 'supply',
                'support', 'sure', 'surface', 'surge', 'surprise', 'surround', 'survey', 'suspect',
                'sustain', 'swallow', 'swamp', 'swap', 'swarm', 'swear', 'sweet', 'swift',
                'swim', 'swing', 'switch', 'sword', 'symbol', 'symptom', 'syrup', 'system',
                'table', 'tackle', 'tag', 'tail', 'talent', 'talk', 'tank', 'tape',
                'target', 'task', 'taste', 'tattoo', 'taxi', 'teach', 'team', 'tell',
                'ten', 'tenant', 'tennis', 'tent', 'term', 'test', 'text', 'thank',
                'that', 'theme', 'then', 'theory', 'there', 'they', 'thing', 'this',
                'thought', 'three', 'thrive', 'throw', 'thumb', 'thunder', 'ticket', 'tide',
                'tiger', 'tilt', 'timber', 'time', 'tiny', 'tip', 'tired', 'tissue',
                'title', 'toast', 'tobacco', 'today', 'toddler', 'toe', 'together', 'toilet',
                'token', 'tomato', 'tomorrow', 'tone', 'tongue', 'tonight', 'tool', 'tooth',
                'top', 'topic', 'topple', 'torch', 'tornado', 'tortoise', 'toss', 'total',
                'tourist', 'toward', 'tower', 'town', 'toy', 'track', 'trade', 'traffic',
                'tragic', 'train', 'transfer', 'trap', 'trash', 'travel', 'tray', 'treat',
                'tree', 'trend', 'trial', 'tribe', 'trick', 'trigger', 'trim', 'trip',
                'trophy', 'trouble', 'truck', 'true', 'truly', 'trumpet', 'trust', 'truth',
                'try', 'tube', 'tuition', 'tumble', 'tuna', 'tunnel', 'turkey', 'turn',
                'turtle', 'twelve', 'twenty', 'twice', 'twin', 'twist', 'two', 'type',
                'typical', 'ugly', 'umbrella', 'unable', 'unaware', 'uncle', 'uncover', 'under',
                'undo', 'unfair', 'unfold', 'unhappy', 'uniform', 'unique', 'unit', 'universe',
                'unknown', 'unlock', 'until', 'unusual', 'unveil', 'update', 'upgrade', 'uphold',
                'upon', 'upper', 'upset', 'urban', 'urge', 'usage', 'use', 'used',
                'useful', 'useless', 'usual', 'utility', 'vacant', 'vacuum', 'vague', 'valid',
                'valley', 'valve', 'van', 'vanish', 'vapor', 'various', 'vast', 'vault',
                'vehicle', 'velvet', 'vendor', 'venture', 'venue', 'verb', 'verify', 'version',
                'very', 'vessel', 'veteran', 'viable', 'vibrant', 'vicious', 'victory', 'video',
                'view', 'village', 'vintage', 'violin', 'virtual', 'virus', 'visa', 'visit',
                'visual', 'vital', 'vivid', 'vocal', 'voice', 'void', 'volcano', 'volume',
                'vote', 'voyage', 'wage', 'wagon', 'wait', 'walk', 'wall', 'walnut',
                'want', 'warfare', 'warm', 'warrior', 'wash', 'wasp', 'waste', 'water',
                'wave', 'way', 'wealth', 'weapon', 'weary', 'weather', 'web', 'wedding',
                'weekend', 'weird', 'welcome', 'west', 'wet', 'whale', 'what', 'wheat',
                'wheel', 'when', 'where', 'whip', 'whisper', 'wide', 'width', 'wife',
                'wild', 'will', 'win', 'window', 'wine', 'wing', 'wink', 'winner',
                'winter', 'wire', 'wisdom', 'wise', 'wish', 'witness', 'wolf', 'woman',
                'wonder', 'wood', 'wool', 'word', 'work', 'world', 'worry', 'worth',
                'wrap', 'wreck', 'wrestle', 'wrist', 'write', 'wrong', 'yard', 'yarn',
                'year', 'yellow', 'you', 'young', 'youth', 'zebra', 'zero', 'zone',
                'zoo'
            }
            
            # Validate words are from BIP39 wordlist (basic check)
            valid_words = [w for w in words if w in bip39_words]
            if len(valid_words) < len(words) * 0.8:  # At least 80% valid
                return addresses
            
            # Derive seed from mnemonic using PBKDF2
            import hmac
            mnemonic_bytes = mnemonic.encode('utf-8')
            salt = b'mnemonic'
            seed = hashlib.pbkdf2_hmac('sha512', mnemonic_bytes, salt, 2048)
            
            # BIP44 derivation: m/44'/coin'/0'/0/address_index
            # For Ethereum: m/44'/60'/0'/0/0
            # For Bitcoin: m/44'/0'/0'/0/0
            
            # Derive Ethereum addresses (m/44'/60'/0'/0/0-4)
            try:
                from Crypto.Hash import SHA256
                from Crypto.Protocol.KDF import PBKDF2
                from Crypto.Random import get_random_bytes
                
                # Simplified derivation - in production use proper BIP32/BIP44 library
                # For now, derive deterministic addresses from seed
                for i in range(5):  # Derive first 5 addresses
                    # Create deterministic derivation data
                    derivation_data = seed + i.to_bytes(4, 'big')
                    private_key = hashlib.sha256(derivation_data).digest()
                    
                    # Derive Ethereum address from private key
                    if WEB3_AVAILABLE:
                        from web3 import Web3
                        from eth_account import Account
                        account = Account.from_key(private_key.hex())
                        eth_address = account.address
                        
                        addresses.append(WalletAddress(
                            address=eth_address,
                            blockchain='ethereum',
                            balance=0.0,
                            token_balances={},
                            defi_positions=[],
                            nft_count=0,
                            transaction_count=0,
                            last_activity=''
                        ))
            except ImportError:
                # Fallback: derive simple addresses without crypto libraries
                for i in range(5):
                    derivation_data = seed + i.to_bytes(4, 'big')
                    address_hash = hashlib.sha256(derivation_data).hexdigest()
                    # Create mock address format
                    eth_address = '0x' + address_hash[:40]
                    
                    addresses.append(WalletAddress(
                        address=eth_address,
                        blockchain='ethereum',
                        balance=0.0,
                        token_balances={},
                        defi_positions=[],
                        nft_count=0,
                        transaction_count=0,
                        last_activity=''
                    ))
            
        except Exception as e:
            print(f"[!] Error deriving addresses from mnemonic: {e}")
        
        return addresses
    
    async def _enrich_wallet_address(self, address: WalletAddress) -> WalletAddress:
        """Enrich wallet address with blockchain data"""
        try:
            # Get balance and transaction data
            if address.blockchain in ['ethereum', 'bsc', 'polygon', 'avalanche', 'fantom', 'arbitrum', 'optimism']:
                await self._enrich_evm_address(address)
            elif address.blockchain == 'solana':
                await self._enrich_solana_address(address)
            elif address.blockchain == 'cardano':
                await self._enrich_cardano_address(address)
            elif address.blockchain == 'bitcoin':
                await self._enrich_bitcoin_address(address)
            
            # Scan for DeFi positions
            await self._scan_defi_positions(address)
            
            # Scan for NFTs
            await self._scan_nft_holdings(address)
            
        except Exception as e:
            print(f"[!] Error enriching address {address.address}: {e}")
        
        return address
    
    async def _enrich_evm_address(self, address: WalletAddress):
        """Enrich EVM-compatible address (Ethereum, BSC, Polygon, etc.)"""
        blockchain_config = self.blockchain_configs.get(address.blockchain, {})
        explorer_api = blockchain_config.get('explorer_api', '')
        
        if not explorer_api:
            return
        
        # Get API key for the blockchain
        api_key_map = {
            'ethereum': 'etherscan',
            'bsc': 'bscscan',
            'polygon': 'polygonscan',
            'avalanche': 'snowtrace',
            'fantom': 'ftmscan',
            'arbitrum': 'arbiscan',
            'optimism': 'optimism'
        }
        
        api_key = self.api_keys.get(api_key_map.get(address.blockchain, ''), '')
        
        async with aiohttp.ClientSession() as session:
            # Get native token balance
            balance_url = f"{explorer_api}?module=account&action=balance&address={address.address}&tag=latest"
            if api_key:
                balance_url += f"&apikey={api_key}"
            
            try:
                async with session.get(balance_url) as response:
                    data = await response.json()
                    if data.get('status') == '1':
                        balance_wei = int(data.get('result', '0'))
                        address.balance = balance_wei / 10**18  # Convert from wei to ETH/BNB/MATIC
            except Exception as e:
                print(f"[!] Error getting balance for {address.address}: {e}")
            
            # Get transaction count
            txcount_url = f"{explorer_api}?module=proxy&action=eth_getTransactionCount&address={address.address}&tag=latest"
            if api_key:
                txcount_url += f"&apikey={api_key}"
            
            try:
                async with session.get(txcount_url) as response:
                    data = await response.json()
                    if 'result' in data:
                        address.transaction_count = int(data['result'], 16)
            except Exception as e:
                print(f"[!] Error getting transaction count for {address.address}: {e}")
            
            # Get token balances (top 20 tokens)
            token_url = f"{explorer_api}?module=account&action=tokentx&address={address.address}&page=1&offset=20&sort=desc"
            if api_key:
                token_url += f"&apikey={api_key}"
            
            try:
                async with session.get(token_url) as response:
                    data = await response.json()
                    if data.get('status') == '1':
                        token_balances = {}
                        for tx in data.get('result', []):
                            token_symbol = tx.get('tokenSymbol', 'UNKNOWN')
                            if token_symbol not in token_balances:
                                token_balances[token_symbol] = 0
                        address.token_balances = token_balances
            except Exception as e:
                print(f"[!] Error getting token balances for {address.address}: {e}")
    
    async def _enrich_solana_address(self, address: WalletAddress):
        """Enrich Solana address"""
        rpc_url = self.blockchain_configs['solana']['rpc_urls'][0]
        
        async with aiohttp.ClientSession() as session:
            # Get SOL balance
            payload = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "getBalance",
                "params": [address.address]
            }
            
            try:
                async with session.post(rpc_url, json=payload) as response:
                    data = await response.json()
                    if 'result' in data:
                        balance_lamports = data['result']['value']
                        address.balance = balance_lamports / 10**9  # Convert lamports to SOL
            except Exception as e:
                print(f"[!] Error getting SOL balance for {address.address}: {e}")
    
    async def _enrich_cardano_address(self, address: WalletAddress):
        """Enrich Cardano address"""
        api_key = self.api_keys.get('blockfrost', '')
        if not api_key:
            return
        
        api_url = self.blockchain_configs['cardano']['api_url']
        headers = {'project_id': api_key}
        
        async with aiohttp.ClientSession(headers=headers) as session:
            try:
                async with session.get(f"{api_url}/addresses/{address.address}") as response:
                    data = await response.json()
                    if 'amount' in data:
                        for amount in data['amount']:
                            if amount['unit'] == 'lovelace':
                                address.balance = int(amount['quantity']) / 10**6  # Convert to ADA
                                break
            except Exception as e:
                print(f"[!] Error getting ADA balance for {address.address}: {e}")
    
    async def _enrich_bitcoin_address(self, address: WalletAddress):
        """Enrich Bitcoin address"""
        # Using BlockCypher API as an example
        api_url = f"https://api.blockcypher.com/v1/btc/main/addrs/{address.address}/balance"
        
        async with aiohttp.ClientSession() as session:
            try:
                async with session.get(api_url) as response:
                    data = await response.json()
                    if 'balance' in data:
                        address.balance = data['balance'] / 10**8  # Convert satoshis to BTC
                    if 'n_tx' in data:
                        address.transaction_count = data['n_tx']
            except Exception as e:
                print(f"[!] Error getting Bitcoin data for {address.address}: {e}")
    
    async def _scan_defi_positions(self, address: WalletAddress):
        """Scan for DeFi positions and liquidity"""
        if address.blockchain not in self.defi_protocols:
            return
        
        defi_positions = []
        protocols = self.defi_protocols[address.blockchain]
        
        # Scan major DeFi protocols
        for protocol_name, protocol_config in protocols.items():
            try:
                if 'api_url' in protocol_config:
                    positions = await self._check_protocol_positions(address.address, protocol_config)
                    if positions:
                        defi_positions.extend(positions)
            except Exception as e:
                print(f"[!] Error checking {protocol_name} positions: {e}")
        
        address.defi_positions = defi_positions
    
    async def _check_protocol_positions(self, address: str, protocol_config: Dict) -> List[Dict]:
        """Check positions in a specific DeFi protocol"""
        positions = []
        api_url = protocol_config.get('api_url', '')
        
        if not api_url:
            return positions
        
        async with aiohttp.ClientSession() as session:
            try:
                # This would be protocol-specific API calls
                # Each protocol has different endpoints and data structures
                # This is a simplified example
                
                if 'uniswap' in api_url:
                    # Query Uniswap subgraph for liquidity positions
                    query = {
                        "query": f"""
                        {{
                            liquidityPositions(where: {{user: "{address.lower()}"}}) {{
                                liquidityTokenBalance
                                pair {{
                                    token0 {{ symbol }}
                                    token1 {{ symbol }}
                                }}
                            }}
                        }}
                        """
                    }
                    
                    async with session.post(api_url, json=query) as response:
                        data = await response.json()
                        if 'data' in data and 'liquidityPositions' in data['data']:
                            for position in data['data']['liquidityPositions']:
                                positions.append({
                                    'protocol': 'Uniswap',
                                    'type': 'liquidity_provision',
                                    'tokens': f"{position['pair']['token0']['symbol']}/{position['pair']['token1']['symbol']}",
                                    'balance': position['liquidityTokenBalance']
                                })
                
                elif 'compound' in api_url:
                    # Check Compound lending/borrowing positions
                    async with session.get(f"{api_url}/account?addresses[]={address}") as response:
                        data = await response.json()
                        if 'accounts' in data:
                            for account in data['accounts']:
                                for token in account.get('tokens', []):
                                    if float(token.get('supply_balance_underlying', {}).get('value', 0)) > 0:
                                        positions.append({
                                            'protocol': 'Compound',
                                            'type': 'lending',
                                            'token': token['symbol'],
                                            'balance': token['supply_balance_underlying']['value']
                                        })
                
            except Exception as e:
                print(f"[!] Error querying protocol API: {e}")
        
        return positions
    
    async def _scan_nft_holdings(self, address: WalletAddress):
        """Scan for NFT holdings"""
        if address.blockchain not in ['ethereum', 'polygon', 'bsc']:
            return
        
        # Use Moralis API for NFT data if available
        moralis_key = self.api_keys.get('moralis', '')
        if moralis_key:
            try:
                async with aiohttp.ClientSession() as session:
                    headers = {'X-API-Key': moralis_key}
                    chain_map = {'ethereum': 'eth', 'polygon': 'polygon', 'bsc': 'bsc'}
                    chain = chain_map.get(address.blockchain, 'eth')
                    
                    url = f"https://deep-index.moralis.io/api/v2/{address.address}/nft?chain={chain}&format=decimal"
                    
                    async with session.get(url, headers=headers) as response:
                        data = await response.json()
                        if 'result' in data:
                            address.nft_count = len(data['result'])
            except Exception as e:
                print(f"[!] Error getting NFT data: {e}")
    
    def save_results(self, addresses: List[WalletAddress], output_file: str = None) -> str:
        """Save scan results to file"""
        if not output_file:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = f"blockchain_scan_results_{timestamp}.json"
        
        results = {
            'scan_timestamp': datetime.now().isoformat(),
            'total_addresses': len(addresses),
            'addresses': []
        }
        
        for addr in addresses:
            addr_data = {
                'address': addr.address,
                'blockchain': addr.blockchain,
                'balance': addr.balance,
                'token_balances': addr.token_balances or {},
                'defi_positions': addr.defi_positions or [],
                'nft_count': addr.nft_count,
                'transaction_count': addr.transaction_count,
                'last_activity': addr.last_activity
            }
            results['addresses'].append(addr_data)
        
        with open(output_file, 'w') as f:
            json.dump(results, f, indent=2)
        
        print(f"[+] Results saved to: {output_file}")
        return output_file
    
    def get_scan_summary(self, addresses: List[WalletAddress]) -> Dict:
        """Generate scan summary statistics"""
        summary = {
            'total_addresses': len(addresses),
            'blockchains': {},
            'total_value': 0.0,
            'defi_protocols': set(),
            'total_nfts': 0,
            'high_value_addresses': []
        }
        
        for addr in addresses:
            # Count by blockchain
            if addr.blockchain not in summary['blockchains']:
                summary['blockchains'][addr.blockchain] = 0
            summary['blockchains'][addr.blockchain] += 1
            
            # Sum total value (simplified)
            summary['total_value'] += addr.balance
            
            # Count DeFi protocols
            if addr.defi_positions:
                for position in addr.defi_positions:
                    summary['defi_protocols'].add(position.get('protocol', 'Unknown'))
            
            # Count NFTs
            summary['total_nfts'] += addr.nft_count
            
            # Identify high-value addresses (>1 ETH equivalent)
            if addr.balance > 1.0:
                summary['high_value_addresses'].append({
                    'address': addr.address,
                    'blockchain': addr.blockchain,
                    'balance': addr.balance
                })
        
        summary['defi_protocols'] = list(summary['defi_protocols'])
        
        return summary

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Enhanced Blockchain Scanner")
    parser.add_argument("--scan-files", nargs='+', help="Files to scan for addresses")
    parser.add_argument("--scan-browser", help="Browser data directory to scan")
    parser.add_argument("--output", help="Output file for results")
    parser.add_argument("--summary", action="store_true", help="Show scan summary")
    
    args = parser.parse_args()
    
    async def main():
        scanner = EnhancedBlockchainScanner()
        
        target_data = {}
        if args.scan_files:
            target_data['files'] = args.scan_files
        
        if args.scan_browser:
            # This would need to be implemented to parse browser data
            target_data['browser_data'] = {}
        
        addresses = await scanner.scan_for_wallet_addresses(target_data)
        
        if args.summary:
            summary = scanner.get_scan_summary(addresses)
            print(json.dumps(summary, indent=2))
        
        output_file = scanner.save_results(addresses, args.output)
        print(f"[+] Scan completed. Found {len(addresses)} addresses.")
        print(f"[+] Results saved to: {output_file}")
    
    asyncio.run(main())
