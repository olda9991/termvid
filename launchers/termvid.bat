@echo off
REM termvid Windows launcher (uses WSL)
wsl bash -c "cd /mnt/c/termvid 2>/dev/null; termvid %*"
if %errorlevel% neq 0 (
    wsl python3 -m termvid.cli %*
)
