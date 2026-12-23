"""Lektor z ElevenLabs + znaczniki czasu słów (zamiast nagrania i align.py).
usage: python eleven_narration.py projects/<name> [glos]
Zapisuje projects/<name>/audio/narration.wav i projects/<name>/words.json
(format jak align.py: {"speech_end": s, "words": [{"w", "t", "end"}]}, jedno słowo skryptu na wpis).
Wymaga ELEVENLABS_API_KEY. Głos: nazwa z listy PREMADE (Hubert, Karolina, Jakub, Mateusz, Vincent, Liam, ...) albo ID.

ŻYWY LEKTOR (Michał 22.12.2026: „ma tonować to, co mówi, a nie jednym ciągiem”):
- projects/<name>/lektor.txt = ten sam tekst co script.txt (te same słowa, te same linie) z reżyserią głosu dla
  modeli Eleven v4/v3: znaczniki [excited], [whispers], [curious], [laughs], [scared], [sarcastic], [shouts], [sighs]...,
  „…” = zawieszenie głosu, WIELKIE LITERY = słowo z naciskiem. Znacznik działa do następnego znacznika.
  Bez tego pliku skrypt sam dodaje proste znaczniki (auto_direct), ale ręczna reżyseria brzmi lepiej.
- modele po kolei: eleven_v4, eleven_v3, eleven_multilingual_v2 (ten ostatni nie zna znaczników, więc je wycinamy).
- po nagraniu pauzy są skracane do rytmu: ~0.10 s w zdaniu, ~0.24 s między zdaniami, ~0.55 s po „…”.
- tempo: gdy lektor mówi wolniej niż ~185 słów/min, nagranie jest przyspieszane (ffmpeg atempo, bez zmiany wysokości
  głosu, najwyżej 1.25x). Eleven v4 z emocjami sam z siebie mówi ok. 145 słów/min, a pole speed prawie nie działa.
voice.json (opcjonalny): model, stability, style, speed, tighten (false = nie skracaj pauz), wpm (cel tempa, 0 = bez zmian)."""
import base64, json, os, re, subprocess, sys, urllib.request, urllib.error
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dopasuj_slowa  # noqa: E402  (czasy słów dociągane do nagrania)
from jezyk import lang_of  # noqa: E402  (en/pl z projects/<nazwa>/jezyk.txt, domyślnie pl)

PREMADE = {"Liam": "TX3LPaxmHKxFdv7VOQHJ", "Brian": "nPczCjzI2devNBz1zQrb", "Adam": "pNInz6obpgDQGcFmaJgB",
           "Daniel": "onwK4e9ZLuTAKqWW03F9", "George": "JBFqnCBsd6RWkjm6tJpb",
           # Głosy z biblioteki (wybór Michała 21.12.2026), działają po ID bez dodawania do konta.
           "Hubert": "KhfdX4niDeMJpuDrWRaF", "Karolina": "RroFlTO0oC59Gs3J9NAd",
           # dołączone 22.12.2026 (kolejka: kolejka_glosow.py); Vincent to niemiecki lektor czytający po polsku
           "Jakub": "P2244jTXPnenPJjaAnTC", "Mateusz": "MM9TwXLP67IpAXY0UOGg", "Vincent": "18X2yBovneA0q06wd8E9"}


def call(vid, body):
    key = os.environ["ELEVENLABS_API_KEY"].strip()
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{vid}/with-timestamps?output_format=pcm_24000",
                                 data=json.dumps(body).encode(), method="POST",
                                 headers={"xi-api-key": key, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"ElevenLabs {e.code}: {e.read()[:300].decode('utf-8', 'replace')}") from None


TAG = re.compile(r"\[[^\]\n]*\]")
MODELS = ["eleven_v4", "eleven_v3", "eleven_multilingual_v2"]
norm = lambda w: re.sub(r"[^\w]", "", w).lower()


def strip_tags(t):
    return re.sub(r"\s+", " ", TAG.sub(" ", t)).strip()


