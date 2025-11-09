# CORS BYPASS - Fix Cloudflare Access CORS Errors

## Problem
Perplexity AI is trying to load scripts from Cloudflare Access, but CORS policy blocks them:
```
Access to script at 'https://perplexity-ai.cloudflareaccess.com/...' 
from origin 'https://www.perplexity.ai' has been blocked by CORS policy
```

## Solution: CORS Bypass Proxy

### Method 1: Browser Console Script (Easiest)

1. **Start the proxy server:**
   ```bash
   python cors_bypass.py --start
   ```

2. **Open Perplexity AI in your browser**

3. **Open DevTools (F12) → Console tab**

4. **Run this command to get the script:**
   ```bash
   python cors_bypass.py --script
   ```

5. **Copy and paste the JavaScript into the console**

6. **Refresh the page** - CORS errors should be bypassed

### Method 2: Manual Proxy Configuration

1. Start proxy:
   ```bash
   python cors_bypass.py --start --port 8080
   ```

2. Configure browser proxy:
   - Chrome: Settings → Advanced → System → Open proxy settings
   - Set HTTP/HTTPS proxy to: `127.0.0.1:8080`

3. Access Perplexity AI - requests will be proxied automatically

## How It Works

The tool:
1. **Intercepts requests** to Cloudflare Access endpoints
2. **Proxies them** through a local server
3. **Adds CORS headers** (`Access-Control-Allow-Origin: *`)
4. **Returns responses** that browsers accept

## What Gets Bypassed

- Cloudflare Access login redirects
- Restricted feature scripts (`_restricted/`)
- Any cross-origin requests blocked by CORS

## Troubleshooting

### Proxy Won't Start
- Check if port is already in use: `netstat -an | findstr :8080`
- Try different port: `python cors_bypass.py --start --port 8081`

### Script Still Blocked
- Make sure proxy is running before injecting script
- Check browser console for proxy connection errors
- Try clearing browser cache

### Still Not Working
- The Cloudflare Access endpoint might require authentication
- Try accessing Perplexity AI in incognito mode
- Check if the URL pattern matches (should include `cloudflareaccess.com` or `_restricted/`)

