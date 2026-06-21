@echo off
setlocal EnableDelayedExpansion
cd /d "%~dp0"

set LOG=push-deploy-log.txt
echo === offer-map: push to GitHub === > %LOG%
echo. >> %LOG%

echo Fixing remote URL...
git remote set-url origin https://github.com/RaphaIagherLambert/Offer-map.git >> %LOG% 2>&1
git remote -v >> %LOG% 2>&1
echo. >> %LOG%

echo Adding files...
git add . >> %LOG% 2>&1
git status >> %LOG% 2>&1
echo. >> %LOG%

echo Committing...
git commit -m "Add Render blueprint and cloud deploy config" >> %LOG% 2>&1
if errorlevel 1 (
    echo Nothing new to commit or commit failed - continuing... >> %LOG%
)

git branch -M main >> %LOG% 2>&1

echo Pulling remote changes if any...
git pull origin main --rebase >> %LOG% 2>&1
if errorlevel 1 (
    echo Rebase had conflicts - check %LOG% >> %LOG%
)

echo Pushing to GitHub...
git push -u origin main >> %LOG% 2>&1
echo PUSH_EXIT:!ERRORLEVEL! >> %LOG%

echo. >> %LOG%
echo === DONE === >> %LOG%
type %LOG%

if !ERRORLEVEL! EQU 0 (
    echo.
    echo Success! Now retry Render Blueprint:
    echo https://dashboard.render.com
) else (
    echo.
    echo If push failed, open %LOG% and share the error.
)

pause
