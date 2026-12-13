import json
import os

APP_DIR = os.path.expanduser("~/.config/termvid")
THEMES_DIR = os.path.join(APP_DIR, "themes")
WALLPAPERS_DIR = os.path.join(APP_DIR, "wallpapers")
CONFIG_FILE = os.path.join(APP_DIR, "config.json")


def ensure_dirs():
    for d in (APP_DIR, THEMES_DIR, WALLPAPERS_DIR):
        os.makedirs(d, exist_ok=True)


def default_config():
    return {
        "theme": "default",
        "play_mode": "tct",
        "loop": False,
        "wallpaper": None,
    }


def load_config():
    ensure_dirs()
    if not os.path.exists(CONFIG_FILE):
        cfg = default_config()
        save_config(cfg)
        return cfg
    try:
        with open(CONFIG_FILE) as f:
            return json.load(f)
    except Exception:
        return default_config()


def save_config(cfg):
    ensure_dirs()
    with open(CONFIG_FILE, "w") as f:
        json.dump(cfg, f, indent=2)
