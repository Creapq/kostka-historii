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
            # Domyślnie publicznie (zgoda Michała). Niezweryfikowana aplikacja API może to wymusić na prywatny.
            "privacyStatus": story.get("privacy", "public"),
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
    ap.add_argument("story")
    ap.add_argument("video")
    a = ap.parse_args()
    for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN"):
        if not os.environ.get(k):
            sys.exit(f"Brak sekretu {k}")
    upload(a.story, a.video)
