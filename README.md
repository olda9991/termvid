# termvid

Watch videos in your terminal. Theme your stuff. Set wallpapers.

A small Linux app that plays videos in the command line (no browser, no YouTube) using mpv's terminal renderers, lets you create and apply themes, and set animated/static wallpapers.

## Features

- Play local videos or direct URLs in the terminal: `termvid play video.mp4`
- Render modes: true-color blocks (`tct`) or ASCII symbols (`caca`)
- Create your own themes with custom colors
- Apply themes and save settings
- Set and stop wallpapers
- Works on Windows via WSL

## Install (Linux)

```bash
git clone https://github.com/olda9991/termvid.git
cd termvid
bash install.sh
```

Requires: `mpv`, `python3`, `xdotool` (for wallpapers).

## Install (Windows, via WSL)

1. Install WSL: `wsl --install`
2. Inside WSL, follow the Linux install steps.
3. Use `launchers/termvid.bat` or `launchers/termvid.ps1` from Windows.

## Usage

```
termvid play myvideo.mp4
termvid play myvideo.mp4 --mode caca --loop
termvid theme create mytheme
termvid theme list
termvid theme apply mytheme
termvid wallpaper set ~/Pictures/anim.gif
termvid wallpaper stop
termvid config --set-theme neon --set-mode tct
```

## Themes

Themes are JSON files in `~/.config/termvid/themes/`. Create one with `termvid theme create <name>`.

## Download

Download the latest source from the GitHub releases page, or clone the repo.

## License

MIT
