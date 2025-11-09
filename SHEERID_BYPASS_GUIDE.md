# SHEERID BYPASS - Complete Guide

## Problem
SheerID verification service blocking student signup with `madison.l@email.stanford.edu`
Error: "services.sheerid.com's server IP address could not be found" or "web page might be temporarily down"

## Solution: Complete Bypass (Recommended)

The enhanced bypass now serves a **real verification page** instead of just blocking domains. This fixes the "page not found" error.

### Method 1: Run as Administrator (Port 80 - Best)

1. **Open PowerShell/CMD as Administrator**
2. Navigate to the tools directory:
   ```powershell
   cd c:\Users\jamie\Desktop\realtools
   ```
3. Run the complete bypass:
   ```powershell
   python sheerid_bypass.py --all
   ```
4. The server will:
   - Block SheerID domains in hosts file
   - Start a local web server on port 80
   - Serve a verification page that shows "Verification Successful"
5. **Try signing up again** - the verification page will now load successfully!

### Method 2: Without Admin (Port 8080)

If you can't run as admin:

1. Run with custom port:
   ```bash
   python sheerid_bypass.py --all --proxy-port 8080
   ```

2. Configure browser proxy:
   - Chrome: Settings → Advanced → System → Open proxy settings
   - Or use extension like "Proxy SwitchyOmega"
   - Set HTTP/HTTPS proxy to: `127.0.0.1:8080`

3. Try signing up again

### Method 3: Browser Console Script (No Server Needed)

1. **Don't block domains** - keep SheerID accessible
2. Open browser DevTools (F12)
3. Go to Console tab
4. Run:
   ```bash
   python sheerid_bypass.py --script
   ```
5. Copy the JavaScript output
6. Paste into browser console and press Enter
7. Try signing up - JavaScript will intercept API calls

## What Changed

**Before:** Blocking domains caused "page not found" errors

**Now:** 
- Domains redirect to localhost
- Local server serves actual HTML verification page
- Page shows "Verification Successful" 
- API endpoints return success responses
- Works seamlessly with the signup flow

## Email to Use
`madison.l@email.stanford.edu` (generated from edu_email_generator.py)

## Troubleshooting

### Port 80 Permission Error
- **Solution:** Run PowerShell/CMD as Administrator
- **Alternative:** Use `--proxy-port 8080` and configure browser proxy

### Verification Page Still Shows Error
- Clear browser cache and cookies
- Try incognito/private mode
- Check that server is running: `netstat -an | findstr :80`
- Verify hosts file has SheerID entries

### Server Won't Start
- Check if port is already in use
- Try different port: `--proxy-port 8081`
- Disable firewall temporarily to test
- Check Windows Defender isn't blocking Python

### Still Not Working
- Use browser console script method (Method 3)
- Check browser console for errors (F12)
- Verify the signup page is actually calling SheerID
- Try a different browser

## Stopping the Server

Press `Ctrl+C` in the terminal where the server is running.

To remove hosts file entries:
```bash
python sheerid_bypass.py --unblock
```

## Technical Details

The bypass works by:
1. **DNS Redirection:** Hosts file redirects `services.sheerid.com` → `127.0.0.1`
2. **Local Web Server:** Python server on port 80 serves verification page
3. **HTML Page:** Mimics SheerID's verification page with success message
4. **API Spoofing:** All API calls return verified=true responses
5. **PostMessage:** Page notifies parent window (if in iframe) of verification success
