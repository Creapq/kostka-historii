"""Renderuje Shorta 9:16 z pliku story.json: lektor (Piper) + klockowa animacja + napisy."""
import argparse
import json
import math
import os
import subprocess
import sys
import wave
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from .world import W, H, render_background, draw_character, hex2rgb

FPS = 30
FONT_BOLD = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
]
VOICES_DIR = Path(os.environ.get("PIPER_VOICES", "voices"))


def font(size):
    for f in FONT_BOLD:
        if os.path.exists(f):
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


# ---------- lektor ----------
def tts(text, voice_name, out_wav, speed=1.0):
    model = VOICES_DIR / f"{voice_name}.onnx"
    if model.exists():
        from piper import PiperVoice, SynthesisConfig
        voice = PiperVoice.load(str(model))
        cfg = SynthesisConfig(length_scale=1.0 / speed, sentence_silence=0.15)
        with wave.open(str(out_wav), "wb") as w:
            voice.synthesize_wav(text, w, syn_config=cfg)
    else:
        # brak modelu (np. test lokalny) -> cisza o szacowanej długości
        print(f"[uwaga] brak głosu {model}, wstawiam ciszę", file=sys.stderr)
        dur = max(1.5, len(text) / 14.0)
        with wave.open(str(out_wav), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(22050)
            w.writeframes(b"\x00\x00" * int(22050 * dur))
    with wave.open(str(out_wav)) as w:
        return w.getnframes() / w.getframerate()


# ---------- napisy ----------
def caption_chunks(text, dur, words_per=4):
    words = text.split()
    chunks = [" ".join(words[i:i + words_per]) for i in range(0, len(words), words_per)]
    total = sum(len(c) for c in chunks) or 1
    t, out = 0.0, []
    for c in chunks:
        d = dur * len(c) / total
        out.append((t, t + d, c))
        t += d
    return out


def draw_text_outlined(d, xy, text, f, fill=(255, 255, 255), stroke=(20, 20, 20), sw=8, anchor="mm"):
    d.text(xy, text, font=f, fill=fill, stroke_width=sw, stroke_fill=stroke, anchor=anchor)


def wrap(text, f, max_w, d):
    words, lines, cur = text.split(), [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if d.textlength(test, font=f) <= max_w:
            cur = test
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


# ---------- render ----------
def ease(u):
    return u * u * (3 - 2 * u)


def render(story_path, out_dir):
    story_path = Path(story_path)
    story = json.loads(story_path.read_text(encoding="utf-8"))
    out_dir = Path(out_dir); out_dir.mkdir(parents=True, exist_ok=True)
    voice = story.get("voice", "pl_PL-gosia-medium")
    chars = {c["id"]: c for c in story.get("characters", [])}
    f_cap, f_title, f_name = font(78), font(70), font(36)

    # 1) lektor dla każdej sceny
    scenes = story["scenes"]
    gap = 0.35
    wavs, durs = [], []
    for i, sc in enumerate(scenes):
        wp = out_dir / f"scene_{i:02d}.wav"
        d = tts(sc["text"], sc.get("voice", voice), wp, story.get("speed", 1.0))
        wavs.append(wp); durs.append(d + gap)
    # sklejenie audio
    concat = out_dir / "audio_list.txt"
    sil = out_dir / "gap.wav"
    with wave.open(str(wavs[0])) as w0:
        rate = w0.getframerate()
    with wave.open(str(sil), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate)
        w.writeframes(b"\x00\x00" * int(rate * gap))
    concat.write_text("".join(f"file '{p.resolve()}'\nfile '{sil.resolve()}'\n" for p in wavs))
    audio = out_dir / "voice.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(concat),
                    "-ar", str(rate), str(audio)], check=True)

    total = sum(durs)
    if total > 175:
        print(f"[uwaga] film ma {total:.0f}s, Shorts mają limit 3 min", file=sys.stderr)

    # 2) obraz -> ffmpeg
    video = out_dir / "video.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", str(audio),
                           "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", str(video)],
                          stdin=subprocess.PIPE)
    title = story.get("title", "")
    for si, (sc, dur) in enumerate(zip(scenes, durs)):
        bg, pr = render_background(sc.get("setting", "laka"), sc.get("props", []), seed=si)
        caps = caption_chunks(sc["text"], dur - gap)
        nframes = int(round(dur * FPS))
        for fi in range(nframes):
            t = fi / FPS
            u = min(1.0, t / max(0.001, dur - gap))
            img = bg.copy()
            d = ImageDraw.Draw(img)
            # postacie: sortowanie po głębokości
            placed = []
            for pc in sc.get("cast", []):
                ch = chars.get(pc["id"], {"name": pc["id"]})
                x0, y0 = pc.get("from", pc.get("at", [4, 4]))
                x1, y1 = pc.get("to", [x0, y0])
                e = ease(min(1.0, u * 1.6))
                x, y = x0 + (x1 - x0) * e, y0 + (y1 - y0) * e
                walking = (x0, y0) != (x1, y1) and u * 1.6 < 1.0
                placed.append((x + y, x, y, ch, pc, walking))
            placed.sort(key=lambda p: p[0])
            speaker = sc.get("speaker")
            for _, x, y, ch, pc, walking in placed:
                talking = speaker == pc["id"] and t < dur - gap
                nx, ny = draw_character(d, pr, x, y, ch, t, talking=talking, walking=walking)
                if ch.get("name"):
                    draw_text_outlined(d, (nx, ny - 10), ch["name"], f_name, fill=hex2rgb(ch.get("color", "#ffffff")), sw=5)
            # efekty
            fx = sc.get("effect")
            if fx == "iskry":
                for k in range(14):
                    a = k * 0.45 + t * 2
                    px = W / 2 + math.cos(a) * (200 + 40 * math.sin(t * 3 + k))
                    py = 900 + math.sin(a) * 170
                    d.rectangle([px - 8, py - 8, px + 8, py + 8], fill=(255, 236, 120))
            if fx == "snieg" or sc.get("setting") == "zima":
                for k in range(40):
                    px = (k * 137 + t * 40 * (1 + k % 3)) % W
                    py = (k * 263 + t * 120 * (1 + k % 2)) % H
                    d.rectangle([px, py, px + 8, py + 8], fill=(255, 255, 255))
            # tytuł w pierwszej scenie
            if si == 0 and title:
                for li, line in enumerate(wrap(title, f_title, W - 120, d)[:3]):
                    draw_text_outlined(d, (W / 2, 210 + li * 86), line, f_title, fill=(255, 214, 64), sw=9)
            # napisy
            for a, b, c in caps:
                if a <= t < b:
                    lines = wrap(c, f_cap, W - 140, d)
                    for li, line in enumerate(lines):
                        draw_text_outlined(d, (W / 2, 1460 + li * 96), line, f_cap)
            # przejście (zaciemnienie) między scenami
            fade = 0.18
            alpha = 0
            if t < fade and si > 0:
                alpha = int(255 * (1 - t / fade))
            if alpha:
                img = Image.blend(img, Image.new("RGB", (W, H)), alpha / 255)
            ff.stdin.write(img.tobytes())
    ff.stdin.close()
    ff.wait()
    if ff.returncode:
        raise SystemExit("ffmpeg nie powiódł się")
    meta = {"duration": round(total, 2), "video": str(video)}
    (out_dir / "render.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2))
    print(json.dumps(meta, ensure_ascii=False))
    return video


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("story")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    out = a.out or str(Path("out") / Path(a.story).parent.name)
    render(a.story, out)
