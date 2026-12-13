"""YouTube helpers built on the YouTube Data API v3.

All functions return ``(ok, result)`` where ``ok`` is a bool and ``result`` is
either a payload dict/list or an error string.
"""
import os

from .auth import get_access_token, load_client, is_logged_in

try:
    from googleapiclient.discovery import build as _build
    from googleapiclient.http import MediaFileUpload as _MediaFileUpload
    _API_OK = True
except Exception:
    _API_OK = False


def _service():
    if not _API_OK:
        return None, "google-api-python-client not installed"
    token = get_access_token()
    if not token:
        return None, "not logged in"
    # Build with a static token; refresh handled in auth.get_access_token().
    try:
        svc = _build("youtube", "v3", developerKey=None, credentials=None)
    except Exception:
        svc = None
    # googleapiclient needs credentials for OAuth calls; use simple build with token via http
    try:
        import httplib2
        http = httplib2.Http()
        http.request  # touch
    except Exception:
        http = None
    # Rebuild properly with OAuth2Credentials-like object is heavy; instead use
    # google.oauth2.credentials.Credentials which googleapiclient accepts.
    try:
        from google.oauth2.credentials import Credentials
        client = load_client() or {}
        creds = Credentials(
            token=token,
            refresh_token=None,
            token_uri="https://oauth2.googleapis.com/token",
            client_id=client.get("client_id"),
            client_secret=client.get("client_secret"),
            scopes=None,
        )
        svc = _build("youtube", "v3", credentials=creds, cache_discovery=False)
        return svc, None
    except Exception as e:
        return None, str(e)


def channel_info():
    svc, err = _service()
    if err:
        return False, err
    try:
        r = svc.channels().list(part="snippet,statistics", mine=True).execute()
        items = r.get("items", [])
        if not items:
            return False, "no channel"
        return True, items[0]
    except Exception as e:
        return False, str(e)


def list_my_videos(max_results=10):
    svc, err = _service()
    if err:
        return False, err
    try:
        # uploads playlist id from channel
        ch = channel_info()
        if not ch[0]:
            return False, ch[1]
        uploads = ch[1]["contentDetails"]["relatedPlaylists"]["uploads"]
        r = svc.playlistItems().list(part="snippet", playlistId=uploads, maxResults=max_results).execute()
        return True, r.get("items", [])
    except Exception as e:
        return False, str(e)


def post_comment(video_id, text):
    svc, err = _service()
    if err:
        return False, err
    body = {
        "snippet": {
            "videoId": video_id,
            "topLevelComment": {"snippet": {"textOriginal": text}},
        }
    }
    try:
        r = svc.commentThreads().insert(part="snippet", body=body).execute()
        return True, r
    except Exception as e:
        return False, str(e)


def upload_video(file_path, title, description="", privacy="private", tags=None):
    svc, err = _service()
    if err:
        return False, err
    if not os.path.exists(file_path):
        return False, "file not found"
    if not _API_OK:
        return False, "google-api-python-client not installed"
    body = {
        "snippet": {
            "title": title,
            "description": description,
            "tags": tags or [],
            "categoryId": "22",
        },
        "status": {"privacyStatus": privacy},
    }
    try:
        media = _MediaFileUpload(file_path, chunksize=1024 * 1024, resumable=True)
        req = svc.videos().insert(part="snippet,status", body=body, media_body=media)
        response = None
        while response is None:
            status, response = req.next_chunk()
        return True, response
    except Exception as e:
        return False, str(e)


def search_videos(query, max_results=5):
    svc, err = _service()
    if err:
        return False, err
    try:
        r = svc.search().list(part="snippet", q=query, type="video", maxResults=max_results).execute()
        return True, r.get("items", [])
    except Exception as e:
        return False, str(e)