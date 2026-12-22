"""Szuka głosów w bibliotece ElevenLabs (Voice Library) i nagrywa polskie próbki najlepszych.
Michał pisze zwykłym zdaniem, jaki głos chce; Claude zamienia to na frazy i filtry poniżej.

usage: python szukaj_glosu.py "deep mysterious;tajemniczy;narrator" --plec male --wiek middle_aged --probki 4 --out ../probki-glosow/szukanie
Frazy (po średniku) szukane są osobno i łączone; głos pasujący do większej liczby fraz jest wyżej.
Pusta fraza = same filtry. Filtry: --jezyk pl|en|..., --plec male|female|neutral, --wiek young|middle_aged|old,
--zastosowanie narrative_story|characters_animation|social_media|conversational|entertainment_tv|...
--id ID1,ID2 = pomiń szukanie i nagraj próbki tych głosów.
Zapisuje w --out: wyniki.json, README.md i próbki <nazwa>_<id>.mp3.
Wymaga ELEVENLABS_API_KEY z uprawnieniem Voices: Read (voices_read); bez niego API odrzuca frazy i filtry (401).
Wybrany głos: ID do studio/nastepny_glos.txt (jeden film) albo do PREMADE w eleven_narration.py (na stałe)."""
import argparse, json, os, re, sys, unicodedata, urllib.error, urllib.parse, urllib.request
from pathlib import Path

API = "https://api.elevenlabs.io/v1"
TEKST = {"pl": "[excited] Czekaj, CO? Ten guzik był tu od zawsze… [whispers] a nikt nigdy go nie nacisnął. [curious] Więc jak myślisz, co zrobiłem?",
         "en": "[excited] Wait, WHAT? That button had always been there… [whispers] and nobody had ever pressed it. [curious] So what do you think I did?"}
MODELE = ["eleven_v4", "eleven_v3", "eleven_multilingual_v2"]
POLA = ["voice_id", "name", "gender", "age", "accent", "descriptive", "use_case", "category", "language", "description",
        "preview_url", "cloned_by_count", "notice_period"]


def zapytaj(sciezka, body=None):
    naglowki = {"Content-Type": "application/json"}
    klucz = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    if klucz:
        naglowki["xi-api-key"] = klucz
    req = urllib.request.Request(API + sciezka, data=None if body is None else json.dumps(body).encode(), headers=naglowki)
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            return r.read()
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"ElevenLabs {e.code} na {sciezka.split('?')[0]}: {e.read()[:300].decode('utf-8', 'replace')}") from None


def szukaj(frazy, filtry, ile=30):
    """łączy wyniki wszystkich fraz; kolejność: liczba trafionych fraz, potem popularność"""
    glosy, trafienia, bledy = {}, {}, []
    for f in frazy:
        q = {k: v for k, v in {**filtry, "search": f, "page_size": ile}.items() if v}
        try:
            wynik = json.loads(zapytaj("/shared-voices?" + urllib.parse.urlencode(q)))["voices"]
        except RuntimeError as e:
            bledy.append(str(e)); print(f"[uwaga] „{f}”: {e}", file=sys.stderr); continue
        print(f"„{f or '(same filtry)'}”: {len(wynik)} głosów")
        for v in wynik:
            glosy[v["voice_id"]] = v
            trafienia.setdefault(v["voice_id"], []).append(f)
    if bledy and len(bledy) == len(frazy):
        sys.exit("Szukanie się nie udało:\n" + "\n".join(bledy))
    out = [{**{k: v.get(k) for k in POLA}, "frazy": trafienia[i]} for i, v in glosy.items()]
    return sorted(out, key=lambda v: (-len(v["frazy"]), -(v["cloned_by_count"] or 0)))


def nagraj(vid, plik, jezyk):
    """próbka tym samym modelem i ustawieniami co lektor w filmach (eleven_narration.py)"""
    bledy = []
    for m in MODELE:
        t = TEKST.get(jezyk, TEKST["pl"])
        if m == "eleven_multilingual_v2":
            t = re.sub(r"\s*\[[^\]]*\]\s*", " ", t).strip()
        for stab in (0.35, 0.5):
            body = {"text": t, "model_id": m, "language_code": jezyk,
                    "voice_settings": {"stability": stab, "similarity_boost": 0.8, "style": 0.45, "speed": 1.12}}
            if m == "eleven_multilingual_v2":
                body.pop("language_code")
            try:
                plik.write_bytes(zapytaj(f"/text-to-speech/{vid}?output_format=mp3_44100_128", body))
                return m
            except RuntimeError as e:
                bledy.append(f"{m}: {e}")
    raise RuntimeError(" | ".join(bledy))


def slug(s):
    s = unicodedata.normalize("NFKD", (s or "glos").replace("ł", "l").replace("Ł", "L")).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:30] or "glos"


def main():
    a = argparse.ArgumentParser()
    a.add_argument("frazy", nargs="?", default="")
    a.add_argument("--jezyk", default="pl"); a.add_argument("--plec", default=""); a.add_argument("--wiek", default="")
    a.add_argument("--zastosowanie", default=""); a.add_argument("--id", default="")
    a.add_argument("--probki", type=int, default=4); a.add_argument("--out", default="szukanie-glosu")
    a = a.parse_args()
    ids = [i.strip() for i in a.id.split(",") if i.strip()]
    if any(not re.fullmatch(r"[A-Za-z0-9]{10,40}", i) for i in ids):
        sys.exit("Złe ID głosu")
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    for stary in out.glob("*.mp3"):
        stary.unlink()
    if ids:
        wyniki = [{**dict.fromkeys(POLA), "voice_id": i, "name": i, "frazy": []} for i in ids]
    else:
        frazy = list(dict.fromkeys(f.strip() for f in a.frazy.split(";"))) or [""]
        wyniki = szukaj(frazy, {"language": a.jezyk, "gender": a.plec, "age": a.wiek, "use_cases": a.zastosowanie})
    if not wyniki:
        sys.exit("Nic nie znaleziono; spróbuj innych fraz albo mniej filtrów.")
    do_nagrania = wyniki if ids else wyniki[:max(0, a.probki)]
    nagrane = 0
    if os.environ.get("ELEVENLABS_API_KEY", "").strip():
        for v in do_nagrania:
            plik = out / f"{slug(v['name'])}_{v['voice_id']}.mp3"
            try:
                v["model"] = nagraj(v["voice_id"], plik, a.jezyk); v["probka"] = plik.name; nagrane += 1
            except RuntimeError as e:
                print(f"[uwaga] próbka {v['name']}: {e}", file=sys.stderr)
        if do_nagrania and not nagrane:
            sys.exit("Żadna próbka się nie nagrała.")
    (out / "wyniki.json").write_text(json.dumps(wyniki, ensure_ascii=False, indent=1), encoding="utf-8")
    md = [f"# Szukanie głosu: {a.frazy or a.id or '(same filtry)'}", ""]
    for v in wyniki:
        cechy = ", ".join(str(v[k]) for k in ("gender", "age", "accent", "descriptive", "use_case") if v[k])
        proba = f" · [próbka]({v['probka']})" if v.get("probka") else ""
        md.append(f"- **{v['name']}** `{v['voice_id']}` ({cechy}){proba}")
    (out / "README.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md)); print(f"{len(wyniki)} głosów, {nagrane} próbek w {out}")


if __name__ == "__main__":
    main()
