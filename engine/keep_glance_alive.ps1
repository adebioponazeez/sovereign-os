$alive = $false
try {
    $r = Invoke-WebRequest -Uri "http://127.0.0.1:8080" -UseBasicParsing -TimeoutSec 3
    if ($r.StatusCode -eq 200) { $alive = $true }
} catch {}
if (-not $alive) {
    Start-ScheduledTask -TaskName "GlancePermanentServer" -ErrorAction SilentlyContinue
}
