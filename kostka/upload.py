"""Wrzuca wyrenderowanego Shorta na YouTube (YouTube Data API v3)."""
import argparse
import json
import os
import sys
from pathlib import Path

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

SCOPES = ["https://www.googleapis.com/auth/youtube.upload", "https://www.googleapis.com/auth/youtube"]


def youtube():
    creds = Credentials(
        token=None,
        refresh_token=os.environ["YT_REFRESH_TOKEN"],
        client_id=os.environ["YT_CLIENT_ID"],
        client_secret=os.environ["YT_CLIENT_SECRET"],
        token_uri="https://oauth2.googleapis.com/token",
        scopes=SCOPES,
    )
    return build("youtube", "v3", credentials=creds, cache_discovery=False)


def set_privacy(video_id, privacy="public"):
    """Zmienia widoczność wrzuconego filmu (po akceptacji Michała)."""
    yt = youtube()
    items = yt.videos().list(part="status", id=video_id).execute().get("items", [])
    if not items:
        sys.exit(f"Nie ma filmu {video_id} na kanale")
    st = items[0]["status"]
    st["privacyStatus"] = privacy
    keep = {k: st[k] for k in ("privacyStatus", "selfDeclaredMadeForKids", "embeddable", "license", "publicStatsViewable", "containsSyntheticMedia") if k in st}
    resp = yt.videos().update(part="status", body={"id": video_id, "status": keep}).execute()
    print(f"{video_id}: {resp['status']['privacyStatus']}")
    return resp["status"]["privacyStatus"]


def upload(story_path, video_path):
    story_path = Path(story_path)
    story = json.loads(story_path.read_text(encoding="utf-8"))
    marker = story_path.parent / "uploaded.json"
    if marker.exists():
        print(f"Już wrzucone: {marker.read_text()}")
        return None
    title = story["title"].strip()
    if "#shorts" not in title.lower():
        title = (title[:90] + " #Shorts")
    body = {
        "snippet": {
            "title": title[:100],
            "description": story.get("description", "")[:4900],
            "tags": story.get("tags", [])[:30],
            "categoryId": story.get("category_id", "1"),  # 1 = Film i animacja
            "defaultLanguage": "pl",
            "defaultAudioLanguage": "pl",
        },
        "status": {
            # Zasada Michała (14.12.2026): nowy film zawsze najpierw NIEPUBLICZNY do podglądu.
            # Publicznym robi go dopiero workflow yt-publikuj.yml po jego OK. Pole "privacy" w youtube.json jest ignorowane.
            "privacyStatus": "unlisted",
            "selfDeclaredMadeForKids": bool(story.get("made_for_kids", False)),
            "containsSyntheticMedia": True,  # oznaczenie treści wygenerowanej/zmienionej przez AI
            "embeddable": True,
        },
    }
    yt = youtube()
    media = MediaFileUpload(str(video_path), mimetype="video/mp4", chunksize=8 * 1024 * 1024, resumable=True)
    req = yt.videos().insert(part="snippet,status", body=body, media_body=media)
    resp = None
    while resp is None:
        status, resp = req.next_chunk()
        if status:
            print(f"Wysłano {int(status.progress() * 100)}%")
    vid = resp["id"]
    info = {"video_id": vid, "url": f"https://youtube.com/shorts/{vid}", "privacy": resp["status"]["privacyStatus"]}
    marker.write_text(json.dumps(info, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(info, ensure_ascii=False))
    return info


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("story", nargs="?")
    ap.add_argument("video", nargs="?")
    ap.add_argument("--set-privacy", nargs=2, metavar=("VIDEO_ID", "PRIVACY"), help="zmień widoczność filmu: public / unlisted / private")
    a = ap.parse_args()
    for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN"):
        if not os.environ.get(k):
            sys.exit(f"Brak sekretu {k}")
    if a.set_privacy:
        set_privacy(*a.set_privacy)
    elif a.story and a.video:
        upload(a.story, a.video)
    else:
        ap.error("podaj story i video albo --set-privacy")
