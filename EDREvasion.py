#!/usr/bin/env python3
"""
EDR EVASION & PROCESS MANIPULATION MODULE

This module contains advanced techniques for bypassing Endpoint Detection and
Response (EDR) systems, including:
- AMSI & ETW patching via trampolines
- Direct syscall execution
- Syscall unhooking by reloading ntdll.dll
- Advanced process injection: Process Hollowing, Reflective DLL, Early Bird APC
- Hardware Breakpoint Injection

This is a reusable library for the Unified Security Toolkit.
"""

import os
import sys
import ctypes
import struct
import time
import random
from typing import Dict, Optional, Any, List

# Graceful colorama fallback
try:
    from colorama import Fore, Style
except ImportError:
    class _NoColor:
        def __getattr__(self, name): return ''
    Fore = Style = _NoColor()