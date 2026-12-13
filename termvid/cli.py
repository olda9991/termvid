import argparse
import json
import os
import sys

from . import __version__
from .config import load_config, save_config, ensure_dirs, THEMES_DIR
from .themes import (ensure_default, list_themes, load_theme, save_theme,
                     default_theme, create_theme_interactive, colorize, banner,
                     delete_theme)
from .player import play
from .wallpaper import set_wallpaper, stop_wallpaper


def main(argv=None):
    parser = argparse.ArgumentParser(prog="termvid", description="Watch videos in your terminal. Theme your stuff. Set wallpapers.")
    parser.add_argument("--version", action="version", version=__version__)
    sub = parser.add_subparsers(dest="cmd")

    p = sub.add_parser("play", help="Play a video in the terminal")
    p.add_argument("source", help="File path or URL")
    p.add_argument("--mode", choices=["tct", "caca"], help="Render mode")
    p.add_argument("--loop", action="store_true", help="Loop the video")
    p.add_argument("--theme", help="Theme name to use")

    t = sub.add_parser("theme", help="Manage themes")
    ts = t.add_subparsers(dest="theme_cmd")
    tc = ts.add_parser("create", help="Create a new theme")
    tc.add_argument("name")
    ts.add_parser("list", help="List themes")
    ta = ts.add_parser("apply", help="Apply a theme")
    ta.add_argument("name")
    tsh = ts.add_parser("show", help="Show a theme")
    tsh.add_argument("name")
    td = ts.add_parser("delete", help="Delete a theme")
    td.add_argument("name")

    w = sub.add_parser("wallpaper", help="Manage wallpapers")
    ws = w.add_subparsers(dest="wall_cmd")
    wset = ws.add_parser("set", help="Set a wallpaper")
    wset.add_argument("path")
    ws.add_parser("stop", help="Stop wallpaper")
    ws.add_parser("show", help="Show current wallpaper")

    c = sub.add_parser("config", help="Show/edit config")
    c.add_argument("--set-theme", help="Set default theme")
    c.add_argument("--set-mode", choices=["tct", "caca"], help="Set default play mode")
    c.add_argument("--set-loop", choices=["on", "off"], help="Set default loop")

    args = parser.parse_args(argv)
    ensure_dirs()
    ensure_default()

    if args.cmd is None:
        print(banner())
        print()
        print("Commands: play, theme, wallpaper, config")
        print("Run 'termvid <command> --help' for details.")
        return 0

    if args.cmd == "play":
        return play(args.source, mode=args.mode, loop=args.loop, theme_name=args.theme)

    if args.cmd == "theme":
        if args.theme_cmd == "create":
            create_theme_interactive(args.name)
            print("Theme created:", args.name)
            return 0
        if args.theme_cmd == "list":
            for n in list_themes():
                print(n)
            return 0
        if args.theme_cmd == "apply":
            t = load_theme(args.name)
            if t is None:
                print("Theme not found:", args.name)
                return 1
            cfg = load_config()
            cfg["theme"] = args.name
            cfg["play_mode"] = t.get("play_mode", cfg.get("play_mode", "tct"))
            save_config(cfg)
            print("Applied theme:", args.name)
            return 0
        if args.theme_cmd == "show":
            t = load_theme(args.name)
            if t is None:
                print("Theme not found:", args.name)
                return 1
            print(json.dumps(t, indent=2))
            return 0
        if args.theme_cmd == "delete":
            if delete_theme(args.name):
                print("Deleted:", args.name)
                return 0
            print("Not found:", args.name)
            return 1
        print("Use: theme create|list|apply|show|delete")
        return 0

    if args.cmd == "wallpaper":
        if args.wall_cmd == "set":
            return set_wallpaper(args.path)
        if args.wall_cmd == "stop":
            return stop_wallpaper()
        if args.wall_cmd == "show":
            cfg = load_config()
            print("Current wallpaper:", cfg.get("wallpaper"))
            return 0
        print("Use: wallpaper set|stop|show")
        return 0

    if args.cmd == "config":
        cfg = load_config()
        if args.set_theme:
            cfg["theme"] = args.set_theme
        if args.set_mode:
            cfg["play_mode"] = args.set_mode
        if args.set_loop is not None:
            cfg["loop"] = (args.set_loop == "on")
        save_config(cfg)
        print(json.dumps(cfg, indent=2))
        return 0

    return 0


if __name__ == "__main__":
    sys.exit(main())
