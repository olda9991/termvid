import os
import shutil
import subprocess
import sys

from .config import load_config
from .themes import load_theme


def find_mpv():
    return shutil.which("mpv")


def play(source, mode=None, loop=None, theme_name=None):
    mpv = find_mpv()
    if not mpv:
        print("mpv is not installed. Install mpv first.")
        return 1

    cfg = load_config()
    if theme_name is None:
        theme_name = cfg.get("theme", "default")
    theme = load_theme(theme_name) or {}
    if mode is None:
        mode = theme.get("play_mode", cfg.get("play_mode", "tct"))
    if loop is None:
        loop = cfg.get("loop", False)

    vo = "tct" if mode == "tct" else "caca"
    cmd = [mpv, f"--vo={vo}", "--no-audio"]
    if loop:
        cmd.append("--loop-file=inf")
    cmd.append(source)

    print(f"Playing: {source}")
    print(f"Mode: {vo}   (q = quit)")
    try:
        subprocess.run(cmd)
    except KeyboardInterrupt:
        pass
    return 0
