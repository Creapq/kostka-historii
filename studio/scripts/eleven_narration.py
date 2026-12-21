"""Lektor z ElevenLabs + znaczniki czasu słów (zamiast nagrania i align.py).
usage: python eleven_narration.py projects/<name> [glos]
Zapisuje projects/<name>/audio/narration.wav i projects/<name>/words.json
(format jak align.py: {"speech_end": s, "words": [{"w", "t", "end"}]}, jedno słowo skryptu na wpis).
Wymaga ELEVENLABS_API_KEY. Głos: nazwa z listy PREMADE (Hubert, Karolina, Liam, Brian, ...) albo ID."""
import base64, json, os, re, subprocess, sys, urllib.request, urllib.error
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from jezyk import lang_of  # noqa: E402  (en/pl z projects/<nazwa>/jezyk.txt, domyślnie pl)

PREMADE = {"Liam": "TX3LPaxmHKxFdv7VOQHJ", "Brian": "nPczCjzI2devNBz1zQrb", "Adam": "pNInz6obpgDQGcFmaJgB",
           "Daniel": "onwK4e9ZLuTAKqWW03F9", "George": "JBFqnCBsd6RWkjm6tJpb",
           # Głosy z biblioteki (wybór Michała 21.12.2026), działają po ID bez dodawania do konta.
           "Hubert": "KhfdX4niDeMJpuDrWRaF", "Karolina": "RroFlTO0oC59Gs3J9NAd"}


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


def main(proj, voice="Brian"):
    proj = Path(proj)
    text = (proj / "script.txt").read_text(encoding="utf-8").strip()
    spoken = re.sub(r"\s*\n\s*", " ", text)
    vid = PREMADE.get(voice, voice)
    cfg = json.loads((proj / "voice.json").read_text()) if (proj / "voice.json").exists() else {}
    body = {"text": spoken, "model_id": cfg.get("model", "eleven_multilingual_v2"), "language_code": lang_of(proj),
            "voice_settings": {"stability": cfg.get("stability", 0.45), "similarity_boost": 0.8,
                               "style": cfg.get("style", 0.3), "speed": cfg.get("speed", 1.08)}}
    try:
        res = call(vid, body)
    except RuntimeError as e:
        if body["model_id"] == "eleven_multilingual_v2":
            raise
        print(f"[uwaga] {e}; próbuję eleven_multilingual_v2", file=sys.stderr)
        body["model_id"] = "eleven_multilingual_v2"
        res = call(vid, body)
    pcm = base64.b64decode(res["audio_base64"])
    al = res.get("normalized_alignment") or res["alignment"]
    chars, st, en = al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]
    (proj / "audio").mkdir(exist_ok=True)
    raw = proj / "audio" / "narration.pcm"
    raw.write_bytes(pcm)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "s16le", "-ar", "24000", "-ac", "1", "-i", str(raw),
                    "-ar", "48000", str(proj / "audio" / "narration.wav")], check=True)
    raw.unlink()
    # słowa z czasów znaków: kolejne niepuste ciągi znaków w tekście mówionym
    words, cur, t0, t1 = [], "", None, None
    for c, a, b in zip(chars, st, en):
        if c.isspace():
            if cur:
                words.append((cur, t0, t1)); cur = ""
            continue
        if not cur:
            t0 = a
        cur += c; t1 = b
    if cur:
        words.append((cur, t0, t1))
    script_words = spoken.split()
    if len(words) != len(script_words):
        print(f"[uwaga] {len(words)} słów w dopasowaniu, {len(script_words)} w skrypcie", file=sys.stderr)
    out = [{"w": sw, "t": round(w[1], 3), "end": round(w[2], 3)} for sw, w in zip(script_words, words)]
    speech_end = out[-1]["end"] if out else 0
    (proj / "words.json").write_text(json.dumps({"speech_end": round(speech_end, 3), "words": out}, ensure_ascii=False, indent=1),
                                     encoding="utf-8")
    print(f"lektor {voice} ({body['language_code']}): {len(out)} słów, {speech_end:.1f} s, {len(spoken)} znaków")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "Brian")
