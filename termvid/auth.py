"""Account helpers: Google OAuth login and browser-cookie import.

Uses only the standard library plus google-auth / google-api-python-client so it
works with the project's Python (which has no ``requests`` module).
"""
import json
import os
import sqlite3
import time
import urllib.parse
import urllib.request

from .config import APP_DIR, ensure_dirs

TOKEN_FILE = os.path.join(APP_DIR, "google_token.json")
CLIENT_FILE = os.path.join(APP_DIR, "google_client.json")
COOKIES_FILE = os.path.join(APP_DIR, "cookies.txt")

SCOPES = [
    "https://www.googleapis.com/auth/youtube",
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.force-ssl",
    "openid",
    "email",
    "profile",
]

AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
TOKEN_URL = "https://oauth2.googleapis.com/token"
USERINFO_URL = "https://www.googleapis.com/oauth2/v3/userinfo"


def ensure():
    ensure_dirs()


def load_client():
    ensure()
    if not os.path.exists(CLIENT_FILE):
        return None
    try:
        with open(CLIENT_FILE) as f:
            return json.load(f)
    except Exception:
        return None


def save_client(client_id, client_secret):
    ensure()
    with open(CLIENT_FILE, "w") as f:
        json.dump({"client_id": client_id, "client_secret": client_secret}, f, indent=2)


def load_token():
    ensure()
    if not os.path.exists(TOKEN_FILE):
        return None
    try:
        with open(TOKEN_FILE) as f:
            return json.load(f)
    except Exception:
        return None


def save_token(tok):
    ensure()
    with open(TOKEN_FILE, "w") as f:
        json.dump(tok, f, indent=2)


def clear_token():
    try:
        os.remove(TOKEN_FILE)
    except FileNotFoundError:
        pass


def build_auth_url(client_id, redirect_uri="urn:ietf:wg:oauth:2.0:oob"):
    params = {
        "client_id": client_id,
        "redirect_uri": redirect_uri,
        "response_type": "code",
        "scope": " ".join(SCOPES),
        "access_type": "offline",
        "prompt": "consent",
    }
    return AUTH_URL + "?" + urllib.parse.urlencode(params)


def exchange_code(client_id, client_secret, code, redirect_uri="urn:ietf:wg:oauth:2.0:oob"):
    data = urllib.parse.urlencode({
        "code": code.strip(),
        "client_id": client_id,
        "client_secret": client_secret,
        "redirect_uri": redirect_uri,
        "grant_type": "authorization_code",
    }).encode()
    req = urllib.request.Request(TOKEN_URL, data=data, method="POST")
    req.add_header("Content-Type", "application/x-www-form-urlencoded")
    with urllib.request.urlopen(req, timeout=30) as r:
        tok = json.loads(r.read().decode())
    if "expires_in" in tok:
        tok["expiry"] = time.time() + int(tok["expires_in"])
    return tok


def refresh_token(tok, client):
    if not tok or not tok.get("refresh_token"):
        return tok
    data = urllib.parse.urlencode({
        "refresh_token": tok["refresh_token"],
        "client_id": client["client_id"],
        "client_secret": client["client_secret"],
        "grant_type": "refresh_token",
    }).encode()
    req = urllib.request.Request(TOKEN_URL, data=data, method="POST")
    req.add_header("Content-Type", "application/x-www-form-urlencoded")
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            new = json.loads(r.read().decode())
    except Exception:
        return tok
    tok["access_token"] = new.get("access_token", tok.get("access_token"))
    if "expires_in" in new:
        tok["expiry"] = time.time() + int(new["expires_in"])
    save_token(tok)
    return tok


def get_access_token():
    client = load_client()
    tok = load_token()
    if not client or not tok:
        return None
    if tok.get("expiry", 0) < time.time() + 60:
        tok = refresh_token(tok, client)
    return tok.get("access_token")


def account_info():
    token = get_access_token()
    if not token:
        return None
    req = urllib.request.Request(USERINFO_URL)
    req.add_header("Authorization", "Bearer " + token)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read().decode())
    except Exception:
        return None


def is_logged_in():
    return get_access_token() is not None


def browser_cookie_paths():
    """Return candidate browser cookie DB paths."""
    home = os.path.expanduser("~")
    cands = []
    # Firefox
    ff_base = os.path.join(home, ".mozilla", "firefox")
    if os.path.isdir(ff_base):
        for name in os.listdir(ff_base):
            p = os.path.join(ff_base, name, "cookies.sqlite")
            if os.path.exists(p):
                cands.append(("firefox", p))
    # Chrome
    chrome = os.path.join(home, ".config", "google-chrome", "Default", "Cookies")
    if os.path.exists(chrome):
        cands.append(("chrome", chrome))
    chromium = os.path.join(home, ".config", "chromium", "Default", "Cookies")
    if os.path.exists(chromium):
        cands.append(("chromium", chromium))
    return cands


def import_firefox_cookies(db_path, domains=("youtube.com", "google.com")):
    """Read Firefox cookies.sqlite and write Netscape cookies.txt."""
    ensure()
    rows = []
    try:
        con = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    except Exception:
        con = sqlite3.connect(db_path)
    cur = con.cursor()
    cur.execute("SELECT host, path, name, value, expiry, isSecure, isHttpOnly FROM moz_cookies")
    for host, path, name, value, expiry, secure, http in cur.fetchall():
        if not any(d in (host or "") for d in domains):
            continue
        rows.append((host, path or "/", name, value, expiry or 0, bool(secure), bool(http)))
    con.close()
    lines = ["# Netscape HTTP Cookie File"]
    for host, path, name, value, expiry, secure, http in rows:
        flag = "TRUE" if host.startswith(".") else "FALSE"
        lines.append("\t".join([
            host, flag, path, "TRUE" if secure else "FALSE",
            str(int(expiry)), name, value,
        ]))
    with open(COOKIES_FILE, "w") as f:
        f.write("\n".join(lines) + "\n")
    return len(rows)


def import_cookies_file(src_path):
    ensure()
    if not os.path.exists(src_path):
        return 0
    import shutil
    shutil.copy2(src_path, COOKIES_FILE)
    return os.path.getsize(COOKIES_FILE)


def cookies_path():
    if os.path.exists(COOKIES_FILE):
        return COOKIES_FILE
    return None