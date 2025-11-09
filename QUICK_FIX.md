# QUICK FIX - SheerID Bypass

## Current Issue
Hosts file is blocking `services.sheerid.com`, causing "page not found" error.

## Solution: Browser Console Script (Easiest)

### Step 1: Unblock Hosts File
Run PowerShell **as Administrator**:
```powershell
cd c:\Users\jamie\Desktop\realtools
python sheerid_bypass.py --unblock
```

### Step 2: Use Browser Script
1. Open the signup page in your browser
2. Press **F12** to open DevTools
3. Go to **Console** tab
4. Copy and paste this script:

```javascript
// SHEERID BYPASS - Enhanced Version
(function() {
    console.log('%c[SheerID Bypass] Activated', 'color: lime; font-size: 16px; font-weight: bold');
    
    // Override fetch to intercept SheerID API calls
    const originalFetch = window.fetch;
    window.fetch = function(...args) {
        const url = args[0];
        if (typeof url === 'string' && (url.includes('sheerid') || url.includes('verify'))) {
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
        if (this._url && (this._url.includes('sheerid') || this._url.includes('verify'))) {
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
    
    // Handle iframe/postMessage
    window.addEventListener('message', function(event) {
        if (event.data && event.data.type === 'sheerid-verification') {
            console.log('[SheerID Bypass] Received verification message');
        }
    });
    
    console.log('[SheerID Bypass] All interceptors active');
})();
```

5. Press **Enter**
6. Try signing up again with: `madison.l@email.stanford.edu`

## Alternative: Keep Hosts Blocked + Fix Server

If you want to keep the hosts file blocked, you need to:
1. Run server on port 80 (requires admin)
2. Handle HTTPS properly

Run PowerShell **as Administrator**:
```powershell
cd c:\Users\jamie\Desktop\realtools
python sheerid_bypass.py --all
```

Then manually change browser URL from `https://` to `http://` when the verification page loads.

