param(
    [switch]$UseDirectMLWhisper
)

# Optional local configuration. Create .env from .env.example and paste secrets
# there; values are loaded into this process before the backend starts.
$envFile = Join-Path $PSScriptRoot ".env"
if (Test-Path $envFile) {
    foreach ($rawLine in Get-Content $envFile) {
        $line = $rawLine.Trim()
        if (-not $line -or $line.StartsWith("#") -or -not $line.Contains("=")) {
            continue
        }
        $parts = $line -split "=", 2
        $name = $parts[0].Trim()
        $value = $parts[1].Trim()
        if (($value.StartsWith('"') -and $value.EndsWith('"')) -or ($value.StartsWith("'") -and $value.EndsWith("'"))) {
            $value = $value.Substring(1, $value.Length - 2)
        }
        if ($name) {
            Set-Item -Path "Env:$name" -Value $value
        }
    }
    Write-Host "  Loaded .env configuration" -ForegroundColor DarkGreen
}

# GreekΦωνή — Start Script (Windows PowerShell)
# Run from: C:\Users\anton\GreekApp\

Write-Host ""
Write-Host "  GreekFwni — Pronunciation Coach" -ForegroundColor Yellow
Write-Host "  ================================" -ForegroundColor DarkYellow
Write-Host ""

# Optional DirectML Whisper sidecar. It runs on AMD/NVIDIA/Intel GPUs through
# onnxruntime-directml and the backend falls back to CPU turbo if it is not up.
$whisperProcess = $null
if ($UseDirectMLWhisper) {
    $whisperDir = Join-Path $PSScriptRoot "tools\whisper-dml"
    $whisperRun = Join-Path $whisperDir "run.ps1"
    if (Test-Path $whisperRun) {
        Write-Host "[0/2] Starting DirectML Whisper server..." -ForegroundColor Cyan
        $env:WHISPER_SERVER_URL = "http://127.0.0.1:8011"
        $whisperProcess = Start-Process powershell -ArgumentList "-ExecutionPolicy", "Bypass", "-File", $whisperRun `
            -WorkingDirectory $whisperDir -PassThru -WindowStyle Hidden
        Write-Host "  Whisper DirectML: http://127.0.0.1:8011" -ForegroundColor Green
    } else {
        Write-Host "  DirectML Whisper runner not found; CPU Whisper fallback will be used." -ForegroundColor Yellow
    }
}

# ── Backend ──────────────────────────────────────
Write-Host "[1/2] Starting FastAPI backend..." -ForegroundColor Cyan

$backendDir = Join-Path $PSScriptRoot "backend"
$venvPath   = Join-Path $backendDir "venv"
$activatePs1 = Join-Path $venvPath "Scripts\Activate.ps1"

if (-not (Test-Path $activatePs1)) {
    Write-Host "  Creating Python virtual environment..." -ForegroundColor DarkCyan
    python -m venv $venvPath
    & $activatePs1
    Write-Host "  Installing backend dependencies..." -ForegroundColor DarkCyan
    pip install -r (Join-Path $backendDir "requirements.txt") --quiet
} else {
    & $activatePs1
}

$backendProcess = Start-Process python -ArgumentList "-m", "uvicorn", "main:app", "--host", "127.0.0.1", "--port", "8000", "--reload" `
    -WorkingDirectory $backendDir -PassThru -WindowStyle Hidden

Write-Host "  Backend: http://127.0.0.1:8000" -ForegroundColor Green
Write-Host "  API docs: http://localhost:8000/docs" -ForegroundColor DarkGreen

# ── Frontend ─────────────────────────────────────
Write-Host ""
Write-Host "[2/2] Starting React frontend..." -ForegroundColor Cyan

$frontendDir = Join-Path $PSScriptRoot "frontend"

if (-not (Test-Path (Join-Path $frontendDir "node_modules"))) {
    Write-Host "  Installing frontend dependencies (npm install)..." -ForegroundColor DarkCyan
    Push-Location $frontendDir
    npm install
    Pop-Location
}

$frontendProcess = Start-Process npm -ArgumentList "run", "dev" `
    -WorkingDirectory $frontendDir -PassThru -WindowStyle Hidden

Write-Host "  Frontend: http://localhost:5173" -ForegroundColor Green

# ── Open browser ─────────────────────────────────
Start-Sleep 3
Start-Process "http://localhost:5173"

Write-Host ""
Write-Host "  GreekFwni is running!" -ForegroundColor Yellow
Write-Host ""
Write-Host "  Prerequisites checklist:" -ForegroundColor White
Write-Host "    [?] AI provider: set LLM_PROVIDER=deepseek + DEEPSEEK_API_KEY in .env, or run LM Studio on :1234" -ForegroundColor Gray
Write-Host "    [?] eSpeak-NG installed (download from github.com/espeak-ng/espeak-ng/releases)" -ForegroundColor Gray
Write-Host "    [?] ffmpeg in PATH (for audio conversion)" -ForegroundColor Gray
Write-Host "    [?] Piper installed + el_GR-rapunzelina-low.onnx.json next to the ONNX model for Greek voice" -ForegroundColor Gray
Write-Host ""
Write-Host "  Press Ctrl+C to stop." -ForegroundColor DarkGray

try {
    if ($whisperProcess) {
        Wait-Process $backendProcess.Id, $frontendProcess.Id, $whisperProcess.Id
    } else {
        Wait-Process $backendProcess.Id, $frontendProcess.Id
    }
} catch {
    Stop-Process $backendProcess.Id -ErrorAction SilentlyContinue
    Stop-Process $frontendProcess.Id -ErrorAction SilentlyContinue
    if ($whisperProcess) { Stop-Process $whisperProcess.Id -ErrorAction SilentlyContinue }
}
