@echo off
setlocal
cd /d "%~dp0"

echo === offer-map standalone ===
echo.

where npm.cmd >nul 2>&1
if errorlevel 1 (
    echo ERROR: Node.js/npm not found. Install from https://nodejs.org
    exit /b 1
)

where python >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found.
    exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
    echo Creating Python virtual environment...
    python -m venv .venv
    call .venv\Scripts\pip.exe install -e .
)

if not exist "preview-web\node_modules" (
    echo Installing frontend dependencies...
    cd preview-web
    call npm.cmd install
    cd ..
)

echo Building web interface...
cd preview-web
call npm.cmd run build
if errorlevel 1 exit /b 1
cd ..

if not exist ".env" (
    copy .env.example .env >nul
    echo Created .env from .env.example
)

echo.
echo Starting server on http://0.0.0.0:8080
echo.
echo   On this PC:     http://localhost:8080
echo   On your phone:  http://YOUR-PC-IP:8080
echo.
echo Press Ctrl+C to stop.
echo.

call .venv\Scripts\python.exe -m offer_map.serve
