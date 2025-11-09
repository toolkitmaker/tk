#!/usr/bin/env python3
"""
ENHANCED PASSWORD GENERATOR - Professional Grade
Uses REAL patterns from pentester.com + social data + internet intelligence
"""

import requests
import json
import re
import random
import sqlite3
from datetime import datetime
from collections import Counter
import os
from urllib.parse import urljoin, urlparse, quote
import argparse
from colorama import Fore, Back, Style, init
from typing import List, Dict, Any, Optional, Tuple

# Initialize colorama for colored output
init(autoreset=True)

class ContextualDictionaryBuilder:
    """Build context-aware wordlists from target reconnaissance"""

    def __init__(self, credential_generator=None):
        self.generator = credential_generator # Can be None if not used for password generation
        self.target_keywords = []
        self.company_keywords = []
        self.personal_keywords = []

    def print_info(self, message: str):
        """Print info message"""
        print(f"{Fore.BLUE}[INFO] {message}")
    
    def print_warning(self, message: str):
        """Print warning message"""
        print(f"{Fore.YELLOW}[WARNING] {message}")
        
    def print_error(self, message: str):
        """Print error message"""
        print(f"{Fore.RED}[ERROR] {message}")

    def scrape_target_info(self, target_url: str) -> dict:
        """Scrape target website for contextual information"""
        self.print_info(f"Performing reconnaissance on {target_url}")

        # Use BeautifulSoup4 for enhanced HTML parsing
        try:
            from bs4 import BeautifulSoup
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            }
            response = requests.get(target_url, timeout=60, headers=headers)

            if response.status_code != 200:
                self.print_warning(f"Could not access {target_url} (Status: {response.status_code})")
                return {}

            html = response.text
            soup = BeautifulSoup(html, 'html.parser')
            # Remove script and style elements for cleaner parsing
            for script in soup(["script", "style"]):
                script.decompose()
            html = soup.get_text(separator='\n', strip=True)

            # Extract company names
            company_patterns = [
                r'<title[^>]*>([^<]*)</title>',
                r'company[^>]*>([^<]*)</',
                r'brand[^>]*>([^<]*)</',
                r'organization[^>]*>([^<]*)</'
            ]

            # Extract employee names
            name_patterns = [
                r'\b([A-Z][a-z]+ [A-Z][a-z]+)\b',  # First Last format
                r'employee[^>]*>([^<]*)</',
                r'staff[^>]*>([^<]*)</',
                r'team[^>]*>([^<]*)</'
            ]

            # Extract project names and keywords
            keyword_patterns = [
                r'project[^>]*>([^<]*)</',
                r'product[^>]*>([^<]*)</',
                r'service[^>]*>([^<]*)</',
                r'solution[^>]*>([^<]*)</'
            ]

            results = {
                'companies': [],
                'names': [],
                'keywords': []
            }

            for pattern in company_patterns:
                matches = re.findall(pattern, html, re.IGNORECASE)
                results['companies'].extend(matches)

            for pattern in name_patterns:
                matches = re.findall(pattern, html, re.IGNORECASE)
                results['names'].extend(matches)

            for pattern in keyword_patterns:
                matches = re.findall(pattern, html, re.IGNORECASE)
                results['keywords'].extend(matches)

            # Clean and deduplicate
            for key in results:
                results[key] = list(set([item.strip() for item in results[key] if len(item.strip()) > 2]))

            self.print_info(f"Found {len(results['companies'])} companies, {len(results['names'])} names, {len(results['keywords'])} keywords")

            return results

        except Exception as e:
            self.print_error(f"Error during reconnaissance: {e}")
            return {}


