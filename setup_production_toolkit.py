#!/usr/bin/env python3
"""
PRODUCTION TOOLKIT SETUP SCRIPT
Creates clean directory structure and organizes production-ready tools
"""

import os
import shutil
from pathlib import Path

# Core production tools to keep
CORE_TOOLS = [
    "master_bypass_controller.py",
    "universal_bypass_library.py",
    "universal_bypass_engine.py",
    "os_abstraction_layer.py",
    "unified_database_layer.py",
    "autonomous_cleanup_engine.py",
    "exploitability_scoring_engine.py",
    "exploit_kit_generator.py",
    "threat_intelligence_feed.py",
]

# Supporting tools (optional)
SUPPORTING_TOOLS = [
    "drive_license_scanner.py",
    "online_bypass_interceptor.py",
]

# Documentation files
DOCS = [
    "PRODUCTION_TOOLKIT.md",
    "UMC_CLI_GUIDE.md",
    "DEPLOYMENT_GUIDE.md",
    "requirements.txt",
]

def create_production_structure():
    """Create clean production toolkit structure"""
    base_dir = Path(__file__).parent
    prod_dir = base_dir / "PRODUCTION_TOOLKIT"
    archive_dir = base_dir / "ARCHIVE"
    
    # Create directories
    prod_dir.mkdir(exist_ok=True)
    archive_dir.mkdir(exist_ok=True)
    
    print(f"[*] Creating production toolkit structure...")
    print(f"[+] Production directory: {prod_dir}")
    print(f"[+] Archive directory: {archive_dir}")
    
    # Copy core tools
    copied = 0
    for tool in CORE_TOOLS:
        src = base_dir / tool
        if src.exists():
            dst = prod_dir / tool
            shutil.copy2(src, dst)
            print(f"[+] Copied: {tool}")
            copied += 1
        else:
            print(f"[!] Not found: {tool}")
    
    # Copy supporting tools
    for tool in SUPPORTING_TOOLS:
        src = base_dir / tool
        if src.exists():
            dst = prod_dir / tool
            shutil.copy2(src, dst)
            print(f"[+] Copied (supporting): {tool}")
            copied += 1
    
    # Copy documentation
    for doc in DOCS:
        src = base_dir / doc
        if src.exists():
            dst = prod_dir / doc
            shutil.copy2(src, dst)
            print(f"[+] Copied (doc): {doc}")
    
    # Copy requirements.txt
    req_file = base_dir / "requirements.txt"
    if req_file.exists():
        shutil.copy2(req_file, prod_dir / "requirements.txt")
    
    print(f"\n[+] Setup complete!")
    print(f"[+] Copied {copied} files to {prod_dir}")
    print(f"\n[*] Next steps:")
    print(f"    1. cd PRODUCTION_TOOLKIT")
    print(f"    2. pip install -r requirements.txt")
    print(f"    3. python master_bypass_controller.py --help")

if __name__ == "__main__":
    create_production_structure()

