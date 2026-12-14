"""Renderuje Shorta 9:16 z story.json: lektor (Piper), klockowa animacja z cięciami i zbliżeniami, napisy słowo po słowie."""
import argparse
import json
import math
import os
import random
import re
import subprocess
import sys
import wave
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageFilter

from .world import W, H, Camera, draw_cube, static_cubes, sky_image, make_character, SETTINGS

FPS = 30
FONTS = ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
         "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"]
VOICES_DIR = Path(os.environ.get("PIPER_VOICES", "voices"))
YELLOW = (255, 214, 0)


def font(size):
    for f in FONTS:
        if os.path.exists(f):
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


# ---------- lektor ----------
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
        print(f"[uwaga] brak głosu {model}, wstawiam ciszę", file=sys.stderr)
        dur = max(1.2, len(text) / 15.0)
        with wave.open(str(out_wav), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(22050)
            w.writeframes(b"\x00\x00" * int(22050 * dur))
    with wave.open(str(out_wav)) as w:
        return w.getnframes() / w.getframerate(), w.getframerate()


# ---------- napisy ----------
def parse_words(text):
    """'*słowo*' = wyróżnienie na żółto. Zwraca listę (słowo, wyróżnione)."""
    out = []
    for raw in text.split():
        hl = raw.startswith("*") or raw.rstrip(".,!?…:;\"'").endswith("*")
        out.append((raw.replace("*", ""), hl))
    return out


def syllables(w):
    return max(1, len(re.findall(r"[aeiouyąęó]+", w.lower())))


def caption_chunks(text, dur):
    words = parse_words(text)
    chunks, cur = [], []
    for w, hl in words:
        cur.append((w, hl))
        letters = sum(len(x[0]) for x in cur)
        if len(cur) >= 2 or letters > 9 or re.search(r"[.!?…,]$", w):
            chunks.append(cur); cur = []
    if cur:
        chunks.append(cur)
    weights = [sum(syllables(w) for w, _ in c) + (1.5 if re.search(r"[.!?…]$", c[-1][0]) else 0) for c in chunks]
    tot = sum(weights) or 1
    t, out = 0.0, []
    for c, wt in zip(chunks, weights):
        d = dur * wt / tot
        out.append((t, t + d, c))
        t += d
    return out


def draw_caption(img, chunk, age, f_big, f_pop):
    d = ImageDraw.Draw(img)
    f = f_pop if age < 0.07 else f_big
    words = [(w.upper().rstrip(",;:"), hl) for w, hl in chunk]
    sp = d.textlength(" ", font=f)
    widths = [d.textlength(w, font=f) for w, _ in words]
    total = sum(widths) + sp * (len(words) - 1)
    if total > W - 80:  # dwie linie
        lines = [[words[0]], words[1:]]
    else:
        lines = [words]
    y = 1240
    for line in lines:
        lw = sum(d.textlength(w, font=f) for w, _ in line) + sp * (len(line) - 1)
        x = (W - lw) / 2
        for w, hl in line:
            d.text((x, y), w, font=f, fill=YELLOW if hl else (255, 255, 255), stroke_width=10,
                   stroke_fill=(15, 15, 15), anchor="lm")
            x += d.textlength(w, font=f) + sp
        y += f.size * 1.1


def vignette():
    m = Image.new("L", (W // 8, H // 8), 0)
    d = ImageDraw.Draw(m)
    w, h = m.size
    for i in range(40):
        a = int(150 * (1 - i / 40) ** 2)
        d.rectangle([i * w / 80, i * h / 80, w - i * w / 80, h - i * h / 80], outline=a)
    return m.resize((W, H)).filter(ImageFilter.GaussianBlur(30))


# ---------- kamera ----------
def ease(u):
    return u * u * (3 - 2 * u)


def lerp(a, b, u):
    return a + (b - a) * u


# ---------- render ----------
def build_lines(scene):
    if "lines" in scene:
        return scene["lines"]
    parts = [p for p in re.split(r"(?<=[.!?…])\s+", scene["text"].strip()) if p]
    out = []
    for i, p in enumerate(parts):
        out.append({"text": p, "shot": "wide" if i % 2 == 0 else "close", "on": scene.get("speaker")})
    return out


def render(story_path, out_dir):
    story_path = Path(story_path)
    story = json.loads(story_path.read_text(encoding="utf-8"))
    out_dir = Path(out_dir); out_dir.mkdir(parents=True, exist_ok=True)
    voice = story.get("voice", "pl_PL-gosia-medium")
    chars = {c["id"]: c for c in story.get("characters", [])}
    f_big, f_pop = font(112), font(126)
    vig = vignette()
    black = Image.new("RGB", (W, H))

    # 1) lektor: osobno dla każdej linii (= ujęcia)
    plan = []
    gap = 0.12
    wavs = []
    rate = 22050
    for si, sc in enumerate(story["scenes"]):
        for li, ln in enumerate(build_lines(sc)):
            clean = ln["text"].replace("*", "")
            wp = out_dir / f"l_{si:02d}_{li:02d}.wav"
            d, rate = tts(clean, ln.get("voice", sc.get("voice", voice)), wp, story.get("speed", 1.05))
            wavs.append(wp)
            plan.append((si, li, ln, d + gap))
    sil = out_dir / "gap.wav"
    with wave.open(str(sil), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate)
        w.writeframes(b"\x00\x00" * int(rate * gap))
    lst = out_dir / "audio_list.txt"
    lst.write_text("".join(f"file '{p.resolve()}'\nfile '{sil.resolve()}'\n" for p in wavs))
    audio = out_dir / "voice.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst),
                    "-ar", "44100", str(audio)], check=True)
    total = sum(p[3] for p in plan)

    # 2) obraz
    video = out_dir / "video.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", str(audio),
                           "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", str(video)],
                          stdin=subprocess.PIPE)
    scene_cache = {}
    scene_time = {}
    for si, sc in enumerate(story["scenes"]):
        scene_time[si] = sum(p[3] for p in plan if p[0] == si)
    scene_t0 = {}
    acc = 0.0
    for si in range(len(story["scenes"])):
        scene_t0[si] = acc; acc += scene_time[si]

    gt = 0.0
    prev_si = None
    for si, li, ln, dur in plan:
        sc = story["scenes"][si]
        setting = sc.get("setting", "laka")
        light = 1.0 - SETTINGS.get(setting, {}).get("dark", 0) * 0.35
        if si not in scene_cache:
            scene_cache[si] = (sky_image(setting, si), static_cubes(setting, sc.get("props", [])))
        sky, stat = scene_cache[si]
        caps = caption_chunks(ln["text"], dur - gap)
        shot = ln.get("shot", "wide")
        on = ln.get("on") or sc.get("speaker")
        moods = dict(sc.get("moods", {}))
        if ln.get("mood") and on:
            moods[on] = ln["mood"]
        speaker = ln.get("speaker", on if ln.get("talk", False) else None)
        rnd = random.Random(si * 100 + li)
        drift = (rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3))
        nframes = int(round(dur * FPS))
        for fi in range(nframes):
            t = fi / FPS
            u = fi / max(1, nframes - 1)
            ts = (gt + t) - scene_t0[si]  # czas w scenie (ruch postaci)
            us = min(1.0, ts / max(0.01, scene_time[si] * 0.6))
            cubes = list(stat)
            heads = {}
            for pc in sc.get("cast", []):
                ch = chars.get(pc["id"], {"name": pc["id"]})
                x0, y0 = pc.get("from", pc.get("at", [4, 4]))
                x1, y1 = pc.get("to", [x0, y0])
                e = ease(us)
                x, y = lerp(x0, x1, e), lerp(y0, y1, e)
                walking = (x0, y0) != (x1, y1) and us < 1.0
                cc, top, center = make_character(ch, x, y, gt + t, mood=moods.get(pc["id"], "normal"),
                                                 talking=(speaker == pc["id"]), walking=walking,
                                                 blink_seed=hash(pc["id"]) % 7)
                for c_ in cc:
                    c_.owner = pc["id"]
                cubes += cc
                heads[pc["id"]] = (top, center, x + y)
            # kamera
            if shot == "close" and on in heads:
                cx_, cy_, cz_ = heads[on][1]
                zoom = lerp(2.9, 3.2, ease(u))
                cam = Camera((cx_ + drift[0] * 0.2, cy_ + drift[1] * 0.2, cz_ - 0.15), zoom, cy=900)
            elif shot == "medium" and on in heads:
                cx_, cy_, cz_ = heads[on][1]
                zoom = lerp(1.8, 1.95, ease(u))
                cam = Camera((cx_, cy_, cz_ - 0.6), zoom, cy=940)
            else:
                zoom = lerp(1.3, 1.42, ease(u))
                if heads:
                    mx = sum(h_[1][0] for h_ in heads.values()) / len(heads)
                    my = sum(h_[1][1] for h_ in heads.values()) / len(heads)
                    mx, my = (mx + 4.0) / 2, (my + 4.0) / 2
                else:
                    mx, my = 4.0, 4.0
                cam = Camera((mx + drift[0], my + drift[1], 0.8), zoom, cy=880)
            if fi < 3 and shot != "wide":
                cam.s *= 1.04  # lekki „punch” na cięciu
            if shot in ("close", "medium") and on in heads:
                # nie zasłaniaj bohatera ujęcia postaciami stojącymi przed nim
                depth = heads[on][2]
                cubes = [c_ for c_ in cubes if not (c_.owner and c_.owner != on and heads[c_.owner][2] > depth - 0.5)]
            img = sky.copy()
            d = ImageDraw.Draw(img)
            cubes.sort(key=lambda c: c.key)
            for cb in cubes:
                draw_cube(d, cam, cb, light)
            # efekty
            fx = sc.get("effect")
            if fx == "iskry":
                for k in range(14):
                    a = k * 0.45 + t * 2
                    px = W / 2 + math.cos(a) * (220 + 40 * math.sin(t * 3 + k))
                    py = 900 + math.sin(a) * 180
                    d.rectangle([px - 9, py - 9, px + 9, py + 9], fill=(255, 236, 120))
            if fx == "snieg" or setting == "zima":
                for k in range(45):
                    px = (k * 137 + (gt + t) * 40 * (1 + k % 3)) % W
                    py = (k * 263 + (gt + t) * 120 * (1 + k % 2)) % H
                    d.rectangle([px, py, px + 9, py + 9], fill=(255, 255, 255))
            if fx == "wstrzas":
                img = img.transform(img.size, Image.AFFINE, (1, 0, math.sin(t * 50) * 12, 0, 1, math.cos(t * 43) * 8))
            img.paste(black, (0, 0), vig)
            # napisy
            for a, b, c in caps:
                if a <= t < b:
                    draw_caption(img, c, t - a, f_big, f_pop)
            # zaciemnienie między scenami
            if prev_si is not None and si != prev_si and li == 0 and t < 0.2:
                img = Image.blend(img, black, 1 - t / 0.2)
            ff.stdin.write(img.tobytes())
        gt += dur
        prev_si = si
    ff.stdin.close()
    ff.wait()
    if ff.returncode:
        raise SystemExit("ffmpeg nie powiódł się")
    if total > 175:
        print(f"[uwaga] film ma {total:.0f}s, Shorts mają limit 3 min", file=sys.stderr)
    meta = {"duration": round(total, 2), "shots": len(plan), "video": str(video)}
    (out_dir / "render.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2))
    print(json.dumps(meta, ensure_ascii=False))
    return video


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("story")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    render(a.story, a.out or str(Path("out") / Path(a.story).parent.name))
