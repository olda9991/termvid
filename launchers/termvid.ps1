# termvid Windows launcher (uses WSL)
param([Parameter(ValueFromRemainingArguments=$true)]$Args)
wsl bash -lc "termvid $Args"
if ($LASTEXITCODE -ne 0) {
    wsl python3 -c "import sys; sys.path.insert(0,'/mnt/c/termvid'); from termvid.cli import main; main()" $Args
}
