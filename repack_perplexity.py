#!/usr/bin/env python3
"""
Quick Repack Script - Run this AFTER closing Perplexity completely
"""

import subprocess
import sys
from pathlib import Path

asar_path = Path(r"C:\Users\jamie\AppData\Local\Programs\Perplexity\resources\app.asar")
extract_dir = asar_path.parent / "app_extracted"
temp_asar = asar_path.with_suffix('.asar.temp')

print("[*] Repacking app.asar...")

# Pack to temp file
result = subprocess.run(
    f'asar pack "{extract_dir}" "{temp_asar}"',
    shell=True,
    capture_output=True,
    text=True
)

if result.returncode != 0:
    result = subprocess.run(
        f'npx asar pack "{extract_dir}" "{temp_asar}"',
        shell=True,
        capture_output=True,
        text=True
    )

if result.returncode != 0:
    print(f"[!] Failed: {result.stderr}")
    sys.exit(1)

# Replace original
print("[*] Replacing original file...")
ps_cmd = f'Remove-Item "{asar_path}" -Force -ErrorAction SilentlyContinue; Move-Item "{temp_asar}" "{asar_path}" -Force'
result = subprocess.run(f'powershell -Command "{ps_cmd}"', shell=True)

if result.returncode == 0:
    print("[+] Success! Restart Perplexity to apply changes.")
else:
    print("[!] Failed to replace file. Make sure Perplexity is completely closed.")
    print("[*] You can manually run:")
    print(f'    Remove-Item "{asar_path}" -Force')
    print(f'    Move-Item "{temp_asar}" "{asar_path}" -Force')
