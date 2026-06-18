$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$python = Join-Path $root "env\Scripts\python.exe"

if (-not (Test-Path $python)) {
    Write-Host "Creating Python 3.12 environment for DirectML Whisper..." -ForegroundColor Cyan
    py -3.12 -m venv (Join-Path $root "env")
    & $python -m pip install --upgrade pip
    & $python -m pip install "optimum[onnxruntime]" fastapi uvicorn soundfile python-multipart
    # optimum[onnxruntime] installs the CPU runtime. Put DirectML back on top so
    # `onnxruntime.get_available_providers()` exposes DmlExecutionProvider.
    & $python -m pip install --force-reinstall onnxruntime-directml
}

$env:WHISPER_DML_MODEL = if ($env:WHISPER_DML_MODEL) { $env:WHISPER_DML_MODEL } else { "onnx-community/whisper-large-v3-turbo" }
$env:WHISPER_DML_PROVIDER = if ($env:WHISPER_DML_PROVIDER) { $env:WHISPER_DML_PROVIDER } else { "DmlExecutionProvider" }

Write-Host "Starting DirectML Whisper server on http://127.0.0.1:8011" -ForegroundColor Green
Write-Host "Backend opt-in: set WHISPER_SERVER_URL=http://127.0.0.1:8011 before starting FastAPI." -ForegroundColor DarkGray

& $python -m uvicorn server:app --host 127.0.0.1 --port 8011 --app-dir $root
