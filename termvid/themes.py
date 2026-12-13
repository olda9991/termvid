import json
import os
import shutil

from .config import THEMES_DIR, ensure_dirs


def theme_path(name):
    return os.path.join(THEMES_DIR, name + ".json")


def list_themes():
    ensure_dirs()
    out = []
    for fn in sorted(os.listdir(THEMES_DIR)):
        if fn.endswith(".json"):
            out.append(fn[:-5])
    return out


def load_theme(name):
    p = theme_path(name)
    if not os.path.exists(p):
        return None
    with open(p) as f:
        return json.load(f)


def save_theme(name, data):
    ensure_dirs()
    data = dict(data)
    data["name"] = name
    with open(theme_path(name), "w") as f:
        json.dump(data, f, indent=2)


def delete_theme(name):
    p = theme_path(name)
    if os.path.exists(p):
        os.remove(p)
        return True
    return False


def default_theme():
    return {
        "name": "default",
        "colors": {
            "fg": "#e6e6e6",
            "bg": "#1e1e1e",
            "accent": "#5fd7ff",
            "border": "#555555",
            "success": "#5fff87",
            "error": "#ff5f5f",
        },
        "play_mode": "tct",
    }


def ensure_default():
    ensure_dirs()
    if not os.path.exists(theme_path("default")):
        save_theme("default", default_theme())


def create_theme_interactive(name):
    ensure_dirs()
    print("Create theme:", name)
    print("Press Enter to keep the default value.")
    base = default_theme()
    colors = dict(base["colors"])
    for key in ("fg", "bg", "accent", "border", "success", "error"):
        val = input(f"  {key} color (hex, default {colors[key]}): ").strip()
        if val:
            colors[key] = val
    mode = input(f"  play mode tct/caca (default {base['play_mode']}): ").strip()
    if not mode:
        mode = base["play_mode"]
    data = {"name": name, "colors": colors, "play_mode": mode}
    save_theme(name, data)
    return data


def colorize(text, hexcolor, enabled=True):
    if not enabled:
        return text
    hexcolor = hexcolor.lstrip("#")
    if len(hexcolor) != 6:
        return text
    r = int(hexcolor[0:2], 16)
    g = int(hexcolor[2:4], 16)
    b = int(hexcolor[4:6], 16)
    return f"\033[38;2;{r};{g};{b}m{text}\033[0m"


def banner(theme_name="default"):
    t = load_theme(theme_name) or default_theme()
    c = t["colors"]
    lines = [
        colorize("  termvid  ", c["accent"]),
        colorize("  watch videos in your terminal  ", c["fg"]),
    ]
    return "\n".join(lines)
