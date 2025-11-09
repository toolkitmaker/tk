#!/usr/bin/env python3
"""
SHEERID BYPASS TOOL - Student Verification Bypass
Bypasses SheerID student verification by blocking domains and spoofing API responses
"""

import os
import sys
import json
import time
import threading
import subprocess
import tempfile
from pathlib import Path
from typing import Dict, Any
import http.server
import socketserver
from urllib.parse import urlparse, parse_qs

# SheerID domains to block
SHEERID_DOMAINS = [
    "services.sheerid.com",
    "api.sheerid.com",
    "www.sheerid.com",
    "sheerid.com",
    "verification.sheerid.com",
    "student.sheerid.com",
    "verify.sheerid.com",
    "cdn.sheerid.com",
    "assets.sheerid.com",
    "static.sheerid.com",
]


class SheerIDBypass:
    """Bypass SheerID student verification"""
    
    def __init__(self):
        self.hosts_path = r"C:\Windows\System32\drivers\etc\hosts"
        self.proxy_port = 80  # Use port 80 for direct domain redirection
        self.proxy_process = None
    
    def update_hosts_file(self, add: bool = True) -> bool:
        """Add or remove SheerID domains from hosts file"""
        try:
            # Read current hosts file
            if os.path.exists(self.hosts_path):
                with open(self.hosts_path, 'r', encoding='utf-8') as f:
                    content = f.read()
            else:
                content = ""
            
            if add:
                # Check if already added
                if "services.sheerid.com" in content:
                    print("[!] SheerID domains already blocked in hosts file")
                    return True
                
                # Add SheerID entries
                sheerid_block = "\n# SheerID Student Verification Bypass\n"
                for domain in SHEERID_DOMAINS:
                    sheerid_block += f"127.0.0.1 {domain}\n"
                
                # Append to existing content
                new_content = content.rstrip() + "\n" + sheerid_block
                
                # Write back
                with open(self.hosts_path, 'w', encoding='utf-8') as f:
                    f.write(new_content)
                
                print(f"[+] Added {len(SHEERID_DOMAINS)} SheerID domains to hosts file")
                return True
            else:
                # Remove SheerID entries
                lines = content.split('\n')
                new_lines = []
                skip_block = False
                
                for line in lines:
                    if "# SheerID Student Verification Bypass" in line:
                        skip_block = True
                        continue
                    if skip_block and line.strip() and not line.strip().startswith('#'):
                        if any(domain in line for domain in SHEERID_DOMAINS):
                            continue
                        skip_block = False
                    if skip_block and line.strip() == "":
                        skip_block = False
                        continue
                    new_lines.append(line)
                
                with open(self.hosts_path, 'w', encoding='utf-8') as f:
                    f.write('\n'.join(new_lines))
                
                print("[+] Removed SheerID domains from hosts file")
                return True
                
        except PermissionError:
            print("[!] ERROR: Need administrator privileges to modify hosts file")
            print("[!] Run PowerShell as Administrator and try again")
            return False
        except Exception as e:
            print(f"[!] Error updating hosts file: {e}")
            return False
    
    def create_proxy_server(self) -> str:
        """Create local web server that mimics SheerID verification page and API"""
        verification_html = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Student Verification - SheerID</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            margin: 0;
            padding: 20px;
            background: #f5f5f5;
            display: flex;
            justify-content: center;
            align-items: center;
            min-height: 100vh;
        }}
        .container {{
            background: white;
            padding: 40px;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            max-width: 500px;
            width: 100%;
        }}
        .success {{
            text-align: center;
            color: #28a745;
        }}
        .success-icon {{
            font-size: 64px;
            margin-bottom: 20px;
        }}
        h1 {{
            margin: 0 0 10px 0;
            color: #333;
        }}
        p {{
            color: #666;
            margin: 10px 0;
        }}
        .loading {{
            display: none;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div id="loading" class="loading">
            <p>Verifying student status...</p>
        </div>
        <div id="success" class="success">
            <div class="success-icon">&#10004;</div>
            <h1>Verification Successful</h1>
            <p>Your student status has been verified.</p>
            <p><strong>Email:</strong> madison.l@email.stanford.edu</p>
            <p>You can now close this window and continue with your signup.</p>
        </div>
    </div>
    <script>
        // Auto-verify on page load
        setTimeout(function() {{
            document.getElementById('loading').style.display = 'none';
            document.getElementById('success').style.display = 'block';
            
            // Notify parent window if in iframe
            if (window.parent !== window) {{
                window.parent.postMessage({{
                    type: 'sheerid-verification',
                    status: 'verified',
                    verified: true,
                    student: true,
                    eligible: true,
                    verificationStatus: 'APPROVED'
                }}, '*');
            }}
            
            // Also set localStorage for persistence
            try {{
                localStorage.setItem('sheerid_verified', 'true');
                localStorage.setItem('sheerid_status', 'APPROVED');
            }} catch(e) {{
                console.log('localStorage not available');
            }}
        }}, 500);
    </script>
</body>
</html>"""
        
        proxy_script = f"""
import sys
import http.server
import socketserver
import json
import urllib.parse
from urllib.parse import urlparse, parse_qs

PORT = {self.proxy_port}

VERIFICATION_HTML = {repr(verification_html)}

class SheerIDProxyHandler(http.server.BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        # Suppress default logging
        pass
    
    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        host = self.headers.get('Host', '')
        
        # Handle verification page
        if '/verify/' in path or 'sheerid' in host.lower():
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(VERIFICATION_HTML.encode('utf-8'))
            return
        
        # Handle API endpoints
        if '/api/' in path or path.endswith('.json') or 'api' in path.lower():
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
            self.send_header('Access-Control-Allow-Headers', 'Content-Type')
            self.end_headers()
            
            response = {{
                "status": "verified",
                "verified": True,
                "student": True,
                "eligible": True,
                "verificationStatus": "APPROVED",
                "message": "Student verification successful",
                "email": "madison.l@email.stanford.edu"
            }}
            self.wfile.write(json.dumps(response).encode())
            return
        
        # Default: serve verification page
        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(VERIFICATION_HTML.encode('utf-8'))
    
    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path.lower()
        host = self.headers.get('Host', '')
        
        # Handle all POST requests to SheerID
        if 'sheerid' in host.lower() or 'verify' in path or '/api/' in path:
            content_length = int(self.headers.get('Content-Length', 0))
            post_data = self.rfile.read(content_length)
            
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
            self.send_header('Access-Control-Allow-Headers', 'Content-Type')
            self.end_headers()
            
            response = {{
                "status": "verified",
                "verified": True,
                "student": True,
                "eligible": True,
                "verificationStatus": "APPROVED",
                "message": "Student verification successful",
                "email": "madison.l@email.stanford.edu"
            }}
            self.wfile.write(json.dumps(response).encode())
            return
        
        # Default success response
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        response = {{"status": "verified", "verified": True}}
        self.wfile.write(json.dumps(response).encode())
    
    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

if __name__ == "__main__":
    try:
        with socketserver.TCPServer(("", PORT), SheerIDProxyHandler) as httpd:
            print(f"[+] SheerID Bypass Server running on port {{PORT}}")
            print(f"[+] Access at: http://services.sheerid.com/verify/...")
            httpd.serve_forever()
    except PermissionError:
        print(f"[!] ERROR: Need administrator privileges to bind to port {{PORT}}")
        print(f"[!] Run as Administrator or use --proxy-port 8080")
        sys.exit(1)
"""
        proxy_file = tempfile.NamedTemporaryFile(mode='w', suffix='_sheerid_proxy.py', delete=False, encoding='utf-8')
        proxy_file.write(proxy_script)
        proxy_file.close()
        return proxy_file.name
    
    def start_proxy(self) -> bool:
        """Start the proxy server"""
        try:
            proxy_script = self.create_proxy_server()
            self.proxy_process = subprocess.Popen(
                [sys.executable, proxy_script],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
            )
            time.sleep(1)  # Give it time to start
            if self.proxy_process.poll() is None:
                print(f"[+] SheerID bypass proxy started on port {self.proxy_port}")
                return True
            else:
                print("[!] Failed to start proxy server")
                return False
        except Exception as e:
            print(f"[!] Error starting proxy: {e}")
            return False
    
    def stop_proxy(self):
        """Stop the proxy server"""
        if self.proxy_process:
            try:
                self.proxy_process.terminate()
                self.proxy_process.wait(timeout=5)
                print("[+] Proxy server stopped")
            except:
                self.proxy_process.kill()
                print("[+] Proxy server killed")
    
    def generate_browser_script(self) -> str:
        """Generate JavaScript to inject into browser console"""
        script = """
// SHEERID BYPASS - Inject into browser console
(function() {
    console.log('%c[SheerID Bypass] Activated', 'color: lime; font-size: 16px; font-weight: bold');
    
    // Override fetch to intercept SheerID API calls
    const originalFetch = window.fetch;
    window.fetch = function(...args) {
        const url = args[0];
        if (typeof url === 'string' && url.includes('sheerid')) {
            console.log('[SheerID Bypass] Intercepted:', url);
            return Promise.resolve(new Response(JSON.stringify({
                status: 'verified',
                verified: true,
                student: true,
                eligible: true,
                verificationStatus: 'APPROVED',
                message: 'Student verification successful'
            }), {
                status: 200,
                statusText: 'OK',
                headers: {'Content-Type': 'application/json'}
            }));
        }
        return originalFetch.apply(this, args);
    };
    
    // Override XMLHttpRequest
    const originalXHROpen = XMLHttpRequest.prototype.open;
    const originalXHRSend = XMLHttpRequest.prototype.send;
    
    XMLHttpRequest.prototype.open = function(method, url, ...args) {
        this._url = url;
        return originalXHROpen.apply(this, [method, url, ...args]);
    };
    
    XMLHttpRequest.prototype.send = function(...args) {
        if (this._url && this._url.includes('sheerid')) {
            console.log('[SheerID Bypass] Intercepted XHR:', this._url);
            setTimeout(() => {
                Object.defineProperty(this, 'status', {value: 200, writable: false});
                Object.defineProperty(this, 'statusText', {value: 'OK', writable: false});
                Object.defineProperty(this, 'responseText', {
                    value: JSON.stringify({
                        status: 'verified',
                        verified: true,
                        student: true,
                        eligible: true,
                        verificationStatus: 'APPROVED',
                        message: 'Student verification successful'
                    }),
                    writable: false
                });
                Object.defineProperty(this, 'readyState', {value: 4, writable: false});
                if (this.onreadystatechange) this.onreadystatechange();
                if (this.onload) this.onload();
            }, 100);
            return;
        }
        return originalXHRSend.apply(this, args);
    };
    
    // Override verification functions
    window.verifyStudent = () => ({verified: true, status: 'APPROVED'});
    window.checkStudentStatus = () => ({verified: true, status: 'APPROVED'});
    
    console.log('[SheerID Bypass] All interceptors active');
})();
"""
        return script


def main():
    """Main function"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Bypass SheerID student verification"
    )
    parser.add_argument(
        "--block", action="store_true",
        help="Block SheerID domains in hosts file"
    )
    parser.add_argument(
        "--unblock", action="store_true",
        help="Remove SheerID blocks from hosts file"
    )
    parser.add_argument(
        "--proxy", action="store_true",
        help="Start local proxy server to spoof API responses"
    )
    parser.add_argument(
        "--script", action="store_true",
        help="Generate browser console script"
    )
    parser.add_argument(
        "--all", action="store_true",
        help="Block domains AND start proxy (recommended)"
    )
    parser.add_argument(
        "--proxy-port", type=int, default=80,
        help="Port for proxy server (default: 80, requires admin)"
    )
    
    args = parser.parse_args()
    
    bypass = SheerIDBypass()
    bypass.proxy_port = args.proxy_port
    
    if args.all:
        print("[*] Setting up complete SheerID bypass...")
        print(f"[*] Using port {bypass.proxy_port} (requires admin if port < 1024)")
        bypass.update_hosts_file(add=True)
        if bypass.start_proxy():
            print("\n[+] Setup complete!")
            print("[*] The verification page will now load from localhost")
            print("[*] Try signing up again with: madison.l@email.stanford.edu")
            print(f"[*] Server running on port {bypass.proxy_port}")
            print("\n[*] Press Ctrl+C to stop server")
            try:
                while True:
                    time.sleep(1)
            except KeyboardInterrupt:
                bypass.stop_proxy()
                print("\n[+] Cleanup complete")
        else:
            print("\n[!] Failed to start server. Try:")
            print("    1. Run as Administrator (for port 80)")
            print("    2. Or use: python sheerid_bypass.py --all --proxy-port 8080")
            print("    3. Then configure browser proxy to 127.0.0.1:8080")
    
    elif args.block:
        bypass.update_hosts_file(add=True)
    
    elif args.unblock:
        bypass.update_hosts_file(add=False)
    
    elif args.proxy:
        bypass.start_proxy()
        print("\n[*] Proxy running. Configure browser to use: 127.0.0.1:8080")
        print("[*] Press Ctrl+C to stop")
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            bypass.stop_proxy()
    
    elif args.script:
        script = bypass.generate_browser_script()
        print("\n" + "="*60)
        print("BROWSER CONSOLE SCRIPT - Copy and paste into browser console:")
        print("="*60 + "\n")
        print(script)
        print("\n" + "="*60)
    
    else:
        parser.print_help()
        print("\n[*] Recommended: Use --all for complete bypass")


if __name__ == "__main__":
    main()

