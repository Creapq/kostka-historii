"""Muzyka z ElevenLabs Music (własna, wygenerowana z opisu, bez cudzych nagrań).
usage: python eleven_music.py projects/<nazwa>
Czyta projects/<nazwa>/muzyka.json: {"plik": "audio/muzyka", "utwory": [{"nazwa", "sekundy", "prompt"}]}
(albo zamiast sekund i promptu "plan": {"chunks": [...]} = jeden utwór zmieniający się ze scenami, wzór: projects/nyos), zapisuje <plik>/<nazwa>.mp3.
Utwory, które już są na dysku, pomija (żeby drugi raz nie płacić). Wymaga ELEVENLABS_API_KEY."""
import json, os, sys, urllib.error, urllib.request
from pathlib import Path

MODELS = ["music_v2_5", "music_v2", "music_v1"]


def compose(prompt, seconds, model, plan=None):
    body = {"prompt": prompt, "music_length_ms": int(seconds * 1000), "model_id": model, "force_instrumental": True}
    if plan:  # jeden ciągły utwór, którego części mają długość scen filmu
        body = {"composition_plan": plan, "model_id": model}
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
        for m in (MODELS[:2] if u.get("plan") else MODELS):
            try:
                f.write_bytes(compose(u.get("prompt"), u.get("sekundy", 0), m, u.get("plan"))); print(f"{f}: {m}"); break
            except RuntimeError as e:
                print(f"[uwaga] {u['nazwa']} {m}: {e}", file=sys.stderr)
        else:
            failed.append(u["nazwa"])
    if failed:
        raise SystemExit("Nie powstały utwory: " + ", ".join(failed))


if __name__ == "__main__":
    main(sys.argv[1])
