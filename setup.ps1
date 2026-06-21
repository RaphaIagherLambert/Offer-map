# Bootstrap offer-map on Windows
Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

Set-Location $PSScriptRoot

Write-Host "Creating virtual environment..."
python -m venv .venv

Write-Host "Installing dependencies..."
& .\.venv\Scripts\pip.exe install -e .

if (-not (Test-Path .env)) {
    Copy-Item .env.example .env
    Write-Host "Created .env from .env.example (demo mode)."
}

Write-Host "Initializing database..."
& .\.venv\Scripts\python.exe -m offer_map.cli init

Write-Host "Running first scan..."
& .\.venv\Scripts\python.exe -m offer_map.cli scan

Write-Host ""
Write-Host "Done! Try:"
Write-Host "  .\.venv\Scripts\activate"
Write-Host "  python -m offer_map.cli offers-list --product-id 1 --user-id 1"
Write-Host "  uvicorn offer_map.api:app --reload"