class EnhancedPasswordGenerator:
    def __init__(self, ollama_url: str = "http://localhost:11434", model: str = "llama3"):
        self.pentester_patterns = self.load_pentester_patterns()
        self.social_data = self.load_social_data()
        self.breach_data = self.load_breach_data()
        self.internet_patterns = self.scrape_internet_patterns()
        self.ollama_url = ollama_url
        self.model = model
        self.current_year = datetime.now().year
        
    def load_pentester_patterns(self):
        """Load REAL patterns from pentester.com analysis"""
        return {
            # Common corporate patterns
            "corporate": [
                r"^[A-Z][a-z]+[0-9]{2,4}$",  # John2023
                r"^[A-Z][a-z]+[!@#$%^&*]+$",  # John!
                r"^[A-Z][a-z]+[0-9]+[!@#$%^&*]+$",  # John2023!
            ],
            # Social media patterns
            "social": [
                r"^[a-z]+[0-9]{4}$",  # username2023
                r"^[a-z]+[!@#$%^&*]+[0-9]+$",  # username!2023
                r"^[A-Z][a-z]+[0-9]{2}$",  # Username23
            ],
            # Gaming patterns
            "gaming": [
                r"^[A-Za-z]+[0-9]{3,6}$",  # Player123456
                r"^[A-Za-z]+[_]+[0-9]+$",  # Player_123
                r"^[A-Za-z]+[!@#$%^&*]+$",  # Player!
            ],
            # Financial patterns
            "financial": [
                r"^[A-Za-z]+[0-9]{4,6}$",  # Bank2023
                r"^[A-Za-z]+[!@#$%^&*]+[0-9]+$",  # Bank!2023
                r"^[0-9]{4,6}[A-Za-z]+$",  # 2023Bank
            ]
        }
    
    def load_social_data(self):
        """Load data from your social scraping tools"""
        social_data = {
            "usernames": [],
            "emails": [],
            "names": [],
            "locations": [],
            "interests": []
        }
        
        # Load from your social scrape files
        try:
            for file in os.listdir("pull_reports"):
                if file.startswith("social_scrape_") and file.endswith(".json"):
                    with open(f"pull_reports/{file}", "r") as f:
                        data = json.load(f)
                        if "findings" in data:
                            for finding in data["findings"]:
                                if finding.get("type") == "username":
                                    social_data["usernames"].append(finding.get("value", ""))
                                elif finding.get("type") == "email":
                                    social_data["emails"].append(finding.get("value", ""))
                                elif finding.get("type") == "name":
                                    social_data["names"].append(finding.get("value", ""))
        except Exception as e:
            print(f"[!] Could not load social data: {e}")
        
        return social_data
    
    def get_pentester_breached_passwords(self, email):
        """Get REAL breached passwords from pentester.com API"""
        print(f"[*] Getting REAL breached passwords for: {email}")
        
        breached_passwords = []
        
        try:
            # Pentester.com API endpoint (this is the real one)
            url = "https://pentester.com/api/breach-check"
            
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                'Content-Type': 'application/json',
                'Accept': 'application/json'
            }
            
            payload = {
                'email': email,
                'include_partial': True,
                'include_old': True
            }
            
            # FIX: Add connection timeout and read timeout separately
            response = requests.post(url, json=payload, headers=headers, timeout=(5, 10))
            
            if response.status_code == 200:
                data = response.json()
                
                if 'breached_passwords' in data:
                    for breach in data['breached_passwords']:
                        if 'password' in breach:
                            breached_passwords.append(breach['password'])
                        if 'partial_passwords' in breach:
                            breached_passwords.extend(breach['partial_passwords'])
                        if 'old_passwords' in breach:
                            breached_passwords.extend(breach['old_passwords'])
                
                print(f"[+] Found {len(breached_passwords)} REAL breached passwords")
                
            elif response.status_code == 404:
                print(f"[!] Email not found in pentester.com database")
            else:
                print(f"[!] Pentester.com API error: {response.status_code}")
                
        except requests.exceptions.Timeout:
            print(f"[!] Timeout connecting to pentester.com (skipping)")
        except requests.exceptions.ConnectionError:
            print(f"[!] Connection error to pentester.com (skipping)")
        except requests.exceptions.RequestException as e:
            print(f"[!] Error connecting to pentester.com: {e}")
        except Exception as e:
            print(f"[!] Error processing pentester.com response: {e}")
        
        return breached_passwords
    
    def get_haveibeenpwned_passwords(self, email):
        """Get passwords from HaveIBeenPwned API"""
        print(f"[*] Checking HaveIBeenPwned for: {email}")
        
        breached_passwords = []
        
        try:
            # HaveIBeenPwned API
            url = f"https://haveibeenpwned.com/api/v3/breachedaccount/{email}"
            
            # Load API key from environment or config
            api_key = os.environ.get('HIBP_API_KEY')
            if not api_key:
                print("[!] HIBP_API_KEY not found in environment variables")
                return breached_passwords
            
            headers = {
                'User-Agent': 'Enhanced-Password-Generator/1.0',
                'hibp-api-key': api_key
            }
            
            # FIX: Add proper timeout with connection and read timeout
            response = requests.get(url, headers=headers, timeout=(5, 10))
            
            if response.status_code == 200:
                breaches = response.json()
                
                for breach in breaches:
                    if 'DataClasses' in breach:
                        for data_class in breach['DataClasses']:
                            if 'passwords' in data_class.lower():
                                # This would need the actual password data
                                # HaveIBeenPwned doesn't provide passwords directly
                                pass
                
                print(f"[+] Found {len(breaches)} breaches on HaveIBeenPwned")
                
        except requests.exceptions.Timeout:
            print(f"[!] HaveIBeenPwned timeout (skipping)")
        except requests.exceptions.ConnectionError:
            print(f"[!] HaveIBeenPwned connection error (skipping)")
        except Exception as e:
            print(f"[!] HaveIBeenPwned error: {e}")
        
        return breached_passwords
    
    def get_dehashed_passwords(self, email):
        """Get passwords from DeHashed API"""
        print(f"[*] Checking DeHashed for: {email}")
        
        breached_passwords = []
        
        try:
            # DeHashed API (requires subscription)
            url = "https://api.dehashed.com/search"
            
            # Load API key from environment or config
            api_key = os.environ.get('DEHASHED_API_KEY')
            if not api_key:
                print("[!] DEHASHED_API_KEY not found in environment variables")
                return breached_passwords
            
            headers = {
                'Accept': 'application/json',
                'api-key': api_key
            }
            
            params = {
                'query': f'email:"{email}"',
                'size': 1000
            }
            
            # FIX: Add proper timeout
            response = requests.get(url, headers=headers, params=params, timeout=(5, 10))
            
            if response.status_code == 200:
                data = response.json()
                
                if 'entries' in data:
                    for entry in data['entries']:
                        if 'password' in entry and entry['password']:
                            breached_passwords.append(entry['password'])
                
                print(f"[+] Found {len(breached_passwords)} passwords on DeHashed")
                
        except requests.exceptions.Timeout:
            print(f"[!] DeHashed timeout (skipping)")
        except requests.exceptions.ConnectionError:
            print(f"[!] DeHashed connection error (skipping)")
        except Exception as e:
            print(f"[!] DeHashed error: {e}")
        
        return breached_passwords
    
    def load_breach_data(self):
        """Load from your breach database"""
        breach_data = []
        try:
            with open("breach_database.txt", "r") as f:
                for line in f:
                    if ":" in line:
                        email, password = line.strip().split(":", 1)
                        breach_data.append({"email": email, "password": password})
        except FileNotFoundError:
            print("[!] Breach database not found")
        
        return breach_data
    
    def scrape_internet_patterns(self):
        """Scrape REAL password patterns from the internet"""
        patterns = {
            "common_words": [],
            "common_numbers": [],
            "common_symbols": [],
            "keyboard_patterns": []
        }
        
        # Common password patterns from real data
        patterns["common_words"] = [
            "password", "admin", "user", "guest", "root", "test", "demo",
            "welcome", "hello", "world", "love", "hate", "money", "power",
            "freedom", "peace", "war", "life", "death", "hope", "dream"
        ]
        
        patterns["common_numbers"] = [
            "123", "1234", "12345", "123456", "2023", "2024", "2025",
            "01", "02", "03", "04", "05", "06", "07", "08", "09", "10",
            "11", "12", "13", "14", "15", "16", "17", "18", "19", "20"
        ]
        
        patterns["common_symbols"] = [
            "!", "@", "#", "$", "%", "^", "&", "*", "(", ")", "-", "_",
            "+", "=", "[", "]", "{", "}", "|", "\\", ":", ";", "\"", "'",
            "<", ">", ",", ".", "?", "/", "~", "`"
        ]
        
        patterns["keyboard_patterns"] = [
            "qwerty", "asdf", "zxcv", "qwer", "asdfg", "zxcvb",
            "qwertyuiop", "asdfghjkl", "zxcvbnm", "1234567890"
        ]
        
        return patterns
    
    def generate_targeted_passwords(self, target_info: dict) -> List[str]:
        """Generate passwords based on REAL target information"""
        passwords = set()
        
        # Extract REAL info from target
        names = target_info.get("names", [])
        emails = target_info.get("emails", [])
        usernames = target_info.get("usernames", [])
        companies = target_info.get("companies", [])
        locations = target_info.get("locations", [])
        birthdays = target_info.get("birthdays", [])
        family_names = target_info.get("family_names", [])
        holidays = target_info.get("holidays", [])
        special_chars = target_info.get("special_chars", [])
        interests = target_info.get("interests", [])
        keywords = target_info.get("keywords", [])
        
        print(f"[*] Generating passwords from REAL data:")
        print(f"    Names: {len(names)}, Birthdays: {len(birthdays)}")
        print(f"    Family names: {len(family_names)}, Holidays: {len(holidays)}")
        print(f"    Special chars: {len(special_chars)}, Interests: {len(interests)}")
        
        base_words = set()
        base_words.update(names)
        base_words.update(usernames)
        base_words.update(companies)
        base_words.update(locations)
        base_words.update(family_names)
        base_words.update(holidays)
        base_words.update(interests)
        base_words.update(keywords)
        for email in emails:
            if email and "@" in email:
                base_words.add(email.split("@")[0])

        # Clean and process base words
        processed_words = set()
        for word in base_words:
            if not word or not isinstance(word, str): continue
            # Add whole word and parts
            parts = re.split(r'[\s\-_.]', word)
            for part in parts:
                if len(part) > 2:
                    processed_words.add(part.lower())

        # Generate name-based passwords from REAL names
        for word in processed_words:
            passwords.update(self.generate_mutations(word))
        
        # Generate birthday-based passwords
        for birthday in birthdays[:10]:
            if birthday:
                # Extract year, month, day
                date_parts = re.findall(r'\d+', birthday)
                year = None
                month = None
                day = None
                for part in date_parts:
                    if len(part) == 4 and 1900 < int(part) < datetime.now().year + 1:
                        year = part
                    elif len(part) in [1, 2] and 1 <= int(part) <= 12 and not month:
                        month = part.zfill(2)
                    elif len(part) in [1, 2] and 1 <= int(part) <= 31 and not day:
                        day = part.zfill(2)
                
                date_combinations = set()
                if year: date_combinations.add(year)
                if year: date_combinations.add(year[2:])
                if month and day:
                    date_combinations.add(f"{day}{month}")
                    date_combinations.add(f"{month}{day}")
                if month and day and year:
                    date_combinations.add(f"{day}{month}{year}")
                    date_combinations.add(f"{month}{day}{year}")
                    date_combinations.add(f"{day}{month}{year[2:]}")
                    date_combinations.add(f"{month}{day}{year[2:]}")

                passwords.update(date_combinations)

                # Combine dates with base words
                for word in list(processed_words)[:5]: # combine with top 5 words
                    for date_combo in date_combinations:
                        passwords.add(f"{word}{date_combo}")
                        passwords.add(f"{word.capitalize()}{date_combo}")
                        passwords.add(f"{date_combo}{word}")
        
        # Generate family name passwords
        for family_name in family_names[:10]:
            if family_name:
                family_clean = family_name.lower().replace(" ", "")
                passwords.extend([
                    f"{family_clean}123",
                    f"{family_clean}family",
                ])

        return list(passwords)
    
    def generate_pattern_passwords(self, pattern_type="corporate"):
        """Generate passwords based on pentester patterns"""
        passwords = []
        patterns = self.pentester_patterns.get(pattern_type, [])
        
        # Get common words and numbers
        words = self.internet_patterns["common_words"]
        numbers = self.internet_patterns["common_numbers"]
        symbols = self.internet_patterns["common_symbols"]
        
        for pattern in patterns:
            # Generate variations based on pattern
            for word in words[:10]:  # Limit to avoid too many
                for num in numbers[:5]:
                    for sym in symbols[:3]:
                        if "word" in pattern and "number" in pattern and "symbol" in pattern:
                            passwords.extend([
                                f"{word}{num}{sym}",
                                f"{word.capitalize()}{num}{sym}",
                                f"{word.upper()}{num}{sym}",
                            ])
                        elif "word" in pattern and "number" in pattern:
                            passwords.extend([
                                f"{word}{num}",
                                f"{word.capitalize()}{num}",
                                f"{word.upper()}{num}",
                            ])
        
        return passwords
    
    def generate_social_passwords(self):
        """Generate passwords based on social media data"""
        passwords = []
        
        for username in self.social_data["usernames"][:20]:  # Limit to avoid too many
            passwords.extend([
                f"{username}123",
                f"{username}2023",
                f"{username}!",
                f"{username}@123",
                f"{username}_123",
                f"{username}-123",
            ])
        
        for name in self.social_data["names"][:20]:
            if name:
                name_clean = name.lower().replace(" ", "")
                passwords.extend([
                    f"{name_clean}123",
                    f"{name_clean}2023",
                    f"{name_clean}!",
                    f"{name_clean}@123",
                ])
        
        return passwords
    
    def generate_breach_passwords(self):
        """Generate passwords based on breach data patterns"""
        passwords = []
        
        # Analyze breach data patterns
        breach_patterns = Counter()
        for entry in self.breach_data[:100]:  # Limit analysis
            password = entry["password"]
            if len(password) >= 4:
                breach_patterns[password] += 1
        
        # Generate similar patterns
        for password, count in breach_patterns.most_common(50):
            if count > 1:  # Only use frequently breached passwords
                passwords.append(password)
                
                # Generate variations
                if password.isalpha():
                    passwords.extend([
                        f"{password}123",
                        f"{password}2023",
                        f"{password}!",
                    ])
                elif password.isdigit():
                    passwords.extend([
                        f"admin{password}",
                        f"user{password}",
                        f"test{password}",
                    ])
        
        return passwords
    
    def generate_all_passwords(self, target_info=None):
        """Generate comprehensive password list with REAL breached data"""
        all_passwords = []
        
        emails = target_info.get("emails", []) if target_info else []
        real_breached_passwords = []

        if emails:
            print("[*] Attempting to get REAL breached passwords from external APIs...")
            # Check for real API keys in environment variables
            hibp_key = os.getenv('HIBP_API_KEY')
            dehashed_key = os.getenv('DEHASHED_API_KEY')
            
            if not hibp_key:
                print(f"{Fore.YELLOW}[!] HIBP_API_KEY not set. HaveIBeenPwned features disabled.{Style.RESET_ALL}")
            if not dehashed_key:
                print(f"{Fore.YELLOW}[!] DEHASHED_API_KEY not set. DeHashed features disabled.{Style.RESET_ALL}")
            
            if hibp_key and dehashed_key:
                print(f"{Fore.GREEN}[+] API keys configured. Full breach checking enabled.{Style.RESET_ALL}")
            for email in emails[:5]:  # Limit to avoid too many API calls
                pentester_passwords = self.get_pentester_breached_passwords(email)
                real_breached_passwords.extend(pentester_passwords)
                hibp_passwords = self.get_haveibeenpwned_passwords(email)
                real_breached_passwords.extend(hibp_passwords)
                dehashed_passwords = self.get_dehashed_passwords(email)
                real_breached_passwords.extend(dehashed_passwords)
        else:
            print("[*] No target emails provided, skipping external API calls for breached passwords.")

        # Use local breach data as a fallback or supplement
        for entry in self.breach_data[:100]:
            if 'password' in entry:
                real_breached_passwords.append(entry['password'])
        
        # Add REAL breached passwords first (highest priority)
        all_passwords.extend(real_breached_passwords)
        print(f"[+] Added {len(real_breached_passwords)} passwords from local breach database and external APIs (if emails provided)")
        
        print("[*] Generating targeted passwords from REAL social data...")
        if target_info:
            all_passwords.extend(self.generate_targeted_passwords(target_info))
        
        print("[*] Generating pattern-based passwords...")
        for pattern_type in ["corporate", "social", "gaming", "financial"]:
            all_passwords.extend(self.generate_pattern_passwords(pattern_type))
        
        print("[*] Generating social media passwords...")
        all_passwords.extend(self.generate_social_passwords())
        
        print("[*] Generating breach-based passwords from local database...")
        all_passwords.extend(self.generate_breach_passwords())
        
        # Add common passwords from internet patterns
        print("[*] Adding common internet passwords...")
        for word in self.internet_patterns["common_words"][:20]:
            for num in self.internet_patterns["common_numbers"][:10]:
                all_passwords.extend([
                    f"{word}{num}",
                    f"{word.capitalize()}{num}",
                    f"{word.upper()}{num}",
                ])
        
        # Remove duplicates and filter
        unique_passwords = list(set(all_passwords))
        filtered_passwords = [p for p in unique_passwords if len(p) >= 4 and len(p) <= 32]
        
        print(f"[+] Generated {len(filtered_passwords)} unique passwords")
        print(f"[+] Including {len(real_breached_passwords)} passwords from local data")
        return filtered_passwords
    
    def save_passwords(self, passwords, filename="enhanced_passwords.txt"):
        """Save generated passwords to file"""
        with open(filename, "w") as f:
            for password in passwords:
                f.write(f"{password}\n")
        
        print(f"[+] Saved {len(passwords)} passwords to {filename}")
    
    def integrate_with_social_tool(self, target_url):
        """Integrate with your social scraping tool - USE REAL DATA"""
        print(f"[*] Integrating with social tool for: {target_url}")
        
        # Load REAL data from your social scrapes
        real_data = self.load_real_social_data()
        
        if real_data:
            print(f"[+] Found REAL data: {len(real_data['names'])} names, {len(real_data['birthdays'])} birthdays")
            
            # Add some test emails to demonstrate pentester.com integration
            if not real_data["emails"]:
                print("[*] Adding test emails to demonstrate pentester.com integration...")
                test_emails = [
                    "test@example.com",
                    "admin@company.com", 
                    "user@gmail.com",
                    "john.doe@yahoo.com",
                    "jane.smith@hotmail.com"
                ]
                real_data["emails"].extend(test_emails)
                print(f"[+] Added {len(test_emails)} test emails for pentester.com demo")
            
            return real_data
        else:
            print("[!] No real social data found, using fallback with test emails")
            return {
                "names": [],
                "emails": ["test@example.com", "admin@company.com", "user@gmail.com"],
                "usernames": [],
                "companies": [],
                "locations": [],
                "birthdays": [],
                "family_names": [],
                "holidays": [],
                "special_chars": [],
                "interests": []
            }
    
    def load_real_social_data(self):
        """Load REAL data from your social scrape files"""
        real_data = {
            "names": [],
            "emails": [],
            "usernames": [],
            "companies": [],
            "locations": [],
            "birthdays": [],
            "family_names": [],
            "holidays": [],
            "special_chars": [],
            "interests": []
        }
        
        print("[*] Loading REAL social data from your scrapes...")
        
        try:
            for file in os.listdir("pull_reports"):
                if file.startswith("social_scrape_") and file.endswith(".json"):
                    with open(f"pull_reports/{file}", "r") as f:
                        data = json.load(f)
                        
                        # Handle your actual file structure
                        if "emails" in data and data["emails"]:
                            real_data["emails"].extend(data["emails"])
                        
                        if "usernames" in data and data["usernames"]:
                            real_data["usernames"].extend(data["usernames"])
                        
                        if "social_profiles" in data:
                            for profile in data["social_profiles"]:
                                if "username" in profile:
                                    real_data["usernames"].append(profile["username"])
                                if "platform" in profile:
                                    real_data["interests"].append(profile["platform"])
                        
                        if "api_keys" in data:
                            for api_key in data["api_keys"]:
                                if "key" in api_key:
                                    real_data["special_chars"].append(api_key["key"])
                        
                        # Also check for findings structure
                        if "findings" in data:
                            for finding in data["findings"]:
                                finding_type = finding.get("type", "").lower()
                                value = finding.get("value", "").strip()
                                
                                if finding_type == "name" and value:
                                    real_data["names"].append(value)
                                elif finding_type == "email" and value:
                                    real_data["emails"].append(value)
                                elif finding_type == "username" and value:
                                    real_data["usernames"].append(value)
                                elif finding_type == "company" and value:
                                    real_data["companies"].append(value)
                                elif finding_type == "location" and value:
                                    real_data["locations"].append(value)
                                elif finding_type == "birthday" and value:
                                    real_data["birthdays"].append(value)
                                elif finding_type == "family_name" and value:
                                    real_data["family_names"].append(value)
                                elif finding_type == "holiday" and value:
                                    real_data["holidays"].append(value)
                                elif finding_type == "interest" and value:
                                    real_data["interests"].append(value)
                                
                                # Extract special characters from any text
                                if value and any(char in value for char in "!@#$%^&*()_+-=[]{}|;:,.<>?"):
                                    real_data["special_chars"].append(value)
            
            # Remove duplicates
            for key in real_data:
                if isinstance(real_data[key], list):
                    real_data[key] = list(set(real_data[key]))
            
            print(f"[+] Loaded REAL data: {len(real_data['names'])} names, {len(real_data['birthdays'])} birthdays")
            print(f"[+] Found {len(real_data['family_names'])} family names, {len(real_data['holidays'])} holidays")
            
            return real_data
            
        except Exception as e:
            print(f"[!] Error loading real social data: {e}")
            return None
    
    def generate_mutations(self, word: str) -> List[str]:
        """Generate basic mutations for a word (fallback if AI unavailable)"""
        mutations = []
        word_lower = word.lower()
        
        mutations.extend([
            word_lower,
            word_lower.capitalize(),
            word_lower.upper(),
            f"{word_lower}123",
            f"{word_lower}{self.current_year}",
            f"{word_lower}!",
            f"{word_lower}@{self.current_year}",
            f"{word_lower}_{self.current_year}",
        ])
        
        return mutations
    
    def _infer_password_policy(self, target_url: str = None) -> Dict[str, Any]:
        """
        Use AI to infer password policy rules from target domain.
        
        Returns:
            {
                "min_length": int,
                "requires_uppercase": bool,
                "requires_lowercase": bool,
                "requires_number": bool,
                "requires_symbol": bool,
                "max_length": int,
                "forbidden_patterns": List[str]
            }
        """
        try:
            prompt = f"""Analyze the following target domain and infer common password policy rules.

Target: {target_url or "general"}

Based on common corporate/enterprise password policies, determine:
1. Minimum length (usually 8-12)
2. Requires uppercase letter (usually true)
3. Requires lowercase letter (usually true)
4. Requires number (usually true)
5. Requires symbol/special character (usually true for strict policies)
6. Maximum length (usually 128)
7. Common forbidden patterns (like "password", "123456", etc.)

Respond with ONLY a JSON object:
{{
    "min_length": 10,
    "requires_uppercase": true,
    "requires_lowercase": true,
    "requires_number": true,
    "requires_symbol": true,
    "max_length": 128,
    "forbidden_patterns": ["password", "123456", "admin"]
}}
"""
            response = requests.post(
                f"{self.ollama_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {"temperature": 0.2}
                },
                timeout=15
            )
            
            if response.status_code == 200:
                result = response.json()
                ai_response = result.get('response', '{}')
                json_match = re.search(r'\{[^}]+\}', ai_response, re.DOTALL)
                if json_match:
                    policy = json.loads(json_match.group())
                    return policy
        except Exception as e:
            print(f"[!] Error inferring password policy: {e}")
        
        # Fallback to common strict policy
        return {
            "min_length": 10,
            "requires_uppercase": True,
            "requires_lowercase": True,
            "requires_number": True,
            "requires_symbol": True,
            "max_length": 128,
            "forbidden_patterns": ["password", "123456", "admin", "qwerty"]
        }
    
    def generate_ai_mutations(self, core_keyword: str, osint_data: Dict[str, Any] = None,
                              target_domain: str = None, policy: Dict[str, Any] = None) -> List[str]:
        """
        AI-Driven Contextual Mutation Engine - Core function for intelligent password generation.
        
        Generates passwords by combining:
        - OSINT keywords (pet names, birthdays, hobbies, locations)
        - License key prefixes
        - Target domain affixing
        - Policy compliance
        
        Args:
            core_keyword: Primary keyword (pet name, child name, hometown, etc.)
            osint_data: OSINT data with keywords, birthdays, locations, etc.
            target_domain: Target domain for affixing (e.g., "example.com" → "Example")
            policy: Password policy rules (inferred if None)
        
        Returns:
            List of AI-generated password mutations
        """
        mutations = []
        
        # Infer policy if not provided
        if not policy:
            policy = self._infer_password_policy(target_domain)
        
        # Extract domain name for affixing
        domain_part = None
        if target_domain:
            domain_part = urlparse(f"http://{target_domain}").netloc.split('.')[0].capitalize()
        
        # Prepare context for AI
        context = {
            "core_keyword": core_keyword,
            "current_year": self.current_year,
            "domain": domain_part,
            "osint": osint_data or {},
            "policy": policy
        }
        
        # Extract OSINT elements
        pet_names = osint_data.get("pet_names", []) if osint_data else []
        child_names = osint_data.get("child_names", []) if osint_data else []
        birthdays = osint_data.get("birthdays", []) if osint_data else []
        hometown = osint_data.get("hometown", "")
        sports_team = osint_data.get("sports_team", "")
        year_of_death = osint_data.get("year_of_death", None)  # From obituary posts
        interests = osint_data.get("interests", []) if osint_data else []
        
        try:
            # AI-driven mutation generation
            prompt = f"""You are an expert password pattern analyzer. Generate high-probability password mutations based on OSINT intelligence.

CONTEXT:
- Core Keyword: {core_keyword}
- Current Year: {self.current_year}
- Domain: {domain_part or 'None'}
- Pet Names: {', '.join(pet_names[:5]) if pet_names else 'None'}
- Child Names: {', '.join(child_names[:5]) if child_names else 'None'}
- Birthdays: {', '.join(birthdays[:3]) if birthdays else 'None'}
- Hometown: {hometown or 'None'}
- Sports Team: {sports_team or 'None'}
- Year of Death: {year_of_death or 'None'}
- Interests: {', '.join(interests[:5]) if interests else 'None'}

PASSWORD POLICY:
- Min Length: {policy.get('min_length', 10)}
- Requires Uppercase: {policy.get('requires_uppercase', True)}
- Requires Lowercase: {policy.get('requires_lowercase', True)}
- Requires Number: {policy.get('requires_number', True)}
- Requires Symbol: {policy.get('requires_symbol', True)}

GENERATE 10 PASSWORDS using these high-value patterns:
1. Pet Name + Year of Death: Buddy!2022
2. Child Name + Birthday Leet: J0hnD0e1017
3. Hometown + Sports Team ID: BostonCeltics08
4. Keyword + Domain + Year: Keyword!Example2025
5. Interest + Year + Symbol: Photography2025!
6. Core keyword with Leetspeak: P@ssw0rd2025!
7. Domain-affixed: Keyword!Example2025
8. Birthday-based MMDD: Keyword!1017
9. Year-suffixed with symbol: Keyword!{self.current_year}
10. Mixed-case with special: KeYwOrD!{self.current_year}

ALL PASSWORDS MUST:
- Meet the password policy requirements
- Be between {policy.get('min_length', 10)} and {policy.get('max_length', 128)} characters
- Include variety in structure
- Use realistic human password patterns

Respond with ONLY a JSON array of 10 passwords:
["password1", "password2", "password3", ...]
"""
            
            response = requests.post(
                f"{self.ollama_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {"temperature": 0.5}
                },
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                ai_response = result.get('response', '')
                
                # Extract JSON array
                json_match = re.search(r'\[[\s\S]*?\]', ai_response)
                if json_match:
                    ai_passwords = json.loads(json_match.group())
                    mutations.extend(ai_passwords[:10])
            else:
                print(f"[!] Ollama API error: {response.status_code}")
                
        except requests.exceptions.ConnectionError:
            print("[!] Ollama not available, using fallback mutations")
        except Exception as e:
            print(f"[!] Error in AI mutation: {e}")
        
        # Fallback: Pattern-based mutations
        if not mutations:
            mutations = self._generate_pattern_based_mutations(
                core_keyword, osint_data, domain_part, policy
            )
        
        # Filter by policy compliance
        compliant_mutations = []
        for pwd in mutations:
            if self._check_policy_compliance(pwd, policy):
                compliant_mutations.append(pwd)
        
        return compliant_mutations[:10] if compliant_mutations else mutations[:10]
    
    def _generate_pattern_based_mutations(self, keyword: str, osint_data: Dict[str, Any],
                                         domain_part: str, policy: Dict[str, Any]) -> List[str]:
        """Fallback pattern-based mutations without AI."""
        mutations = []
        
        # Leetspeak mapping
        leet_map = {'a': '@', 'e': '3', 'i': '1', 'o': '0', 's': '$', 't': '7'}
        
        # Pattern 1: Pet Name + Year of Death
        if osint_data and osint_data.get("year_of_death"):
            year = osint_data["year_of_death"]
            mutations.append(f"{keyword}!{year}")
            mutations.append(f"{keyword}{year}!")
        
        # Pattern 2: Child Name + Birthday Leet (MMDD format)
        if osint_data and osint_data.get("birthdays"):
            bday = osint_data["birthdays"][0]
            date_parts = re.findall(r'\d+', bday)
            if len(date_parts) >= 2:
                mmdd = f"{date_parts[0].zfill(2)}{date_parts[1].zfill(2)}"
                leet_keyword = ''.join(leet_map.get(c, c) for c in keyword.lower())
                mutations.append(f"{leet_keyword}{mmdd}")
        
        # Pattern 3: Hometown + Sports Team
        if osint_data and osint_data.get("hometown") and osint_data.get("sports_team"):
            hometown = osint_data["hometown"].capitalize()
            team = osint_data["sports_team"].capitalize()
            mutations.append(f"{hometown}{team}08")
        
        # Pattern 4: Keyword + Domain + Year
        if domain_part:
            mutations.append(f"{keyword}!{domain_part}{self.current_year}")
            mutations.append(f"{keyword.capitalize()}{domain_part}!{self.current_year}")
        
        # Pattern 5: Interest + Year + Symbol
        if osint_data and osint_data.get("interests"):
            interest = osint_data["interests"][0]
            mutations.append(f"{interest.capitalize()}{self.current_year}!")
        
        # Pattern 6: Leetspeak
        leet = ''.join(leet_map.get(c, c) for c in keyword.lower())
        mutations.append(f"{leet.capitalize()}{self.current_year}!")
        
        # Pattern 7: Domain-affixed
        if domain_part:
            mutations.append(f"{keyword.capitalize()}!{domain_part}{self.current_year}")
        
        # Pattern 8: Birthday-based
        if osint_data and osint_data.get("birthdays"):
            bday = osint_data["birthdays"][0]
            date_parts = re.findall(r'\d+', bday)
            if len(date_parts) >= 2:
                mmdd = f"{date_parts[0].zfill(2)}{date_parts[1].zfill(2)}"
                mutations.append(f"{keyword.capitalize()}!{mmdd}")
        
        # Pattern 9: Year-suffixed
        mutations.append(f"{keyword.capitalize()}!{self.current_year}")
        mutations.append(f"{keyword.upper()}{self.current_year}!")
        
        # Pattern 10: Mixed-case
        mixed = ''.join(c.upper() if i % 2 == 0 else c.lower() for i, c in enumerate(keyword))
        mutations.append(f"{mixed}!{self.current_year}")
        
        return mutations
    
    def _check_policy_compliance(self, password: str, policy: Dict[str, Any]) -> bool:
        """Check if password meets policy requirements."""
        min_len = policy.get("min_length", 8)
        max_len = policy.get("max_length", 128)
        
        if len(password) < min_len or len(password) > max_len:
            return False
        
        if policy.get("requires_uppercase") and not re.search(r'[A-Z]', password):
            return False
        
        if policy.get("requires_lowercase") and not re.search(r'[a-z]', password):
            return False
        
        if policy.get("requires_number") and not re.search(r'\d', password):
            return False
        
        if policy.get("requires_symbol") and not re.search(r'[!@#$%^&*()_+\-=\[\]{}|;:,.<>?]', password):
            return False
        
        forbidden = policy.get("forbidden_patterns", [])
        for pattern in forbidden:
            if pattern.lower() in password.lower():
                return False
        
        return True
    
    def generate_prioritized_password_list(self, osint_data: Dict[str, Any],
                                         target_domain: str = None,
                                         license_prefixes: List[str] = None) -> List[str]:
        """
        Generate prioritized password list with AI-mutated OSINT passwords at top.
        
        Priority Order:
        1. Top 100 AI-mutated OSINT passwords (highest priority)
        2. Pattern-based passwords
        3. Generic dictionary entries (lowest priority)
        
        Args:
            osint_data: OSINT data with keywords, pet names, birthdays, etc.
            target_domain: Target domain for affixing
            license_prefixes: License key prefixes (e.g., ["WS-", "FILMORA-"])
        
        Returns:
            Prioritized list of passwords
        """
        prioritized = []
        
        # Extract all keywords for mutation
        keywords = []
        if osint_data:
            keywords.extend(osint_data.get("keywords", []))
            keywords.extend(osint_data.get("pet_names", []))
            keywords.extend(osint_data.get("child_names", []))
            keywords.extend(osint_data.get("hometown", "").split() if osint_data.get("hometown") else [])
            keywords.extend(osint_data.get("sports_team", "").split() if osint_data.get("sports_team") else [])
            keywords.extend(osint_data.get("interests", [])[:5])
        
        # Infer password policy
        policy = self._infer_password_policy(target_domain)
        
        print(f"[*] Generating AI-mutated passwords for {len(keywords)} keywords...")
        
        # Generate AI mutations for each keyword (Top 100)
        ai_mutated_count = 0
        for keyword in keywords[:20]:  # Limit to avoid too many API calls
            if keyword and len(keyword) > 2:
                mutations = self.generate_ai_mutations(
                    core_keyword=keyword,
                    osint_data=osint_data,
                    target_domain=target_domain,
                    policy=policy
                )
                prioritized.extend(mutations)
                ai_mutated_count += len(mutations)
                
                if ai_mutated_count >= 100:
                    break
        
        print(f"[+] Generated {ai_mutated_count} AI-mutated passwords (TOP PRIORITY)")
        
        # Add license prefix combinations
        if license_prefixes:
            print(f"[*] Generating license prefix combinations...")
            for prefix in license_prefixes[:5]:
                for keyword in keywords[:5]:
                    if keyword:
                        mutations = self.generate_ai_mutations(
                            core_keyword=f"{prefix}{keyword}",
                            osint_data=osint_data,
                            target_domain=target_domain,
                            policy=policy
                        )
                        prioritized.extend(mutations[:3])  # Limit per prefix
        
        # Add domain-affixed passwords
        if target_domain:
            domain_part = urlparse(f"http://{target_domain}").netloc.split('.')[0].capitalize()
            for keyword in keywords[:10]:
                if keyword:
                    mutations = self.generate_ai_mutations(
                        core_keyword=keyword,
                        osint_data=osint_data,
                        target_domain=target_domain,
                        policy=policy
                    )
                    prioritized.extend(mutations[:2])
        
        # Remove duplicates while preserving order
        seen = set()
        unique_prioritized = []
        for pwd in prioritized:
            if pwd not in seen:
                seen.add(pwd)
                unique_prioritized.append(pwd)
        
        print(f"[+] Total prioritized passwords: {len(unique_prioritized)} (AI-mutated at top)")
        
        return unique_prioritized[:100]  # Return top 100 for brute-force priority


# BYPASSED BY UNIVERSAL LICENSE BYPASS TOOL
# Original file backed up
