# ============================================================
#  Clawd Mochi — Mood State Test Script
#  Tests all display states without needing Claude Code interaction
#
#  Usage:
#    .\tools\test_mood.ps1              # test all states
#    .\tools\test_mood.ps1 -IP 192.168.4.1
#    .\tools\test_mood.ps1 -State BUSY  # test single state
# ============================================================

param(
    [string]$IP = "clawd-mochi.local",
    [ValidateSet("ALL","IDLE","BUSY","DONE","APPROVAL")]
    [string]$State = "ALL"
)

$Base = "http://$IP"

function Set-Mood([string]$mood) {
    try {
        $r = Invoke-WebRequest -Uri "$Base/mood?state=$mood" -UseBasicParsing -TimeoutSec 3
        Write-Host "  -> /mood?state=$mood  ($($r.StatusCode))" -ForegroundColor DarkGray
    } catch {
        Write-Host "  -> FAILED: $_" -ForegroundColor Red
        exit 1
    }
}

function Show-State([string]$name, [string]$emoji, [string]$desc, [int]$seconds) {
    Write-Host ""
    Write-Host "=== $emoji  $name ===" -ForegroundColor Cyan
    Write-Host "    $desc" -ForegroundColor DarkYellow
    Write-Host "    Duration: ${seconds}s" -ForegroundColor DarkGray
    Set-Mood $name
    for ($i = $seconds; $i -gt 0; $i--) {
        Write-Host "`r    Watching... $i s " -NoNewline -ForegroundColor DarkCyan
        Start-Sleep -Seconds 1
    }
    Write-Host "`r    Done.            " -ForegroundColor Green
}

# ── Connectivity check ──────────────────────────────────────
Write-Host ""
Write-Host "Clawd Mochi Mood Tester" -ForegroundColor Yellow
Write-Host "Target: $Base" -ForegroundColor DarkGray
Write-Host ""

try {
    $r = Invoke-WebRequest -Uri "$Base/state" -UseBasicParsing -TimeoutSec 5
    Write-Host "Connected! Device state: $($r.Content)" -ForegroundColor Green
} catch {
    Write-Host "Cannot reach $Base — is the ESP32 powered on?" -ForegroundColor Red
    Write-Host "Try: .\tools\test_mood.ps1 -IP 192.168.4.1" -ForegroundColor DarkGray
    exit 1
}

# ── Run tests ───────────────────────────────────────────────
if ($State -eq "ALL") {
    Write-Host ""
    Write-Host "Testing all states in sequence..." -ForegroundColor Yellow
    Write-Host "Watch the TFT screen for each expression." -ForegroundColor DarkGray

    # 1. IDLE — static normal eyes
    Show-State "IDLE"     "[= =]"  "Static square eyes. No animation." 4

    # 2. BUSY — rapid blink
    Show-State "BUSY"     "[>< ]"  "Eyes blinking rapidly (~500ms). Claude is thinking." 6

    # 3. APPROVAL — Mi cat animation
    Show-State "APPROVAL" "[cat]"  "Cat GIF animation looping. Claude waiting for approval." 8

    # 4. DONE — happy squish
    Show-State "DONE"     "[> <]"  "Happy squish eyes. Task complete." 4

    # 5. Back to IDLE
    Show-State "IDLE"     "[= =]"  "Back to idle. Should be static eyes again." 3

    Write-Host ""
    Write-Host "All tests complete!" -ForegroundColor Green
    Write-Host ""

} else {
    # Single state test — hold for 30s so user can inspect
    $descriptions = @{
        "IDLE"     = "Static square eyes. No animation."
        "BUSY"     = "Eyes blinking rapidly (~500ms). Claude is thinking."
        "DONE"     = "Happy squish eyes (> <). Task complete."
        "APPROVAL" = "Cat GIF animation looping. Waiting for user approval."
    }
    $emojis = @{
        "IDLE"     = "[= =]"
        "BUSY"     = "[>< ]"
        "DONE"     = "[> <]"
        "APPROVAL" = "[cat]"
    }

    Write-Host ""
    Write-Host "Holding $State for 30s. Press Ctrl+C to stop early." -ForegroundColor Yellow
    Show-State $State $emojis[$State] $descriptions[$State] 30

    # Reset to IDLE
    Write-Host ""
    Write-Host "Resetting to IDLE..." -ForegroundColor DarkGray
    Set-Mood "IDLE"
}

Write-Host ""
