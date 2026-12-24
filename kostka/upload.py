"""Wrzuca wyrenderowanego Shorta na YouTube (YouTube Data API v3)."""
import argparse
import json
import re
import os
import sys
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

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


def delete(video_id):
    """Usuwa film z kanału NA ZAWSZE (wyświetlenia i komentarze przepadają). Tylko na wyraźne słowo Michała."""
    yt = youtube()
    items = yt.videos().list(part="snippet,statistics", id=video_id).execute().get("items", [])
    if not items:
        sys.exit(f"Nie ma filmu {video_id} na kanale")
    print(f"Usuwam {video_id}: „{items[0]['snippet']['title']}”, statystyki {items[0].get('statistics')}")
    yt.videos().delete(id=video_id).execute()
    if yt.videos().list(part="id", id=video_id).execute().get("items"):
        sys.exit(f"{video_id} nadal jest na kanale")
    print(f"DELETED={video_id}")


WARSAW = ZoneInfo("Europe/Warsaw")
SLOT_HOUR = 17  # strategia z 15.12.2026: max 1 Short dziennie, publikacja o 17:00 czasu polskiego
MIN_GAP = timedelta(hours=23)  # dwa filmy publiczne nie bliżej niż ~doba


def _parse(ts):
    return datetime.fromisoformat(ts.replace("Z", "+00:00"))


def taken_times(yt, skip_id=None):
    """Czasy publikacji filmów kanału: już publicznych i zaplanowanych (publishAt)."""
    ch = yt.channels().list(part="contentDetails", mine=True).execute()["items"][0]
    up = ch["contentDetails"]["relatedPlaylists"]["uploads"]
    ids, page = [], None
    while True:
        r = yt.playlistItems().list(part="contentDetails", playlistId=up, maxResults=50, pageToken=page).execute()
        ids += [i["contentDetails"]["videoId"] for i in r.get("items", [])]
        page = r.get("nextPageToken")
        if not page:
            break
    out = []
    for i in range(0, len(ids), 50):
        r = yt.videos().list(part="snippet,status", id=",".join(ids[i:i + 50])).execute()
        for v in r.get("items", []):
            if v["id"] == skip_id:
                continue
            st = v["status"]
            if st.get("publishAt") and st.get("privacyStatus") == "private":
                out.append(_parse(st["publishAt"]))
            elif st.get("privacyStatus") == "public":
                out.append(_parse(v["snippet"]["publishedAt"]))
    return out


def next_slot(taken, now=None, day=None, at=None):
    """Najbliższa 17:00 czasu polskiego, co najmniej 15 min od teraz i >= 23 h od innych publikacji.
    day + at = dokładny termin wybrany przez Michała: bez sprawdzania odstępu od innych filmów."""
    now = now or datetime.now(timezone.utc)
    if at:
        if not day:
            sys.exit("Godzina wymaga podania dnia")
        slot = datetime.combine(day, at, tzinfo=WARSAW)
        if slot < now + timedelta(minutes=15):
            sys.exit(f"Termin {slot:%Y-%m-%d %H:%M} już minął albo jest za blisko")
        return slot
    d = day or now.astimezone(WARSAW).date()
    for _ in range(60):
        slot = datetime.combine(d, time(SLOT_HOUR), tzinfo=WARSAW)
        # konkretny dzień (--day): wystarczy, że tego dnia nie ma innej publikacji (decyzja właściciela kanału);
        # bez --day obowiązuje odstęp >= MIN_GAP od innych publikacji
        free = all(t.astimezone(WARSAW).date() != d for t in taken) if day else all(abs(slot - t) >= MIN_GAP for t in taken)
        if slot >= now + timedelta(minutes=15) and free:
            return slot
        if day:
            sys.exit(f"Termin {d} 17:00 jest zajęty albo już minął")
        d += timedelta(days=1)
    sys.exit("Brak wolnego terminu w 60 dniach")


def schedule(video_id, day=None, at=None):
    """Po OK Michała: film staje się prywatny z publishAt, YouTube sam opublikuje go o 17:00 (albo o godzinie `at`)."""
    yt = youtube()
    items = yt.videos().list(part="status", id=video_id).execute().get("items", [])
    if not items:
        sys.exit(f"Nie ma filmu {video_id} na kanale")
    st = items[0]["status"]
    if st.get("privacyStatus") == "public":
        sys.exit(f"{video_id} jest już publiczny")
    slot = next_slot(taken_times(yt, skip_id=video_id), day=date.fromisoformat(day) if day else None,
                     at=time.fromisoformat(at) if at else None)
    keep = {k: st[k] for k in ("selfDeclaredMadeForKids", "embeddable", "license", "publicStatsViewable", "containsSyntheticMedia") if k in st}
    keep["privacyStatus"] = "private"  # YouTube wymaga private przy publishAt
    keep["publishAt"] = slot.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")
    resp = yt.videos().update(part="status", body={"id": video_id, "status": keep}).execute()
    got = resp["status"].get("publishAt")
    if not got:
        sys.exit("YouTube nie przyjął terminu publikacji (brak publishAt w odpowiedzi)")
    local = _parse(got).astimezone(WARSAW).strftime("%Y-%m-%d %H:%M")
    print(f"{video_id}: zaplanowany na {local} czasu polskiego")
    return local


GENERIC_SHORTS_TAGS = {"shorts", "short", "youtubeshorts", "shortsvideo", "shortvideo", "ytshorts"}


