"""Download helpers using the yt-dlp command-line tool."""
import os
import shutil
import subprocess


def have_ytdlp():
    return shutil.which("yt-dlp") is not None


def download(url, out_dir=".", filename="%(title)s.%(ext)s"):
    if not have_ytdlp():
        return False, "yt-dlp not installed"
    os.makedirs(out_dir, exist_ok=True)
    outtmpl = os.path.join(out_dir, filename)
    cmd = ["yt-dlp", "-o", outtmpl, url]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True)
    except Exception as e:
        return False, str(e)
    if r.returncode != 0:
        return False, (r.stderr or r.stdout or "")[-500:]
    return True, out_dir


def gif_to_mp4(gif, mp4):
    if not shutil.which("ffmpeg"):
        return False, "ffmpeg not installed"
    cmd = ["ffmpeg", "-y", "-i", gif, "-movflags", "+faststart",
           "-pix_fmt", "yuv420p", mp4]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        return False, (r.stderr or "")[-500:]
    return True, mp4
