#!/usr/bin/env python3
"""
CORS BYPASS PROXY - Fix CORS errors for Cloudflare Access and other services
Intercepts requests and adds proper CORS headers to bypass browser restrictions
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
from urllib.parse import urlparse, parse_qs, urlencode
import urllib.request
import urllib.error

class CORSBypassProxy:
    """Proxy server that adds CORS headers to bypass browser restrictions"""
    
    def __init__(self, port: int = 8080):
        self.port = port
        self.proxy_process = None
    
    def create_proxy_server(self) -> str:
        """Create CORS bypass proxy server"""
        proxy_script = f"""
import sys
import http.server
import socketserver
import json
import urllib.request
import urllib.parse
from urllib.parse import urlparse, parse_qs

PORT = {self.port}

class CORSProxyHandler(http.server.BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        # Suppress default logging
        pass
    
    def do_OPTIONS(self):
        # Handle preflight requests
        self.send_response(200)
        self._add_cors_headers()
        self.end_headers()
    
    def do_GET(self):
        self._handle_request('GET')
    
    def do_POST(self):
        self._handle_request('POST')
    
    def do_PUT(self):
        self._handle_request('PUT')
    
    def do_DELETE(self):
        self._handle_request('DELETE')
    
    def _add_cors_headers(self):
        # Add CORS headers to response
        origin = self.headers.get('Origin', '*')
        self.send_header('Access-Control-Allow-Origin', origin)
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, Authorization, X-Requested-With')
        self.send_header('Access-Control-Allow-Credentials', 'true')
        self.send_header('Access-Control-Max-Age', '3600')
    
    def _handle_request(self, method):
        # Handle HTTP requests and proxy them with CORS headers
        try:
            # Get target URL from query parameter or path
            parsed = urlparse(self.path)
            target_url = None
            
            # Check for URL in query params
            if parsed.query:
                params = parse_qs(parsed.query)
                if 'url' in params:
                    target_url = params['url'][0]
            
            # If no URL param, try to extract from path
            if not target_url:
                # Handle Cloudflare Access URLs
                if 'cloudflareaccess.com' in self.headers.get('Host', '') or '/cdn-cgi/access/' in parsed.path:
                    # Reconstruct URL from headers
                    host = self.headers.get('Host', '')
                    scheme = 'https' if self.headers.get('X-Forwarded-Proto') == 'https' else 'http'
                    target_url = f"{{scheme}}://{{host}}{{parsed.path}}"
                    if parsed.query:
                        target_url += f"?{{parsed.query}}"
                else:
                    # Default: proxy to the requested path
                    host = self.headers.get('Host', '')
                    scheme = 'https'
                    target_url = f"{{scheme}}://{{host}}{{parsed.path}}"
                    if parsed.query:
                        target_url += f"?{{parsed.query}}"
            
            if not target_url:
                self.send_response(400)
                self.end_headers()
                self.wfile.write(b'Missing target URL')
                return
            
            # Create request
            req = urllib.request.Request(target_url, method=method)
            
            # Copy headers (except Host and Connection)
            for header, value in self.headers.items():
                if header.lower() not in ['host', 'connection', 'proxy-connection']:
                    req.add_header(header, value)
            
            # Handle POST/PUT data
            if method in ['POST', 'PUT']:
                content_length = int(self.headers.get('Content-Length', 0))
                if content_length > 0:
                    post_data = self.rfile.read(content_length)
                    req.data = post_data
            
            # Make request
            try:
                with urllib.request.urlopen(req, timeout=30) as response:
                    # Send response with CORS headers
                    self.send_response(response.getcode())
                    
                    # Copy response headers
                    for header, value in response.headers.items():
                        if header.lower() not in ['content-encoding', 'transfer-encoding', 'content-length']:
                            self.send_header(header, value)
                    
                    # Add CORS headers
                    self._add_cors_headers()
                    self.end_headers()
                    
                    # Send response body
                    self.wfile.write(response.read())
            except urllib.error.HTTPError as e:
                # Handle HTTP errors but still add CORS headers
                self.send_response(e.code)
                self._add_cors_headers()
                self.end_headers()
                try:
                    self.wfile.write(e.read())
                except:
                    self.wfile.write(str(e).encode())
            except Exception as e:
                self.send_response(500)
                self._add_cors_headers()
                self.end_headers()
                self.wfile.write(str(e).encode())
                
        except Exception as e:
            self.send_response(500)
            self._add_cors_headers()
            self.end_headers()
            self.wfile.write(f"Error: {{str(e)}}".encode())

if __name__ == "__main__":
    try:
        with socketserver.TCPServer(("", PORT), CORSProxyHandler) as httpd:
            print(f"[+] CORS Bypass Proxy running on port {{PORT}}")
            print(f"[+] Use: http://127.0.0.1:{{PORT}}/?url=<target_url>")
            httpd.serve_forever()
    except PermissionError:
        print(f"[!] ERROR: Need administrator privileges to bind to port {{PORT}}")
        print(f"[!] Run as Administrator or use a different port")
        sys.exit(1)
"""
        proxy_file = tempfile.NamedTemporaryFile(mode='w', suffix='_cors_proxy.py', delete=False, encoding='utf-8')
        proxy_file.write(proxy_script)
        proxy_file.close()
        return proxy_file.name
    
    def start(self) -> bool:
        """Start the proxy server"""
        try:
            proxy_script = self.create_proxy_server()
            self.proxy_process = subprocess.Popen(
                [sys.executable, proxy_script],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
            )
            time.sleep(1)
            if self.proxy_process.poll() is None:
                print(f"[+] CORS bypass proxy started on port {self.port}")
                return True
            else:
                print("[!] Failed to start proxy server")
                return False
        except Exception as e:
            print(f"[!] Error starting proxy: {e}")
            return False
    
    def stop(self):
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
        script = f"""
// CORS BYPASS - Inject into browser console
(function() {{
    console.log('%c[CORS Bypass] Activated', 'color: lime; font-size: 16px; font-weight: bold');
    
    const PROXY_URL = 'http://127.0.0.1:{self.port}';
    
    // Override fetch to proxy through CORS bypass
    const originalFetch = window.fetch;
    window.fetch = function(...args) {{
        const url = args[0];
        const init = args[1] || {{}};
        
        // Check if URL needs CORS bypass
        if (typeof url === 'string' && (
            url.includes('cloudflareaccess.com') || 
            url.includes('cdn-cgi/access/') ||
            url.includes('_restricted/')
        )) {{
            console.log('[CORS Bypass] Intercepted:', url);
            const proxyUrl = `${{PROXY_URL}}/?url=${{encodeURIComponent(url)}}`;
            return originalFetch(proxyUrl, init);
        }}
        return originalFetch.apply(this, args);
    }};
    
    // Override XMLHttpRequest
    const originalXHROpen = XMLHttpRequest.prototype.open;
    const originalXHRSend = XMLHttpRequest.prototype.send;
    
    XMLHttpRequest.prototype.open = function(method, url, ...args) {{
        this._url = url;
        this._method = method;
        return originalXHROpen.apply(this, [method, url, ...args]);
    }};
    
    XMLHttpRequest.prototype.send = function(...args) {{
        if (this._url && (
            this._url.includes('cloudflareaccess.com') || 
            this._url.includes('cdn-cgi/access/') ||
            this._url.includes('_restricted/')
        )) {{
            console.log('[CORS Bypass] Intercepted XHR:', this._url);
            const proxyUrl = `${{PROXY_URL}}/?url=${{encodeURIComponent(this._url)}}`;
            this._url = proxyUrl;
        }}
        return originalXHRSend.apply(this, args);
    }};
    
    // Override script tag loading
    const originalCreateElement = document.createElement;
    document.createElement = function(tagName, ...args) {{
        const element = originalCreateElement.apply(this, [tagName, ...args]);
        
        if (tagName.toLowerCase() === 'script') {{
            const originalSrcSetter = Object.getOwnPropertyDescriptor(HTMLScriptElement.prototype, 'src').set;
            Object.defineProperty(element, 'src', {{
                set: function(url) {{
                    if (url && (
                        url.includes('cloudflareaccess.com') || 
                        url.includes('cdn-cgi/access/') ||
                        url.includes('_restricted/')
                    )) {{
                        console.log('[CORS Bypass] Intercepted script:', url);
                        const proxyUrl = `${{PROXY_URL}}/?url=${{encodeURIComponent(url)}}`;
                        originalSrcSetter.call(this, proxyUrl);
                    }} else {{
                        originalSrcSetter.call(this, url);
                    }}
                }},
                get: function() {{
                    return this.getAttribute('src');
                }}
            }});
        }}
        
        return element;
    }};
    
    console.log('[CORS Bypass] All interceptors active');
}})();
"""
        return script


def main():
    """Main function"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="CORS Bypass Proxy - Fix CORS errors for Cloudflare Access and other services"
    )
    parser.add_argument(
        "--port", type=int, default=8080,
        help="Port for proxy server (default: 8080)"
    )
    parser.add_argument(
        "--script", action="store_true",
        help="Generate browser console script"
    )
    parser.add_argument(
        "--start", action="store_true",
        help="Start the proxy server"
    )
    
    args = parser.parse_args()
    
    proxy = CORSBypassProxy(port=args.port)
    
    if args.script:
        script = proxy.generate_browser_script()
        print("\n" + "="*60)
        print("BROWSER CONSOLE SCRIPT - Copy and paste into browser console:")
        print("="*60 + "\n")
        print(script)
        print("\n" + "="*60)
    
    if args.start:
        if proxy.start():
            print(f"\n[+] CORS bypass proxy running on port {args.port}")
            print("[*] Next steps:")
            print("    1. Use the browser script (--script) in console")
            print("    2. Or configure browser to use proxy: 127.0.0.1:8080")
            print("\n[*] Press Ctrl+C to stop proxy")
            try:
                while True:
                    time.sleep(1)
            except KeyboardInterrupt:
                proxy.stop()
                print("\n[+] Cleanup complete")
        else:
            print("\n[!] Failed to start proxy")
    
    if not args.script and not args.start:
        parser.print_help()
        print("\n[*] Use --start to start proxy, --script to get browser script")


if __name__ == "__main__":
    main()

