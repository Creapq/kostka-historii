"""Wrzuca na TikToka (przez Buffera) Shorty, które wychodzą na YouTube.

Michał 23.12.2026: każdy Short z YouTube leci od razu też na TikToka, z zachętą do kanału YT i hashtagami.
Uruchamia to .github/workflows/tiktok.yml co kwadrans i po każdej publikacji:
  - film publiczny na YT, jeszcze nie na TikToku   -> wrzutka od razu,
  - film z publishAt w ciągu najbliższej godziny   -> zaplanowany w Bufferze na tę samą minutę,
  - starsze zaległości                             -> po jednym na przebieg, od najstarszego.
Stan filmu jest w studio/projects/<p>/tiktok.json. Plik trafia do repo PRZED wrzutką, więc awaria w połowie
nie zrobi dubla. Ponowna próba po błędzie: usuń tiktok.json albo uruchom workflow z project=<p>.
"""
import argparse
import base64
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import requests

from kostka.upload import GENERIC_SHORTS_TAGS, video_language, youtube

ROOT = Path("studio/projects")
API = "https://api.buffer.com"
UPLOADS = "https://uploads.buffer.com/uploads"
MAX_TAGS = 5  # TikTok przyjmuje najwyżej 5 hashtagów w opisie
MAX_BYTES = 95 * 1024 * 1024  # Buffer: do 100 MB w jednym żądaniu
AHEAD = timedelta(minutes=60)
FRESH = timedelta(hours=6)
# Filmy sprzed „W tym mieście każdy ma myśli nad głową”: Michał ich na TikToku nie chciał.
SKIP = {"echo", "guzik", "newton"}
REACH = {"pl": ["dlaciebie", "fyp"], "en": ["fyp", "foryou"]}
CTA = {
    "pl": [
        "👉 Więcej takich historii na YouTube: „{name}” ({handle}). Wpadaj!",
        "🔔 Nowe historie najpierw na YouTube, szukaj kanału „{name}” ({handle})!",
        "▶️ Cały kanał czeka na YouTube: „{name}” ({handle}). Zasubskrybuj!",
    ],
    "en": ["👉 More stories like this on YouTube: “{name}” ({handle}). Come and subscribe!"],
}


class BufferError(RuntimeError):
    pass


# ---------- opis ----------

def hashtags(yt, lang):
    """3 hashtagi z tematu + 2 zasięgowe, razem najwyżej 5."""
    desc = [t.lower() for t in re.findall(r"#(\w+)", yt.get("description", ""))]
    words = [t.lower() for t in yt.get("tags", []) if re.fullmatch(r"\w+", t)]
    generic = {"animacja", "animation", "historia", "historyjka", "opowieść"}
    seen, topic = set(GENERIC_SHORTS_TAGS), []
    for t in [t for t in desc + words if t not in generic] + [t for t in desc + words if t in generic]:
        if t not in seen:
            seen.add(t)
            topic.append(t)
    reach = REACH[lang]
    return ["#" + t for t in topic[:MAX_TAGS - len(reach)] + reach]


def caption(yt, lang, name, handle, key):
    title = re.sub(r"\s*#\w+", "", yt["title"]).strip()
    teaser = re.sub(r"\s*#\w+", "", yt.get("description", "").split("\n\n")[0]).strip()
    variants = CTA[lang]
    cta = variants[int(hashlib.sha256(key.encode()).hexdigest(), 16) % len(variants)].format(name=name, handle=handle)
    return "\n\n".join(x for x in (title, teaser, cta, " ".join(hashtags(yt, lang))) if x)


# ---------- wybór filmów ----------

def parse(ts):
    return datetime.fromisoformat(ts.replace("Z", "+00:00"))


def choose(videos, now):
    """videos: [(projekt, status YT, publishedAt)] bez tiktok.json -> [(projekt, dueAt albo None)]"""
    due, fresh, old = [], [], []
    for proj, st, published in videos:
        if st.get("privacyStatus") == "public":
            (fresh if now - parse(published) < FRESH else old).append((parse(published), proj))
        elif st.get("publishAt"):
            at = parse(st["publishAt"])
            if now + timedelta(minutes=2) < at <= now + AHEAD:
                due.append((at, proj))
    out = [(p, at) for at, p in sorted(due)] + [(p, None) for _, p in sorted(fresh)]
    return out + [(p, None) for _, p in sorted(old)[:1]]


# ---------- Buffer ----------