def auto_direct(text):
    """prosta reżyseria, gdy nie ma lektor.txt: znacznik na zmianę nastroju, nigdy dwa razy ten sam pod rząd"""
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    out, last = [], None
    for i, l in enumerate(lines):
        quote = l[:1] in "„\"“"
        if i == 0: tag = "excited"
        elif i == len(lines) - 1: tag = "softly"
        elif quote and "!" in l: tag = "shouts"
        elif "!" in l: tag = "excited"
        elif "?" in l: tag = "curious"
        elif quote: tag = "playful"
        elif "…" in l or "..." in l: tag = "suspenseful"
        else: tag = ("snappy", "amused", "mischievously", "conversational")[i % 4]
        out.append((f"[{tag}] " if tag != last else "") + l); last = tag
    return "\n".join(out)


def directed_text(proj, script):
    f = proj / "lektor.txt"
    if not f.exists():
        return auto_direct(script)
    text = f.read_text(encoding="utf-8").strip()
    a, b = [norm(w) for w in script.split()], [norm(w) for w in strip_tags(text).split()]
    if a != b:
        k = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
        sys.exit(f"lektor.txt ma inne słowa niż script.txt (słowo {k + 1}: „{' '.join(a[k:k+3])}” / „{' '.join(b[k:k+3])}”). Zmieniaj tylko znaczniki [..], WIELKIE LITERY i interpunkcję.")
    return text


def words_from_alignment(al):
    """słowa z czasów znaków; znaki wewnątrz [znaczników] pomijamy"""
    words, cur, t0, t1, depth = [], "", None, None, 0
    for c, a, b in zip(al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]):
        if c == "[": depth += 1
        if depth or c.isspace():
            if cur: words.append((cur, t0, t1)); cur = ""
            if c == "]": depth = max(0, depth - 1)
            continue
        if not cur: t0 = a
        cur += c; t1 = b
    if cur: words.append((cur, t0, t1))
    return [w for w in words if norm(w[0])]


