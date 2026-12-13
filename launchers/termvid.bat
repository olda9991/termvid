@echo off
REM termvid Windows launcher (uses WSL)
wsl bash -lc "termvid %*"
if %errorlevel% neq 0 (
    wsl python3 -m termvid.cli %*
)