class Buffer:
    def __init__(self, key):
        self.auth = {"Authorization": f"Bearer {key}"}
        self.org = self.channel = None

    def gql(self, query, **variables):
        r = requests.post(API, headers=self.auth, json={"query": query, "variables": variables}, timeout=60)
        try:
            data = r.json()
        except ValueError:
            raise BufferError(f"Buffer HTTP {r.status_code}: {r.text[:300]}") from None
        if data.get("errors") or not data.get("data"):
            raise BufferError(f"Buffer HTTP {r.status_code}: {json.dumps(data.get('errors') or data, ensure_ascii=False)[:500]}")
        return data["data"]

    def connect(self):
        found = []
        for org in self.gql("{ account { organizations { id } } }")["account"]["organizations"]:
            chans = self.gql("query($i: ChannelsInput!) { channels(input: $i) { id name service isDisconnected } }",
                             i={"organizationId": org["id"]})["channels"]
            found += [(org["id"], c) for c in chans if c["service"].lower() == "tiktok"]
        if len(found) != 1:
            raise BufferError(f"W Bufferze powinien być dokładnie jeden kanał TikTok, jest {len(found)}")
        self.org, ch = found[0]
        if ch["isDisconnected"]:
            raise BufferError("Buffer stracił połączenie z TikTokiem, trzeba je odnowić w Bufferze")
        self.channel = ch["id"]
        return ch["name"]

    def upload(self, path):
        def b64(s):
            return base64.b64encode(s.encode()).decode()
        for attempt in range(3):
            with open(path, "rb") as f:
                try:
                    r = requests.post(UPLOADS, data=f, timeout=600, headers={
                        **self.auth, "Tus-Resumable": "1.0.0", "Content-Type": "application/offset+octet-stream",
                        "Upload-Length": str(path.stat().st_size),
                        "Upload-Metadata": f"filename {b64(path.name)},organizationId {b64(self.org)}"})
                except requests.RequestException as e:
                    err = str(e)
                else:
                    if r.status_code == 201:
                        return r.json()["id"]
                    err = f"HTTP {r.status_code}: {r.text[:300]}"
                    if r.status_code < 500 and r.status_code != 429:
                        break
            time.sleep(20 * (attempt + 1))
        raise BufferError(f"Wysyłka pliku do Buffera nie udała się: {err}")

    def create_post(self, text, asset, due):
        inp = {
            "channelId": self.channel, "text": text, "schedulingType": "automatic", "needsApproval": False,
            "mode": "customScheduled" if due else "shareNow",
            "assets": [{"video": {"id": asset}}],
            "metadata": {"tiktok": {"isAiGenerated": True}},
        }
        if due:
            inp["dueAt"] = due.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")
        res = self.gql("""mutation($i: CreatePostInput!) { createPost(input: $i) { __typename
            ... on PostActionSuccess { post { id status } } ... on MutationError { message } } }""", i=inp)["createPost"]
        if "post" not in res:
            raise BufferError(f"Buffer odrzucił post: {res.get('message') or res['__typename']}")
        return res["post"]

    def post(self, post_id):
        return self.gql("query($i: PostInput!) { post(input: $i) { id status externalLink error { message } } }",
                        i={"id": post_id})["post"]


# ---------- plik filmu i stan w repo ----------

def fetch_video(proj, tmp):
    """Dokładnie ten plik, który przeszedł kontrolę i poszedł na YouTube (artefakt renderu, trzymany 14 dni)."""
    prev = ROOT / proj / "preview"
    run_id = str(json.loads((prev / "podglad.json").read_text(encoding="utf-8"))["run_id"])
    want = json.loads((prev / "kontrola.json").read_text(encoding="utf-8")).get("video_sha256")
    subprocess.run(["gh", "run", "download", run_id, "-n", f"video-{proj}", "-D", str(tmp)], check=True)
    path = Path(tmp) / "video.mp4"
    got = hashlib.sha256(path.read_bytes()).hexdigest()
    if want and got != want:
        raise RuntimeError(f"Plik {proj} różni się od sprawdzonego ({got[:8]} zamiast {want[:8]})")
    if path.stat().st_size > MAX_BYTES:
        subprocess.run("sudo apt-get update -qq && sudo apt-get install -y -qq ffmpeg", shell=True, check=True)
        small = path.with_name("video_mniejszy.mp4")
        secs = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)]))
        kbps = int(MAX_BYTES * 8 * 0.93 / 1000 / secs) - 192
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(path), "-c:v", "libx264", "-preset", "medium", "-b:v", f"{kbps}k",
                        "-maxrate", f"{kbps}k", "-bufsize", f"{kbps * 2}k", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                        "-movflags", "+faststart", str(small)], check=True)
        path = small
    return path


def git(*args, check=True):
    return subprocess.run(["git", *args], check=check)


def save(proj, state):
    """Zapisuje i wypycha stan; bez udanego push nie wolno wrzucać (groziłby dubel)."""
    f = ROOT / proj / "tiktok.json"
    f.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    git("add", str(f))
    if git("diff", "--cached", "--quiet", check=False).returncode == 0:
        return
    git("commit", "-q", "-m", f"TikTok {proj}: {state['status']} [skip ci]")
    for i in range(5):
        if git("pull", "--rebase", "-q", check=False).returncode == 0 and git("push", "-q", check=False).returncode == 0:
            return
        time.sleep(5 * (i + 1))
    raise RuntimeError(f"Nie udało się zapisać stanu {proj} w repo")


