# offer-map standalone — family & friends testing (no registration)
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

Write-Host "=== offer-map standalone ===" -ForegroundColor Cyan
Write-Host ""

if (-not (Get-Command npm.cmd -ErrorAction SilentlyContinue)) {
    Write-Error "Node.js/npm not found. Install from https://nodejs.org"
}
if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    Write-Error "Python not found."
}

if (-not (Test-Path ".venv\Scripts\python.exe")) {
    Write-Host "Creating Python virtual environment..."
    python -m venv .venv
    & .\.venv\Scripts\pip.exe install -e .
}

if (-not (Test-Path "preview-web\node_modules")) {
    Write-Host "Installing frontend dependencies..."
    Push-Location preview-web
    npm.cmd install
    Pop-Location
}

Write-Host "Building web interface..."
Push-Location preview-web
npm.cmd run build
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
Pop-Location

if (-not (Test-Path ".env")) {
    Copy-Item .env.example .env
    Write-Host "Created .env from .env.example"
}

Write-Host ""
Write-Host "Starting server on http://0.0.0.0:8080" -ForegroundColor Green
Write-Host ""
Write-Host "  On this PC:     http://localhost:8080"
Write-Host "  On your phone:  http://YOUR-PC-IP:8080"
Write-Host ""
Write-Host "Press Ctrl+C to stop."
Write-Host ""

& .\.venv\Scripts\python.exe -m offer_map.serve
