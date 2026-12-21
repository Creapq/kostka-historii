"""Etap 1: lektor (Piper) dla każdego zdania + plan ujęć (plan.json) + tekstury twarzy."""
import argparse
import array
import json
import os
import re
import subprocess
import sys
import wave
from pathlib import Path

from . import faces

FPS = 24
VOICES_DIR = Path(os.environ.get("PIPER_VOICES", "voices"))
_voices = {}


ELEVEN_URL = "https://api.elevenlabs.io/v1"
_eleven_voice_cache = {}


def _eleven_req(path, body=None):
    import urllib.request, urllib.error
    key = os.environ["ELEVENLABS_API_KEY"].strip()
    req = urllib.request.Request(ELEVEN_URL + path, data=json.dumps(body).encode() if body is not None else None,
                                 headers={"xi-api-key": key, "Content-Type": "application/json"},
                                 method="POST" if body is not None else "GET")
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return r.read()
    except urllib.error.HTTPError as e:
        detail = e.read()[:400].decode("utf-8", "replace")
        raise RuntimeError(f"ElevenLabs {e.code} na {path.split('?')[0]}: {detail}") from None


# Gotowe głosy ElevenLabs (premade) - zapas, gdy klucz nie ma uprawnienia do listy głosów.
ELEVEN_PREMADE = {
    "Liam": "TX3LPaxmHKxFdv7VOQHJ", "Adam": "pNInz6obpgDQGcFmaJgB", "Brian": "nPczCjzI2devNBz1zQrb",
    "George": "JBFqnCBsd6RWkjm6tJpb", "Daniel": "onwK4e9ZLuTAKqWW03F9", "Charlie": "IKne3meq5aSn9XLyUdCD",
    "Callum": "N2lVS1w4EtoT3dr4eOWO", "Will": "bIHbv24MWmeRgasZH58o", "Eric": "cjVigY5qzO86Huf0OWal",
    "Chris": "iP95p4xoKVk53GoZ742B", "River": "SAz9YHcvj6GT2YYXdXww", "Sarah": "EXAVITQu4vr4xnSDxMaL",
    "Laura": "FGY2WhTYpPnrIDTdsKQ5", "Jessica": "cgSgspJ2msm6clMCkdW9", "Matilda": "XrExE9yKIg1WjnnlVkGX",
    "Alice": "Xb7hH8MSUJpSbSDYk0k2", "Lily": "pFZP5JQG7iQjIQuC4Bku", "Bill": "pqHfZKP75CvOlQylNhV4",
}


_eleven_voices_list = []


def eleven_voices():
    if _eleven_voices_list:
        return _eleven_voices_list
    try:
        vs = json.loads(_eleven_req("/voices"))["voices"]
    except Exception as e:
        print(f"[uwaga] nie mogę pobrać listy głosów ({e}), używam wbudowanej", file=sys.stderr)
        vs = [{"voice_id": v, "name": n, "category": "premade"} for n, v in ELEVEN_PREMADE.items()]
    _eleven_voices_list.extend(vs)
    return vs


def eleven_voice_id(name_or_id):
    """Przyjmuje nazwę głosu (np. 'Liam') albo jego ID."""
    if name_or_id in _eleven_voice_cache:
        return _eleven_voice_cache[name_or_id]
    voices = eleven_voices()
    vid = None
    for v in voices:
        if name_or_id in (v["voice_id"], v["name"]) or v["name"].lower().startswith(name_or_id.lower()):
            vid = v["voice_id"]; break
    if not vid:
        if len(name_or_id) >= 18:
            vid = name_or_id  # wygląda na ID głosu z biblioteki
        else:
            vid = voices[0]["voice_id"]
            print(f"[uwaga] nie znalazłem głosu {name_or_id}, biorę {voices[0]['name']}", file=sys.stderr)
    _eleven_voice_cache[name_or_id] = vid
    return vid


def tts_eleven(text, out_wav, cfg, prev_text=None, next_text=None):
    vid = eleven_voice_id(cfg.get("voice", "Liam"))
    model = cfg.get("model", "eleven_v3")
    body = {"text": text, "model_id": model, "language_code": cfg.get("language", "pl"),
            "voice_settings": {"stability": cfg.get("stability", 0.4), "similarity_boost": 0.8,
                               "style": cfg.get("style", 0.35), "speed": cfg.get("speed", 1.05)}}
    if model != "eleven_v3":
        if prev_text:
            body["previous_text"] = prev_text
        if next_text:
            body["next_text"] = next_text
    try:
        pcm = _eleven_req(f"/text-to-speech/{vid}?output_format=pcm_24000", body)
    except Exception as e:  # np. model niedostępny -> v2
        if model == "eleven_multilingual_v2":
            raise
        print(f"[uwaga] {model} nie zadziałał ({e}), próbuję eleven_multilingual_v2", file=sys.stderr)
        body["model_id"] = "eleven_multilingual_v2"
        body["voice_settings"]["stability"] = max(0.3, body["voice_settings"]["stability"])
        pcm = _eleven_req(f"/text-to-speech/{vid}?output_format=pcm_24000", body)
    with wave.open(str(out_wav), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000)
        w.writeframes(pcm)


