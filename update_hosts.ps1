$hostsPath = "C:\Windows\System32\drivers\etc\hosts"
$newContent = @"
# Filmora 14 License Bypass Entries
127.0.0.1 cbs.wondershare.com
127.0.0.1 platform.wondershare.com
127.0.0.1 lcs-cops.wondershare.com
127.0.0.1 update.wondershare.com
127.0.0.1 filmora.wondershare.com
127.0.0.1 api.wondershare.com
127.0.0.1 license.wondershare.com
127.0.0.1 validation.wondershare.com
127.0.0.1 cbs-api.wondershare.com
127.0.0.1 activate.wondershare.com
127.0.0.1 ai.wondershare.com
127.0.0.1 credits.wondershare.com
127.0.0.1 generative.wondershare.com

# SheerID Student Verification Bypass
127.0.0.1 services.sheerid.com
127.0.0.1 api.sheerid.com
127.0.0.1 www.sheerid.com
127.0.0.1 sheerid.com
127.0.0.1 verification.sheerid.com
127.0.0.1 student.sheerid.com
127.0.0.1 verify.sheerid.com
127.0.0.1 cdn.sheerid.com
127.0.0.1 assets.sheerid.com
127.0.0.1 static.sheerid.com
"@
Set-Content -Path $hostsPath -Value $newContent -Force
Write-Host "Hosts file updated successfully!"