def tighten(pcm, words, directed, sr=24000):
    """skraca ciszę między słowami do rytmu opowieści i przesuwa czasy słów. Tnie tylko naprawdę ciche miejsca."""
    import numpy as np
    a = np.frombuffer(pcm, np.int16).astype(np.float32)
    hop = sr // 200
    n = len(a) // hop
    lev = np.sqrt((a[:n * hop].reshape(n, hop) ** 2).mean(axis=1) + 1e-6)
    quiet = lev < max(60.0, np.percentile(lev, 90) * 0.035)
    toks = strip_tags(directed).split()
    cuts = []
    first = max(0, int((words[0][1] - 0.04) * sr))
    if first > int(0.05 * sr): cuts.append((0, first))
    for i in range(len(words) - 1):
        end, start = words[i][2], words[i + 1][1]
        w = toks[i] if i < len(toks) else ""
        keep = 0.55 if re.search(r"(…|\.\.\.)[”\"»]?$", w) else 0.24 if re.search(r"[.!?:][”\"»]?,?$", w) else 0.15 if re.search(r"[,;][”\"»]?$", w) else 0.10
        lo, hi = max(0, int((end - 0.12) * 200)), min(n, int((start + 0.12) * 200))
        best, run = (0, 0), None
        for k in range(lo, hi + 1):
            q = k < hi and quiet[k]
            if q and run is None: run = k
            if not q and run is not None:
                if k - run > best[1] - best[0]: best = (run, k)
                run = None
        sil = (best[1] - best[0]) * hop / sr
        cut = sil - keep
        if cut < 0.03: continue
        mid = (best[0] + best[1]) * hop // 2; r = int(cut * sr)
        cuts.append((mid - r // 2, mid - r // 2 + r))
    out, pos, fade = [], 0, int(0.006 * sr)
    for c0, c1 in cuts:
        if c0 > pos:
            seg = a[pos:c0].copy(); f = min(fade, len(seg)); seg[-f:] *= np.linspace(1, 0, f); out.append(seg)
        pos = c1; f = min(fade, len(a) - pos); a = a.copy(); a[pos:pos + f] *= np.linspace(0, 1, f)
    out.append(a[pos:])
    def shift(t):
        s = t * sr; d = 0
        for c0, c1 in cuts:
            if s >= c1: d += c1 - c0
            elif s > c0: d += s - c0
        return (s - d) / sr
    return np.concatenate(out).astype(np.int16).tobytes(), [(w, shift(x), shift(y)) for w, x, y in words], sum(c1 - c0 for c0, c1 in cuts) / sr


def faster(wav, words, target):
    """przyspiesza gotowy narration.wav do tempa target (słów/min), najwyżej 1.25x; zwraca słowa z nowymi czasami i mnożnik"""
    wpm = len(words) / max(0.1, words[-1][2] - words[0][1]) * 60
    k = min(1.25, target / wpm) if target else 1.0
    if k < 1.03:
        return words, 1.0
    tmp = wav.with_suffix(".tempo.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav), "-af", f"atempo={k:.4f}", "-ar", "48000", str(tmp)], check=True)
    os.replace(tmp, wav)
    return [(w, a / k, b / k) for w, a, b in words], k


def main(proj, voice="Brian"):
    proj = Path(proj)
    script = (proj / "script.txt").read_text(encoding="utf-8").strip()
    directed = directed_text(proj, script)
    vid = PREMADE.get(voice, voice)
    cfg = json.loads((proj / "voice.json").read_text()) if (proj / "voice.json").exists() else {}
    script_words = script.split()
    res, model, words, errs = None, None, [], []
    models = MODELS if "model" not in cfg else [cfg["model"]] + [m for m in MODELS if m != cfg["model"]]
    for m in models:
        tagged = m != "eleven_multilingual_v2"
        text = directed if tagged else strip_tags(directed)
        # modele v3/v4 przyjmują czasem tylko „skokową” stabilność, dlatego druga próba z 0.5
        for stab in dict.fromkeys([cfg.get("stability", 0.35), 0.5]):
            body = {"text": text, "model_id": m, "language_code": lang_of(proj),
                    "voice_settings": {"stability": stab, "similarity_boost": 0.8, "style": cfg.get("style", 0.45), "speed": cfg.get("speed", 1.12)}}
            try:
                r = call(vid, body)
            except RuntimeError as e:
                errs.append(f"{m} (stability {stab}): {e}"); print(f"[uwaga] {errs[-1]}", file=sys.stderr); continue
            al = r.get("alignment") or r.get("normalized_alignment")
            ws = words_from_alignment(al) if al else []
            if len(ws) != len(script_words) and r.get("normalized_alignment"):
                ws = words_from_alignment(r["normalized_alignment"])
            if len(ws) == len(script_words):
                res, model, words = r, m, ws; break
            errs.append(f"{m}: {len(ws)} słów w dopasowaniu, {len(script_words)} w skrypcie"); print(f"[uwaga] {errs[-1]}", file=sys.stderr)
            break
        if res: break
    if not res:
        raise SystemExit("Lektor się nie nagrał:\n" + "\n".join(errs))
    pcm, cut = base64.b64decode(res["audio_base64"]), 0.0
    if cfg.get("tighten", True):
        pcm, words, cut = tighten(pcm, words, directed)
    (proj / "audio").mkdir(exist_ok=True)
    raw = proj / "audio" / "narration.pcm"
    raw.write_bytes(pcm)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "s16le", "-ar", "24000", "-ac", "1", "-i", str(raw),
                    "-ar", "48000", str(proj / "audio" / "narration.wav")], check=True)
    raw.unlink()
    words, tempo = faster(proj / "audio" / "narration.wav", words, cfg.get("wpm", 185))
    # słowa pisane WIELKIMI LITERAMI w lektor.txt = słowa z naciskiem (napisy pokazują je na żółto)
    dw = strip_tags(directed).split()
    out = [{"w": sw, "t": round(w[1], 3), "end": round(w[2], 3), **({"emph": True} if len(norm(d)) > 1 and d.upper() == d and any(ch.isalpha() for ch in d) else {})}
           for sw, w, d in zip(script_words, words, dw)]
    # czasy z ElevenLabs odjeżdżają od głosu; dociągnij je do ciszy w gotowym nagraniu
    out, fix, n, total = dopasuj_slowa.apply(proj / "audio" / "narration.wav", out)
    print(f"czasy słów: dopasowane {n} z {total} przerw, największa poprawka {fix:.2f} s")
    speech_end = out[-1]["end"] if out else 0
    (proj / "words.json").write_text(json.dumps({"speech_end": round(speech_end, 3), "model": model, "words": out}, ensure_ascii=False, indent=1),
                                     encoding="utf-8")
    print(f"lektor {voice} ({model}, {lang_of(proj)}): {len(out)} słów, {speech_end:.1f} s, {len(out) / max(speech_end, 1) * 60:.0f} słów/min, wycięte pauzy {cut:.1f} s, przyspieszenie {tempo:.2f}x")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "Brian")
