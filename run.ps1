# Run Smart Vocabulary Trainer
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $ScriptDir

Write-Host "===================================================" -ForegroundColor Cyan
Write-Host "  Starting Smart Vocabulary Trainer (Streamlit)..." -ForegroundColor Green
Write-Host "===================================================" -ForegroundColor Cyan

$StreamlitExe = Join-Path $ScriptDir ".venv\Scripts\streamlit.exe"

if (Test-Path $StreamlitExe) {
    Start-Process "http://localhost:8501"
    & $StreamlitExe run app.py
} else {
    Write-Host "Virtual environment not found. Setting up environment..." -ForegroundColor Yellow
    python -m venv .venv
    & ".venv\Scripts\pip.exe" install -r requirements.txt
    Start-Process "http://localhost:8501"
    & ".venv\Scripts\streamlit.exe" run app.py
}
