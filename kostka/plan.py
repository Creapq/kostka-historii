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
    gap = 0.15
    lines, wavs = [], []
    frame = 0
    for si, sc in enumerate(story["scenes"]):
        mood_state = dict(sc.get("moods", {}))
        for li, ln in enumerate(build_lines(sc)):
            wp = out / "audio" / f"l_{si:02d}_{li:02d}.wav"
            tts(ln["text"].replace("*", ""), ln.get("voice", sc.get("voice", voice)), wp, story.get("speed", 1.05))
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
