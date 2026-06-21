@echo off
setlocal
cd /d "%~dp0"

echo ============================================
echo  offer-map - Git diagnostic
echo ============================================
echo.

echo --- 1. Git identity ---
git config user.name
git config user.email
echo.

echo --- 2. Branch and commits ---
git branch -v
git log --oneline -5 2>&1
echo.

echo --- 3. Is render.yaml in the last commit? ---
git ls-files render.yaml Dockerfile
echo.

echo --- 4. Uncommitted changes? ---
git status
echo.

echo --- 5. Remote connection ---
git remote -v
git ls-remote origin main 2>&1
echo.

echo --- 6. Compare local vs GitHub ---
git fetch origin 2>&1
git status -sb
echo.

echo --- 7. Conflict check ---
if exist ".git\rebase-merge" (
    echo REBASE IN PROGRESS - you have a conflict to fix
    type .git\rebase-merge\git-rebase-todo 2>nul
) else if exist ".git\MERGE_HEAD" (
    echo MERGE IN PROGRESS - you have a conflict to fix
) else (
    echo No rebase or merge in progress - no active conflict
)
echo.

echo --- 8. Files only on your PC not on GitHub? ---
git diff --name-only origin/main 2>&1
echo.

echo ============================================
echo  Done. Copy this output if you need help.
echo ============================================
pause
