"""Interactive terminal UI for termvid (Textual).

Launch with ``termvid`` (no args) or ``termvid ui``.
"""
import os
import sys

from textual.app import App, ComposeResult
from textual.containers import Container, Horizontal, Vertical, ScrollableContainer
from textual.widgets import (
    Header, Footer, Static, Button, Input, Select, Checkbox, Label,
    ListView, ListItem, RichLog, TabbedContent, TabPane, DataTable,
    DirectoryTree,
)
from textual import on

from .config import load_config, save_config, ensure_dirs, THEMES_DIR, APP_DIR
from .themes import (list_themes, load_theme, save_theme, default_theme,
                     create_theme_interactive, colorize)
from .player import play, find_mpv
from .wallpaper import set_wallpaper, stop_wallpaper
from .auth import (load_client, save_client, load_token, clear_token,
                   is_logged_in, account_info, build_auth_url, exchange_code,
                   browser_cookie_profiles, import_browser_profile,
                   import_cookies_file, cookies_path)
from .youtube import (channel_info, post_comment, upload_video, list_my_videos,
                      search_videos)
from .gifmaker import make_gif
from .ytdown import download, gif_to_mp4

MEDIA_EXTS = {".mp4", ".mkv", ".webm", ".avi", ".mov", ".gif", ".mpg", ".mpeg",
              ".flv", ".wmv", ".m4v", ".png", ".jpg", ".jpeg", ".webp", ".bmp"}


class MediaTree(DirectoryTree):
    """Directory tree that only shows folders and media files."""
    def filter_paths(self, paths):
        out = []
        for p in paths:
            if p.is_dir() or p.suffix.lower() in MEDIA_EXTS:
                out.append(p)
        return out