def refresh(buf, proj, state, wait=0):
    """Sprawdza w Bufferze, czy post naprawdę wyszedł. Zwraca False, gdy TikTok go odrzucił."""
    end = time.time() + wait
    while True:
        p = buf.post(state["post_id"])
        if p["status"] in ("sent", "error") or time.time() >= end:
            break
        time.sleep(15)
    if p["status"] == "sent":
        state.update(status="opublikowany", url=p.get("externalLink"))
    elif p["status"] == "error":
        state.update(status="błąd", blad=(p.get("error") or {}).get("message", "nieznany"))
    save(proj, state)
    print(f"{proj}: {state['status']} {state.get('url') or state.get('blad') or ''}")
    return p["status"] != "error"


def publish(buf, proj, due, name, handle):
    state = {"status": "w trakcie"}
    save(proj, state)
    try:
        yt = json.loads((ROOT / proj / "youtube.json").read_text(encoding="utf-8"))
        text = caption(yt, video_language(yt, ROOT / proj), name, handle, proj)
        with tempfile.TemporaryDirectory() as tmp:
            asset = buf.upload(fetch_video(proj, tmp))
        if due and due < datetime.now(timezone.utc) + timedelta(minutes=1):
            due = None  # pobieranie trwało za długo, termin właśnie minął
        post = buf.create_post(text, asset, due)
    except Exception as e:
        state.update(status="błąd", blad=str(e)[:500])
        save(proj, state)
        print(f"::error::{proj}: {e}")
        return False
    state.update(status="zaplanowany" if due else "wysłany", post_id=post["id"], opis=text)
    if due:
        state["termin"] = due.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    save(proj, state)
    print(f"{proj}: {state['status']} {state.get('termin', '')}")
    try:
        return True if due else refresh(buf, proj, state, wait=300)
    except BufferError as e:  # post jest już w Bufferze; stan sprawdzi następny przebieg
        print(f"::warning::{proj}: {e}")
        return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", default="", help="tylko ten film, także prywatny na YouTube; ponawia też po błędzie")
    ap.add_argument("--dry-run", action="store_true", help="pokaż wybór i opisy, nic nie wrzucaj")
    a = ap.parse_args()
    key = os.environ.get("BUFFER_API_KEY", "").strip()
    if not key and not a.dry_run:
        print("::notice::Brak sekretu BUFFER_API_KEY, nic nie wrzucam")
        return 0
    if a.project and not (re.fullmatch(r"[A-Za-z0-9_-]+", a.project) and (ROOT / a.project / "uploaded.json").exists()):
        sys.exit(f"Nie ma wrzuconego filmu {a.project!r}")

    todo, waiting = {}, []
    for f in sorted(ROOT.glob("*/uploaded.json")):
        proj, tt = f.parent.name, f.parent / "tiktok.json"
        state = json.loads(tt.read_text(encoding="utf-8")) if tt.exists() else None
        if state and state["status"] in ("zaplanowany", "wysłany"):
            waiting.append((proj, state))
        elif a.project == proj and (not state or state["status"] in ("błąd", "w trakcie")):
            todo[json.loads(f.read_text(encoding="utf-8"))["video_id"]] = proj
        elif not a.project and not state and proj not in SKIP:
            todo[json.loads(f.read_text(encoding="utf-8"))["video_id"]] = proj
    if not todo and not waiting:
        print("Nic do zrobienia")
        return 0

    yt = youtube()
    ch = yt.channels().list(part="snippet", mine=True).execute()["items"][0]["snippet"]
    name, handle = ch["title"], ch.get("customUrl", "")
    videos, ids = [], list(todo)
    for i in range(0, len(ids), 50):
        for v in yt.videos().list(part="snippet,status", id=",".join(ids[i:i + 50])).execute().get("items", []):
            videos.append((todo[v["id"]], v["status"], v["snippet"]["publishedAt"]))
    now = datetime.now(timezone.utc)
    if a.project:  # wprost wskazany film leci nawet wtedy, gdy na YouTube jest prywatny (ale nie przed swoim terminem)
        early = [p for p, st, _ in videos if st.get("publishAt") and parse(st["publishAt"]) > now]
        chosen = choose(videos, now) if early else [(p, None) for p, _, _ in videos]
    else:
        chosen = choose(videos, now)
    print("Czekają:", [(p, s["privacyStatus"], s.get("publishAt")) for p, s, _ in videos], "| teraz:", [p for p, _ in chosen])
    if a.dry_run:
        for proj, _, _ in videos:
            y = json.loads((ROOT / proj / "youtube.json").read_text(encoding="utf-8"))
            print(f"--- {proj}\n{caption(y, video_language(y, ROOT / proj), name, handle, proj)}")
        return 0

    waiting = [(p, s) for p, s in waiting if "termin" not in s or parse(s["termin"]) < now]
    if not chosen and not waiting:
        return 0
    buf = Buffer(key)
    print("TikTok:", buf.connect())
    ok = True
    for proj, state in waiting:
        ok &= refresh(buf, proj, state)
    for proj, due in chosen:
        ok &= publish(buf, proj, due, name, handle)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
