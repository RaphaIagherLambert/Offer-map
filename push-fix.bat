@echo off
setlocal
cd /d "%~dp0"

echo.
echo ============================================
echo   PUSH offer-map to GitHub
echo ============================================
echo.

git config user.name >nul 2>&1
if errorlevel 1 (
    echo ERROR: Set your name first:
    echo   git config user.name "Your Name"
    echo   git config user.email "your@email.com"
    pause
    exit /b 1
)

echo [1/4] Adding all files...
git add .
git status -sb
echo.

echo [2/4] Committing...
git commit -m "Add Render blueprint and cloud deploy config" 2>nul
if errorlevel 1 (
    echo   ^(nothing new to commit - OK^)
) else (
    echo   Commit created.
)
echo.

echo [3/4] Checking render.yaml is in the commit...
git ls-files render.yaml | findstr render.yaml >nul
if errorlevel 1 (
    echo ERROR: render.yaml is NOT tracked. Check the file exists in this folder.
    pause
    exit /b 1
) else (
    echo   OK - render.yaml is in git.
)
echo.

echo [4/4] Pushing to GitHub...
git branch -M main
git push -u origin main
if errorlevel 1 (
    echo.
    echo Push failed. Trying to merge with GitHub...
    git pull origin main --rebase --allow-unrelated-histories
    if errorlevel 1 (
        echo.
        echo === POSSIBLE README CONFLICT ===
        echo Run: git status
        echo If README.md is listed as "both added", run:
        echo   git checkout --ours README.md
        echo   git add README.md
        echo   git rebase --continue
        echo   git push -u origin main
        pause
        exit /b 1
    )
    git push -u origin main
)

echo.
echo ============================================
echo   SUCCESS
echo   Check: https://github.com/RaphaIagherLambert/Offer-map/blob/main/render.yaml
echo ============================================
pause