class TermvidApp(App):
    CSS = """
    Screen { background: #1e1e1e; }
    #sidebar { width: 22; border-right: solid #555555; padding: 1; }
    .title { color: #5fd7ff; text-style: bold; margin-bottom: 1; }
    Button { margin: 0 0 1 0; }
    Input { margin-bottom: 1; }
    RichLog { height: 12; border: solid #555555; }
    TabbedContent { height: 1fr; }
    """

    BINDINGS = [
        ("q", "quit", "Quit"),
        ("d", "toggle_dark", "Dark"),
    ]

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        with TabbedContent(initial="play"):
            with TabPane("Play", id="play"):
                yield self._play_pane()
            with TabPane("Themes", id="themes"):
                yield self._themes_pane()
            with TabPane("Wallpaper", id="wallpaper"):
                yield self._wallpaper_pane()
            with TabPane("Account", id="account"):
                yield self._account_pane()
            with TabPane("YouTube", id="youtube"):
                yield self._youtube_pane()
            with TabPane("GIF", id="gif"):
                yield self._gif_pane()
            with TabPane("Settings", id="settings"):
                yield self._settings_pane()
            with TabPane("Help", id="help"):
                yield self._help_pane()
        yield Footer()

    # ---- panes ----
    def _play_pane(self):
        return Container(
            Static("Play a video in the terminal", classes="title"),
            Input(placeholder="file path or URL", id="play_src"),
            MediaTree(os.path.expanduser("~"), id="play_tree"),
            Select([("tct (truecolor blocks)", "tct"), ("caca (ASCII)", "caca")],
                   value="tct", id="play_mode"),
            Checkbox("Loop", id="play_loop"),
            Button("Play", id="play_btn", variant="primary"),
            RichLog(id="play_log", markup=True),
        )

    def _themes_pane(self):
        return Container(
            Static("Themes", classes="title"),
            Static("Existing themes:"),
            ListView(id="theme_list"),
            Input(placeholder="new theme name", id="theme_name"),
            Button("Create theme", id="theme_create"),
            Input(placeholder="theme to apply", id="theme_apply_name"),
            Button("Apply theme", id="theme_apply"),
            Input(placeholder="theme to delete", id="theme_del_name"),
            Button("Delete theme", id="theme_delete"),
            RichLog(id="theme_log", markup=True),
        )

    def _wallpaper_pane(self):
        return Container(
            Static("Wallpaper", classes="title"),
            Input(placeholder="image/video path", id="wp_path"),
            MediaTree(os.path.expanduser("~"), id="wp_tree"),
            Button("Set wallpaper", id="wp_set"),
            Button("Stop wallpaper", id="wp_stop"),
            Static(id="wp_status"),
        )

    def _account_pane(self):
        return Container(
            Static("Account", classes="title"),
            Static("Login with Google or import browser cookies.", id="acc_status"),
            Static("Client ID:", classes="title"),
            Input(placeholder="Google OAuth client id", id="client_id"),
            Static("Client secret:"),
            Input(placeholder="Google OAuth client secret", id="client_secret", password=True),
            Button("Save client", id="save_client"),
            Button("Login with Google", id="login_google"),
            Static("Paste authorization code:"),
            Input(placeholder="code from browser", id="auth_code"),
            Button("Submit code", id="submit_code"),
            Static("Browser cookies:"),
            Select([], prompt="Select browser profile", id="browser_select"),
            Button("Import selected browser cookies", id="import_browser"),
            Static("Or import a cookies.txt file:"),
            Input(placeholder="path to cookies.txt", id="cookies_file_path"),
            Button("Import cookies.txt", id="import_cookies_file"),
            Button("Show account", id="show_account"),
            Button("Logout", id="logout"),
            RichLog(id="acc_log", markup=True),
        )

    def _youtube_pane(self):
        return Container(
            Static("YouTube", classes="title"),
            Button("Channel info", id="yt_channel"),
            Button("My uploads", id="yt_uploads"),
            Static("Comment on video:"),
            Input(placeholder="video id", id="yt_vid"),
            Input(placeholder="comment text", id="yt_comment"),
            Button("Post comment", id="yt_post_comment"),
            Static("Upload video:"),
            Input(placeholder="file path", id="yt_up_file"),
            MediaTree(os.path.expanduser("~"), id="yt_up_tree"),
            Input(placeholder="title", id="yt_up_title"),
            Input(placeholder="description", id="yt_up_desc"),
            Select([("private", "private"), ("unlisted", "unlisted"), ("public", "public")],
                   value="private", id="yt_up_privacy"),
            Button("Upload", id="yt_upload"),
            Static("Search:"),
            Input(placeholder="query", id="yt_search_q"),
            Button("Search", id="yt_search"),
            Static("Download (yt-dlp):"),
            Input(placeholder="video url", id="yt_dl_url"),
            Input(placeholder="output dir", id="yt_dl_out"),
            Button("Download", id="yt_download"),
            Static("GIF -> MP4 (for upload):"),
            Input(placeholder="gif path", id="gif2mp4_src"),
            Input(placeholder="mp4 output", id="gif2mp4_out"),
            Button("Convert", id="gif2mp4_btn"),
            RichLog(id="yt_log", markup=True),
        )

    def _gif_pane(self):
        return Container(
            Static("Make a GIF", classes="title"),
            Input(placeholder="source video", id="gif_src"),
            MediaTree(os.path.expanduser("~"), id="gif_tree"),
            Input(placeholder="output gif path", id="gif_out"),
            Input(placeholder="start seconds (0)", id="gif_start"),
            Input(placeholder="duration seconds (5)", id="gif_dur"),
            Input(placeholder="fps (15)", id="gif_fps"),
            Input(placeholder="width (480)", id="gif_w"),
            Button("Make GIF", id="gif_make"),
            RichLog(id="gif_log", markup=True),
        )

    def _settings_pane(self):
        return Container(
            Static("Settings", classes="title"),
            RichLog(id="cfg_log", markup=True),
            Button("Reload config", id="cfg_reload"),
        )

    def _help_pane(self):
        return Container(
            Static("Help", classes="title"),
            Static("Keys: q quit. Tabs switch sections. Play uses mpv terminal renderers."),
            Static("Account: create a Google Cloud OAuth client (Desktop app), paste id/secret, login."),
            Static("Copy browser cookies: Firefox supported; Chrome cookies are encrypted."),
        )

    def on_mount(self):
        ensure_dirs()
        self._refresh_themes()
        self._refresh_config()
        self._refresh_account()
        self._refresh_browsers()

    # ---- helpers ----
    def _log(self, widget_id, msg):
        try:
            self.query_one("#" + widget_id, RichLog).write(str(msg))
        except Exception:
            pass

    def _refresh_themes(self):
        lv = self.query_one("#theme_list", ListView)
        lv.clear()
        for n in list_themes():
            lv.append(ListItem(Static(n)))

    def _refresh_config(self):
        import json
        from .config import load_config
        cfg = load_config()
        self._log("cfg_log", json.dumps(cfg, indent=2))

    def _refresh_account(self):
        try:
            st = self.query_one("#acc_status", Static)
        except Exception:
            return
        if is_logged_in():
            info = account_info()
            name = (info or {}).get("email") or "logged in"
            st.update(f"Status: logged in ({name})")
        else:
            st.update("Status: not logged in")

    def _refresh_browsers(self):
        try:
            sel = self.query_one("#browser_select", Select)
        except Exception:
            return
        profs = browser_cookie_profiles()
        self._browser_profiles = profs
        opts = [(p["label"], i) for i, p in enumerate(profs)]
        sel.set_options(opts)
        if opts:
            sel.value = opts[0][1]

    # ---- events ----
    @on(DirectoryTree.FileSelected, "#play_tree")
    def play_tree_select(self, event):
        self.query_one("#play_src", Input).value = str(event.path)

    @on(DirectoryTree.FileSelected, "#wp_tree")
    def wp_tree_select(self, event):
        self.query_one("#wp_path", Input).value = str(event.path)

    @on(DirectoryTree.FileSelected, "#gif_tree")
    def gif_tree_select(self, event):
        self.query_one("#gif_src", Input).value = str(event.path)

    @on(DirectoryTree.FileSelected, "#yt_up_tree")
    def yt_up_tree_select(self, event):
        self.query_one("#yt_up_file", Input).value = str(event.path)

    @on(Button.Pressed, "#play_btn")
    def play_btn(self, event):
        src = self.query_one("#play_src", Input).value.strip()
        if not src:
            self._log("play_log", "Enter a source.")
            return
        mode = self.query_one("#play_mode", Select).value or "tct"
        loop = self.query_one("#play_loop", Checkbox).value
        self._log("play_log", f"Playing {src} ({mode})")
        # run in worker to not block UI
        self.run_worker(lambda: play(src, mode=mode, loop=loop), thread=True)

    @on(Button.Pressed, "#theme_create")
    def theme_create(self, event):
        name = self.query_one("#theme_name", Input).value.strip()
        if not name:
            self._log("theme_log", "Enter a name.")
            return
        # create with defaults
        data = default_theme()
        data["name"] = name
        save_theme(name, data)
        self._refresh_themes()
        self._log("theme_log", f"Created theme {name}")

    @on(Button.Pressed, "#theme_apply")
    def theme_apply(self, event):
        name = self.query_one("#theme_apply_name", Input).value.strip()
        t = load_theme(name)
        if t is None:
            self._log("theme_log", f"Not found: {name}")
            return
        from .config import load_config, save_config
        cfg = load_config()
        cfg["theme"] = name
        cfg["play_mode"] = t.get("play_mode", cfg.get("play_mode", "tct"))
        save_config(cfg)
        self._log("theme_log", f"Applied {name}")

    @on(Button.Pressed, "#theme_delete")
    def theme_delete(self, event):
        name = self.query_one("#theme_del_name", Input).value.strip()
        from .themes import delete_theme
        if delete_theme(name):
            self._refresh_themes()
            self._log("theme_log", f"Deleted {name}")
        else:
            self._log("theme_log", f"Not found: {name}")

    @on(Button.Pressed, "#wp_set")
    def wp_set(self, event):
        path = self.query_one("#wp_path", Input).value.strip()
        rc = set_wallpaper(path)
        self.query_one("#wp_status", Static).update(f"set_wallpaper rc={rc}")

    @on(Button.Pressed, "#wp_stop")
    def wp_stop(self, event):
        stop_wallpaper()
        self.query_one("#wp_status", Static).update("stopped")

    @on(Button.Pressed, "#save_client")
    def save_client_btn(self, event):
        cid = self.query_one("#client_id", Input).value.strip()
        csec = self.query_one("#client_secret", Input).value.strip()
        if not cid or not csec:
            self._log("acc_log", "Enter client id and secret.")
            return
        save_client(cid, csec)
        self._log("acc_log", "Saved client credentials.")

    @on(Button.Pressed, "#login_google")
    def login_google(self, event):
        client = load_client()
        if not client:
            self._log("acc_log", "Save client credentials first.")
            return
        url = build_auth_url(client["client_id"])
        self._log("acc_log", "Open this URL in your browser:")
        self._log("acc_log", url)
        self._log("acc_log", "Then paste the code below and click Submit code.")

    @on(Button.Pressed, "#submit_code")
    def submit_code(self, event):
        client = load_client()
        if not client:
            self._log("acc_log", "No client credentials.")
            return
        code = self.query_one("#auth_code", Input).value.strip()
        if not code:
            self._log("acc_log", "Paste a code first.")
            return
        try:
            tok = exchange_code(client["client_id"], client["client_secret"], code)
            save_token(tok)
            self._refresh_account()
            self._log("acc_log", "Login successful.")
        except Exception as e:
            self._log("acc_log", f"Login failed: {e}")

    @on(Button.Pressed, "#import_browser")
    def import_browser_btn(self, event):
        try:
            idx = int(self.query_one("#browser_select", Select).value)
        except Exception:
            self._log("acc_log", "Select a browser profile first.")
            return
        profs = getattr(self, "_browser_profiles", None) or browser_cookie_profiles()
        if idx < 0 or idx >= len(profs):
            self._log("acc_log", "Select a browser profile first.")
            return
        prof = profs[idx]
        self._log("acc_log", f"Importing from {prof['label']}...")
        self.run_worker(lambda: self._do_import_browser(prof), thread=True)

    def _do_import_browser(self, prof):
        n = import_browser_profile(prof)
        self.call_from_thread(self._log, "acc_log", f"Imported {n} cookies from {prof['label']}")
        self.call_from_thread(self._refresh_account)

    @on(Button.Pressed, "#import_cookies_file")
    def import_cookies_file_btn(self, event):
        src = self.query_one("#cookies_file_path", Input).value.strip()
        if not src:
            self._log("acc_log", "Enter a cookies.txt path.")
            return
        n = import_cookies_file(src)
        self._log("acc_log", f"Imported {n} bytes from {src}")
        self._refresh_account()

    @on(Button.Pressed, "#show_account")
    def show_account(self, event):
        info = account_info()
        self._log("acc_log", info if info else "not logged in / failed")

    @on(Button.Pressed, "#logout")
    def logout(self, event):
        clear_token()
        self._refresh_account()
        self._log("acc_log", "Logged out.")

    @on(Button.Pressed, "#yt_channel")
    def yt_channel(self, event):
        ok, res = channel_info()
        self._log("yt_log", res if not ok else (res.get("snippet", {}).get("title") if isinstance(res, dict) else res))

    @on(Button.Pressed, "#yt_uploads")
    def yt_uploads(self, event):
        ok, res = list_my_videos()
        if not ok:
            self._log("yt_log", res)
            return
        for it in res:
            sn = it.get("snippet", {})
            self._log("yt_log", f"{sn.get('resourceId',{}).get('videoId')} - {sn.get('title')}")

    @on(Button.Pressed, "#yt_post_comment")
    def yt_post_comment(self, event):
        vid = self.query_one("#yt_vid", Input).value.strip()
        text = self.query_one("#yt_comment", Input).value.strip()
        if not vid or not text:
            self._log("yt_log", "Enter video id and comment.")
            return
        ok, res = post_comment(vid, text)
        self._log("yt_log", "posted" if ok else res)

    @on(Button.Pressed, "#yt_upload")
    def yt_upload(self, event):
        fpath = self.query_one("#yt_up_file", Input).value.strip()
        title = self.query_one("#yt_up_title", Input).value.strip() or "termvid upload"
        desc = self.query_one("#yt_up_desc", Input).value.strip()
        priv = self.query_one("#yt_up_privacy", Select).value or "private"
        self._log("yt_log", f"Uploading {fpath}...")
        self.run_worker(lambda: self._do_upload(fpath, title, desc, priv), thread=True)

    def _do_upload(self, fpath, title, desc, priv):
        ok, res = upload_video(fpath, title, desc, priv)
        self.call_from_thread(self._log, "yt_log", ("uploaded: " + str(res.get("id") if isinstance(res, dict) else res) if ok else ("upload failed: " + str(res))))

    @on(Button.Pressed, "#yt_download")
    def yt_download(self, event):
        url = self.query_one("#yt_dl_url", Input).value.strip()
        out = self.query_one("#yt_dl_out", Input).value.strip() or "."
        if not url:
            self._log("yt_log", "Enter a URL.")
            return
        self._log("yt_log", f"Downloading {url}...")
        self.run_worker(lambda: self._do_download(url, out), thread=True)

    def _do_download(self, url, out):
        ok, res = download(url, out)
        self.call_from_thread(self._log, "yt_log", ("downloaded to " + str(res) if ok else ("download failed: " + str(res))))

    @on(Button.Pressed, "#gif2mp4_btn")
    def gif2mp4(self, event):
        src = self.query_one("#gif2mp4_src", Input).value.strip()
        out = self.query_one("#gif2mp4_out", Input).value.strip() or "out.mp4"
        ok, res = gif_to_mp4(src, out)
        self._log("yt_log", ("converted: " + str(res) if ok else ("failed: " + str(res))))

    @on(Button.Pressed, "#yt_search")
    def yt_search(self, event):
        q = self.query_one("#yt_search_q", Input).value.strip()
        ok, res = search_videos(q)
        if not ok:
            self._log("yt_log", res)
            return
        for it in res:
            sn = it.get("snippet", {})
            self._log("yt_log", f"{it.get('id',{}).get('videoId')} - {sn.get('title')}")

    @on(Button.Pressed, "#gif_make")
    def gif_make(self, event):
        src = self.query_one("#gif_src", Input).value.strip()
        out = self.query_one("#gif_out", Input).value.strip() or "out.gif"
        try:
            start = float(self.query_one("#gif_start", Input).value or 0)
        except Exception:
            start = 0.0
        try:
            dur = float(self.query_one("#gif_dur", Input).value or 5)
        except Exception:
            dur = 5.0
        try:
            fps = int(self.query_one("#gif_fps", Input).value or 15)
        except Exception:
            fps = 15
        try:
            w = int(self.query_one("#gif_w", Input).value or 480)
        except Exception:
            w = 480
        ok, res = make_gif(src, out, start, dur, fps, w)
        self._log("gif_log", (f"made {res}" if ok else f"failed: {res}"))

    @on(Button.Pressed, "#cfg_reload")
    def cfg_reload(self, event):
        self._refresh_config()


def run():
    TermvidApp().run()


if __name__ == "__main__":
    run()
