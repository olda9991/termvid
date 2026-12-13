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
from .auth import (load_client, save_client, is_logged_in, account_info,
                   build_auth_url, exchange_code, clear_token,
                   browser_cookie_paths, browser_cookie_profiles, import_firefox_cookies,
                   import_cookies_file, cookies_path)
from .youtube import (channel_info, post_comment, upload_video, list_my_videos,
                      search_videos)
from .gifmaker import make_gif
from .ytdown import download, gif_to_mp4, have_ytdlp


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

    sub.add_parser("ui", help="Launch the interactive TUI")

    a = sub.add_parser("account", help="Account login/cookies")
    as_ = a.add_subparsers(dest="account_cmd")
    al = as_.add_parser("login", help="Login with Google (prints URL)")
    al.add_argument("--client-id", help="Google OAuth client id")
    al.add_argument("--client-secret", help="Google OAuth client secret")
    as_.add_parser("status", help="Show account status")
    as_.add_parser("logout", help="Log out")
    ai = as_.add_parser("import-cookies", help="Import browser cookies")
    ai.add_argument("--file", help="cookies.txt path")
    ai.add_argument("--browser", help="Browser name to import (e.g. opera, edge)")
    ac = as_.add_parser("submit-code", help="Submit OAuth code")
    ac.add_argument("code")

    cm = sub.add_parser("comment", help="Post a comment on a YouTube video")
    cm.add_argument("video_id")
    cm.add_argument("text")

    up = sub.add_parser("upload", help="Upload a video to YouTube")
    up.add_argument("file")
    up.add_argument("--title", default="termvid upload")
    up.add_argument("--description", default="")
    up.add_argument("--privacy", choices=["private", "unlisted", "public"], default="private")

    g = sub.add_parser("gif", help="Make a GIF from a video")
    g.add_argument("source")
    g.add_argument("-o", "--output", default="out.gif")
    g.add_argument("--start", type=float, default=0.0)
    g.add_argument("--duration", type=float, default=5.0)
    g.add_argument("--fps", type=int, default=15)
    g.add_argument("--width", type=int, default=480)

    d = sub.add_parser("download", help="Download a video with yt-dlp")
    d.add_argument("url")
    d.add_argument("-o", "--output", default=".")

    args = parser.parse_args(argv)
    ensure_dirs()
    ensure_default()

    if args.cmd is None:
        if sys.stdin.isatty():
            from .tui import run
            return run() or 0
        print(banner())
        print()
        print("Commands: play, theme, wallpaper, config, ui, account, comment, upload, gif")
        print("Run 'termvid <command> --help' for details.")
        return 0

    if args.cmd == "ui":
        from .tui import run
        return run() or 0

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

    if args.cmd == "account":
        if args.account_cmd == "login":
            if args.client_id and args.client_secret:
                save_client(args.client_id, args.client_secret)
            client = load_client()
            if not client:
                print("Provide --client-id and --client-secret")
                return 1
            print("Open this URL in your browser:")
            print(build_auth_url(client["client_id"]))
            print("Then run: termvid account submit-code <code>")
            return 0
        if args.account_cmd == "submit-code":
            client = load_client()
            if not client:
                print("No client credentials saved.")
                return 1
            try:
                from .auth import save_token
                tok = exchange_code(client["client_id"], client["client_secret"], args.code)
                save_token(tok)
                print("Login successful.")
                info = account_info()
                if info:
                    print(json.dumps(info, indent=2))
                return 0
            except Exception as e:
                print("Login failed:", e)
                return 1
        if args.account_cmd == "status":
            print("logged in" if is_logged_in() else "not logged in")
            info = account_info()
            if info:
                print(json.dumps(info, indent=2))
            # cookies
            profiles = browser_cookie_profiles()
            print("browser cookie profiles:")
            for p in profiles:
                print("  ", p["label"], "->", p["path"])
            cp = cookies_path()
            print("cookies file:", cp)
            return 0
        if args.account_cmd == "logout":
            clear_token()
            print("Logged out.")
            return 0
        if args.account_cmd == "import-cookies":
            if args.file:
                n = import_cookies_file(args.file)
                print("imported bytes:", n)
                return 0
            from .auth import import_browser_profile
            profiles = browser_cookie_profiles()
            if not profiles:
                print("No supported browser cookie store found.")
                return 1
            if getattr(args, "browser", None):
                q = args.browser.lower()
                profs = [p for p in profiles if q in p["key"].lower() or q in p["browser"].lower() or q in p["label"].lower()]
                if not profs:
                    print("No matching browser profile found.")
                    return 1
                prof = profs[0]
            else:
                prof = next((p for p in profiles if p["key"] == "firefox"), profiles[0])
            n = import_browser_profile(prof)
            print(f"imported {n} cookies from {prof['label']}")
            return 0 if n > 0 else 1
        print("Use: account login|status|logout|import-cookies|submit-code")
        return 0

    if args.cmd == "comment":
        ok, res = post_comment(args.video_id, args.text)
        print("posted" if ok else res)
        return 0 if ok else 1

    if args.cmd == "upload":
        ok, res = upload_video(args.file, args.title, args.description, args.privacy)
        print("uploaded:", res.get("id") if isinstance(res, dict) else res) if ok else print("failed:", res)
        return 0 if ok else 1

    if args.cmd == "gif":
        ok, res = make_gif(args.source, args.output, args.start, args.duration, args.fps, args.width)
        print("made:", res) if ok else print("failed:", res)
        return 0 if ok else 1

    if args.cmd == "download":
        ok, res = download(args.url, args.output)
        print("downloaded to:", res) if ok else print("failed:", res)
        return 0 if ok else 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
