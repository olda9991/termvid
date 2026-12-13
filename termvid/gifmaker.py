"""Make GIFs from videos using ffmpeg."""
import os
import shutil
import subprocess


def make_gif(src, out, start=0.0, duration=5.0, fps=15, width=480):
    if not shutil.which("ffmpeg"):
        return False, "ffmpeg not installed"
    if not os.path.exists(src):
        return False, "source not found"
    os.makedirs(os.path.dirname(os.path.abspath(out)) or ".", exist_ok=True)
    vf = (f"fps={fps},scale={width}:-1:flags=lanczos,"
          "split[s0][s1];[s0]palettegen[p];[s1][p]paletteuse")
    cmd = ["ffmpeg", "-y", "-ss", str(start), "-t", str(duration),
           "-i", src, "-vf", vf, "-loop", "0", out]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True)
    except Exception as e:
        return False, str(e)
    if r.returncode != 0:
        return False, (r.stderr or "")[-500:]
    return True, out
