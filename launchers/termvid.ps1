# termvid Windows launcher (uses WSL)
param([Parameter(ValueFromRemainingArguments=$true)]$Args)
$cmd = "termvid " + ($Args -join " ")
wsl bash -lc $cmd
if ($LASTEXITCODE -ne 0) {
    wsl python3 -c "import sys; from termvid.cli import main; main()" $Args
}