def tts(text, voice_name, out_wav, speed=1.0):
    model = VOICES_DIR / f"{voice_name}.onnx"
    if model.exists():
        from piper import PiperVoice, SynthesisConfig
        if voice_name not in _voices:
            _voices[voice_name] = PiperVoice.load(str(model))
        cfg = SynthesisConfig(length_scale=1.0 / speed, sentence_silence=0.1)
        with wave.open(str(out_wav), "wb") as w:
            _voices[voice_name].synthesize_wav(text, w, syn_config=cfg)
    else:
        print(f"[uwaga] brak głosu {model}, wstawiam ton testowy", file=sys.stderr)
        import math
        dur = max(1.2, len(text) / 15.0)
        n = int(22050 * dur)
        data = array.array("h", (int(3000 * math.sin(i / 8) * (0.5 + 0.5 * math.sin(i / 2200))) for i in range(n)))
        with wave.open(str(out_wav), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(22050)
            w.writeframes(data.tobytes())


def envelope(wav_path, fps=FPS):
    """Głośność na klatkę (0..1) -> do ruchu ust."""
    with wave.open(str(wav_path)) as w:
        rate, n = w.getframerate(), w.getnframes()
        a = array.array("h", w.readframes(n))
    step = rate / fps
    out = []
    i = 0.0
    while int(i) < len(a):
        seg = a[int(i):int(i + step)]
        out.append(max((abs(v) for v in seg), default=0) / 32768)
        i += step
    peak = max(out) if out else 1
    return [round(min(1.0, v / (peak * 0.6 + 1e-6)), 3) for v in out], n / rate


def build_lines(scene):
    if "lines" in scene:
        return scene["lines"]
    parts = [p for p in re.split(r"(?<=[.!?…])\s+", scene.get("text", "").strip()) if p]
    return [{"text": p, "shot": "wide" if i % 2 == 0 else "close", "on": scene.get("speaker")} for i, p in enumerate(parts)]


def make_plan(story_path, out_dir):
    story_path = Path(story_path)
    story = json.loads(story_path.read_text(encoding="utf-8"))
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    (out / "audio").mkdir(exist_ok=True)
    faces.build(out / "faces")
    voice = story.get("voice", "pl_PL-darkman-medium")
    eleven = dict(story.get("eleven", {}))
    use_eleven = bool(os.environ.get("ELEVENLABS_API_KEY")) and story.get("tts", "eleven") == "eleven"
    all_lines = [ln["text"].replace("*", "") for sc in story["scenes"] for ln in build_lines(sc)]
    li_global = 0
    gap = 0.15
    lines, wavs = [], []
    frame = 0
    for si, sc in enumerate(story["scenes"]):
        mood_state = dict(sc.get("moods", {}))
        for li, ln in enumerate(build_lines(sc)):
            wp = out / "audio" / f"l_{si:02d}_{li:02d}.wav"
            clean = ln["text"].replace("*", "")
            done = False
            if use_eleven:
                try:
                    cfg = dict(eleven, **ln.get("eleven", {}))
                    tts_eleven(clean, wp, cfg, all_lines[li_global - 1] if li_global else None,
                               all_lines[li_global + 1] if li_global + 1 < len(all_lines) else None)
                    done = True
                except Exception as e:
                    print(f"[uwaga] ElevenLabs nie zadziałał ({e}), używam Pipera", file=sys.stderr)
                    use_eleven = False
            if not done:
                tts(clean, ln.get("voice", sc.get("voice", voice)), wp, story.get("speed", 1.05))
            li_global += 1
            env, dur = envelope(wp)
            n = int(round((dur + gap) * FPS))
            on = ln.get("on") or sc.get("speaker")
            if ln.get("mood") and on:
                mood_state[on] = ln["mood"]
            talker = ln.get("speaker") or (on if ln.get("talk") else None)
            lines.append({
                "scene": si, "index": li, "text": ln["text"], "start": frame, "frames": n,
                "shot": ln.get("shot", "wide"), "on": on, "moods": dict(mood_state),
                "talker": talker, "mouth": env if talker else [],
            })
            wavs.append(wp)
            frame += n
    # sklejone audio: każde zdanie zaczyna się dokładnie na swojej klatce
    filt, inputs = [], []
    for i, (ln, wp) in enumerate(zip(lines, wavs)):
        inputs += ["-i", str(wp)]
        ms = int(ln["start"] / FPS * 1000)
        filt.append(f"[{i}:a]aresample=44100,adelay={ms}|{ms}[a{i}]")
    mix = "".join(f"[a{i}]" for i in range(len(wavs)))
    filt.append(f"{mix}amix=inputs={len(wavs)}:normalize=0,apad=whole_dur={frame / FPS:.3f}[out]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(filt),
                    "-map", "[out]", "-ac", "1", str(out / "voice.wav")], check=True)
    plan = {"story": story, "fps": FPS, "total_frames": frame, "lines": lines,
            "faces": "faces", "frames_dir": "frames"}
    (out / "plan.json").write_text(json.dumps(plan, ensure_ascii=False), encoding="utf-8")
    print(f"plan: {len(lines)} ujęć, {frame} klatek ({frame / FPS:.1f} s)")
    return out / "plan.json"


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("story"); ap.add_argument("--out", required=True)
    a = ap.parse_args()
    make_plan(a.story, a.out)