def strip_shorts_tags(text):
    """usuwa #shorts, #short, #youtubeshorts itp. (zostawia hashtagi tematyczne) i puste resztki linii"""
    out = re.sub(r"(?i)(?<!\w)#(?:" + "|".join(sorted(GENERIC_SHORTS_TAGS, key=len, reverse=True)) + r")\b", "", text)
    out = re.sub(r"[ \t]{2,}", " ", out)
    return "\n".join(l.rstrip() for l in out.split("\n")).strip()


def set_hashtags(video_id, hashtags):
    """Michał 21.12.2026: już wrzucony film bez #shorts, z hashtagami z tematu. Podmienia linię hashtagów w opisie
    (ostatnia linia złożona z samych hashtagów) na `hashtags`, wycina #shorts z tytułu, opisu i tagów."""
    tags_new = re.findall(r"#[^\s#]+", hashtags)
    if not 1 <= len(tags_new) <= 5 or any(t.lower().lstrip("#") in GENERIC_SHORTS_TAGS for t in tags_new):
        sys.exit("Podaj 1-5 hashtagów z tematu filmu, bez #shorts")
    yt = youtube()
    items = yt.videos().list(part="snippet", id=video_id).execute().get("items", [])
    if not items:
        sys.exit(f"Nie ma filmu {video_id} na kanale")
    sn = items[0]["snippet"]
    lines = strip_shorts_tags(sn.get("description", "")).split("\n")
    while lines and (not lines[-1].strip() or re.fullmatch(r"(\s*#[^\s#]+)+\s*", lines[-1])):
        lines.pop()
    desc = "\n".join(lines).rstrip() + "\n\n" + " ".join(tags_new)
    body = {"id": video_id, "snippet": {
        "title": strip_shorts_tags(sn["title"]).strip()[:100],
        "description": desc[:4900],
        "categoryId": sn.get("categoryId", "1"),
        "tags": [t for t in sn.get("tags", []) if t.strip().lower().lstrip("#") not in GENERIC_SHORTS_TAGS],
        **({"defaultLanguage": sn["defaultLanguage"]} if sn.get("defaultLanguage") else {}),
        **({"defaultAudioLanguage": sn["defaultAudioLanguage"]} if sn.get("defaultAudioLanguage") else {}),
    }}
    yt.videos().update(part="snippet", body=body).execute()
    print(f"{video_id}: tytuł „{body['snippet']['title']}”, hashtagi {' '.join(tags_new)}")


def video_language(story, proj_dir):
    """en/pl: pole "language" w youtube.json, potem jezyk.txt projektu, domyślnie pl."""
    for v in (story.get("language"), (proj_dir / "jezyk.txt").read_text(encoding="utf-8").strip() if (proj_dir / "jezyk.txt").exists() else ""):
        v = (v or "").strip().lower()[:2]
        if v in ("en", "pl"):
            return v
    return "pl"


def upload(story_path, video_path):
    story_path = Path(story_path)
    story = json.loads(story_path.read_text(encoding="utf-8"))
    marker = story_path.parent / "uploaded.json"
    if marker.exists():
        print(f"Już wrzucone: {marker.read_text()}")
        return None
    # Michał 21.12.2026: bez #shorts w tytule, opisie i tagach (YouTube i tak rozpoznaje Shorta po formacie);
    # zamiast tego hashtagi z tematu filmu, które przyciągają widzów szukających tego tematu.
    title = strip_shorts_tags(story["title"]).strip()
    lang = video_language(story, story_path.parent)
    body = {
        "snippet": {
            "title": title[:100],
            "description": strip_shorts_tags(story.get("description", ""))[:4900],
            "tags": [t for t in story.get("tags", []) if t.strip().lower().lstrip("#") not in GENERIC_SHORTS_TAGS][:30],
            "categoryId": story.get("category_id", "1"),  # 1 = Film i animacja
            # Michał 21.12.2026: filmy na przemian po angielsku i po polsku. Język z youtube.json ("language")
            # albo z jezyk.txt projektu; stare filmy bez tych pól są polskie.
            "defaultLanguage": lang,
            "defaultAudioLanguage": lang,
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
    ap.add_argument("--schedule", metavar="VIDEO_ID", help="zaplanuj publikację na najbliższą wolną 17:00 czasu polskiego")
    ap.add_argument("--day", help="z --schedule: konkretny dzień RRRR-MM-DD")
    ap.add_argument("--hour", help="z --schedule i --day: dokładna godzina GG:MM czasu polskiego (domyślnie 17:00)")
    ap.add_argument("--hashtags", nargs=2, metavar=("VIDEO_ID", "HASHTAGI"), help="podmień hashtagi w opisie wrzuconego filmu (bez #shorts)")
    ap.add_argument("--delete", metavar="VIDEO_ID", help="usuń film na zawsze (tylko na słowo Michała)")
    a = ap.parse_args()
    for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN"):
        if not os.environ.get(k):
            sys.exit(f"Brak sekretu {k}")
    if a.delete:
        delete(a.delete)
    elif a.hashtags:
        set_hashtags(*a.hashtags)
    elif a.schedule:
        print("SCHEDULED=" + schedule(a.schedule, a.day, a.hour))
    elif a.set_privacy:
        set_privacy(*a.set_privacy)
    elif a.story and a.video:
        upload(a.story, a.video)
    else:
        ap.error("podaj story i video albo --set-privacy")
