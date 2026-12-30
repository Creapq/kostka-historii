"""Muzyka z ElevenLabs Music (własna, wygenerowana z opisu, bez cudzych nagrań).
usage: python eleven_music.py projects/<nazwa>
Czyta projects/<nazwa>/muzyka.json: {"plik": "audio/muzyka", "utwory": [{"nazwa", "sekundy", "prompt"}]}, zapisuje <plik>/<nazwa>.mp3.
Utwory, które już są na dysku, pomija (żeby drugi raz nie płacić). Wymaga ELEVENLABS_API_KEY."""
import json, os, sys, urllib.error, urllib.request
from pathlib import Path

MODELS = ["music_v2_5", "music_v2", "music_v1"]


def compose(prompt, seconds, model):
    body = {"prompt": prompt, "music_length_ms": int(seconds * 1000), "model_id": model, "force_instrumental": True}
    req = urllib.request.Request("https://api.elevenlabs.io/v1/music", data=json.dumps(body).encode(), method="POST",
                                 headers={"xi-api-key": os.environ["ELEVENLABS_API_KEY"].strip(), "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            return r.read()
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"ElevenLabs {e.code}: {e.read()[:400].decode('utf-8', 'replace')}") from None


def main(proj):
    proj = Path(proj)
    cfg = json.loads((proj / "muzyka.json").read_text(encoding="utf-8"))
    out = proj / cfg.get("plik", "audio/muzyka")
    out.mkdir(parents=True, exist_ok=True)
    failed = []
    for u in cfg["utwory"]:
        f = out / f"{u['nazwa']}.mp3"
        if f.exists():
            print("jest:", f); continue
        for m in MODELS:
            try:
                f.write_bytes(compose(u["prompt"], u["sekundy"], m)); print(f"{f}: {m}"); break
            except RuntimeError as e:
                print(f"[uwaga] {u['nazwa']} {m}: {e}", file=sys.stderr)
        else:
            failed.append(u["nazwa"])
    # efekty dźwiękowe z opisu (ElevenLabs Sound Effects): "efekty": [{"nazwa","sekundy","prompt"}] -> audio/efekty/*.mp3
    ef = proj / "audio" / "efekty"
    for u in cfg.get("efekty", []):
        f = ef / f"{u['nazwa']}.mp3"
        if f.exists(): continue
        ef.mkdir(parents=True, exist_ok=True)
        body = {"text": u["prompt"], "duration_seconds": u["sekundy"], "prompt_influence": 0.5}
        req = urllib.request.Request("https://api.elevenlabs.io/v1/sound-generation", data=json.dumps(body).encode(), method="POST",
                                     headers={"xi-api-key": os.environ["ELEVENLABS_API_KEY"].strip(), "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                f.write_bytes(r.read()); print("efekt:", f)
        except urllib.error.HTTPError as e:
            print(f"[uwaga] efekt {u['nazwa']}: {e.code} {e.read()[:300]}", file=sys.stderr)
    if failed:
        raise SystemExit("Nie powstały utwory: " + ", ".join(failed))


if __name__ == "__main__":
    main(sys.argv[1])
