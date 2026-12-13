import os
import shutil
import subprocess
import time

from .config import WALLPAPERS_DIR, load_config, save_config


def set_wallpaper(path):
    if not os.path.exists(path):
        print("File not found:", path)
        return 1
    os.makedirs(WALLPAPERS_DIR, exist_ok=True)
    dest = os.path.join(WALLPAPERS_DIR, os.path.basename(path))
    if os.path.abspath(path) != os.path.abspath(dest):
        shutil.copy2(path, dest)
    # kill existing
    subprocess.run(["pkill", "-f", "mpv.*wallpaper"], stderr=subprocess.DEVNULL)
    time.sleep(0.5)
    cfg = load_config()
    cfg["wallpaper"] = dest
    save_config(cfg)
    # launch mpv as wallpaper on root window
    try:
        root = subprocess.run(["xdotool", "getrootwindow"], capture_output=True, text=True).stdout.strip()
    except FileNotFoundError:
        root = None
    cmd = ["mpv", dest, "--background=1", "--loop-file=inf", "--no-audio",
           "--no-input-cursor", "--no-osc", "--no-osd-bar", "--no-border",
           "--force-window=immediate"]
    if root:
        cmd.insert(1, f"--wid=0x{root}")
    subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print("Wallpaper set:", dest)
    return 0


def stop_wallpaper():
    subprocess.run(["pkill", "-f", "mpv.*wallpaper"], stderr=subprocess.DEVNULL)
    subprocess.run(["pkill", "-f", "xwinwrap"], stderr=subprocess.DEVNULL)
    cfg = load_config()
    cfg["wallpaper"] = None
    save_config(cfg)
    print("Wallpaper stopped.")
    return 0
