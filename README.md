# termvid

Watch videos in your terminal. Theme your stuff. Set wallpapers.

A small Linux app that plays videos in the command line (no browser, no YouTube) using mpv's terminal renderers, lets you create and apply themes, set animated/static wallpapers, and (optionally) log in with Google to comment on and upload videos. Includes an interactive terminal UI like OpenCode.

## Features

- Play local videos or direct URLs in the terminal: `termvid play video.mp4`
- Render modes: true-color blocks (`tct`) or ASCII symbols (`caca`)
- Create your own themes with custom colors
- Apply themes and save settings
- Set and stop wallpapers
- Interactive full-screen TUI: `termvid` (no args) or `termvid ui`
- Google login (OAuth) to comment on and upload videos to YouTube
- Import account data from your browser (Firefox cookies)
- Make GIFs from videos
- Works on Windows via WSL

## Install (Linux)

```bash
git clone https://github.com/olda9991/termvid.git
cd termvid
bash install.sh
```

Requires: `mpv`, `python3`, `xdotool` (for wallpapers), `ffmpeg` (for GIFs).

## Install (Windows, via WSL)

1. Install WSL: `wsl --install`
2. Inside WSL, follow the Linux install steps.
3. Use `launchers/termvid.bat` or `launchers/termvid.ps1` from Windows.

## Usage

```
termvid                      # open the TUI
termvid play myvideo.mp4
termvid play myvideo.mp4 --mode caca --loop
termvid theme create mytheme
termvid theme list
termvid theme apply mytheme
termvid wallpaper set ~/Pictures/anim.gif
termvid wallpaper stop
termvid config --set-theme neon --set-mode tct
termvid account login --client-id ID --client-secret SECRET
termvid account submit-code CODE
termvid comment VIDEO_ID "nice video"
termvid upload video.mp4 --title "My video" --privacy private
termvid gif video.mp4 -o out.gif --duration 5
```

## Google login setup

1. Create a Google Cloud project and enable the YouTube Data API v3.
2. Create an OAuth 2.0 client of type "Desktop app".
3. Run `termvid account login --client-id ... --client-secret ...`, open the printed URL, then `termvid account submit-code CODE`.
4. Or import browser cookies: `termvid account import-cookies`.

## Themes

Themes are JSON files in `~/.config/termvid/themes/`. Create one with `termvid theme create <name>` or in the TUI.

## Download

Download the latest source from the GitHub releases page, or clone the repo.

## License

MIT
EOF