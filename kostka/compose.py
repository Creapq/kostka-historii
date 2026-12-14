"""Etap 3: skalowanie klatek do 1080x1920, napisy słowo po słowie, winieta, dźwięk -> video.mp4."""
import argparse
import json
import os
import re
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1080, 1920
YELLOW = (255, 214, 0)
FONTS = ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
         "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"]


def font(size):
    for f in FONTS:
        if os.path.exists(f):
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def parse_words(text):
    out = []
    for raw in text.split():
        hl = raw.startswith("*") or raw.rstrip(".,!?…:;\"'").endswith("*")
        out.append((raw.replace("*", ""), hl))
    return out


def syllables(w):
    return max(1, len(re.findall(r"[aeiouyąęó]+", w.lower())))


def caption_chunks(text, n_frames, fps, mouth=None):
    words = parse_words(text)
    chunks, cur = [], []
    for w, hl in words:
        cur.append((w, hl))
        if len(cur) >= 2 or sum(len(x[0]) for x in cur) > 9 or re.search(r"[.!?…,]$", w):
            chunks.append(cur); cur = []
    if cur:
        chunks.append(cur)
    speech = n_frames / fps - 0.15
    weights = [sum(syllables(w) for w, _ in c) + (1.2 if re.search(r"[.!?…]$", c[-1][0]) else 0) for c in chunks]
    tot = sum(weights) or 1
    t, out = 0.0, []
    for c, wt in zip(chunks, weights):
        d = speech * wt / tot
        out.append((t, t + d, c))
        t += d
    return out


def draw_caption(img, chunk, age, f_big, f_pop):
    d = ImageDraw.Draw(img)
    f = f_pop if age < 0.08 else f_big
    words = [(w.upper().rstrip(",;:"), hl) for w, hl in chunk]
    sp = d.textlength(" ", font=f)
    total = sum(d.textlength(w, font=f) for w, _ in words) + sp * (len(words) - 1)
    lines = [[words[0]], words[1:]] if total > W - 80 and len(words) > 1 else [words]
    y = 1180
    for line in lines:
        lw = sum(d.textlength(w, font=f) for w, _ in line) + sp * (len(line) - 1)
        x = (W - lw) / 2
        for w, hl in line:
            d.text((x + 6, y + 8), w, font=f, fill=(0, 0, 0), anchor="lm")  # cień
            d.text((x, y), w, font=f, fill=YELLOW if hl else (255, 255, 255), stroke_width=9,
                   stroke_fill=(10, 10, 10), anchor="lm")
            x += d.textlength(w, font=f) + sp
        y += f.size * 1.12


def vignette():
    m = Image.new("L", (W // 8, H // 8), 0)
    d = ImageDraw.Draw(m)
    w, h = m.size
    for i in range(40):
        d.rectangle([i * w / 80, i * h / 80, w - i * w / 80, h - i * h / 80], outline=int(120 * (1 - i / 40) ** 2))
    return m.resize((W, H)).filter(ImageFilter.GaussianBlur(30))


def compose(plan_path, out_path=None):
    plan = json.loads(Path(plan_path).read_text(encoding="utf-8"))
    fps = plan["fps"]
    out_dir = Path(plan_path).resolve().parent
    frames = out_dir / plan["frames_dir"]
    video = Path(out_path) if out_path else out_dir / "video.mp4"
    audio = out_dir / "voice.wav"
    mood = plan["story"].get("music", "tajemnicza")
    from . import sfx
    sfx_wav = sfx.build(plan, caption_chunks, out_dir / "sfx.wav", plan["total_frames"] / fps + 0.5)
    if sfx_wav:
        vs = out_dir / "voice_sfx.wav"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(audio), "-i", str(sfx_wav), "-filter_complex",
                        "[0:a]aresample=44100[v];[1:a]aresample=44100[s];[v][s]amix=inputs=2:normalize=0:duration=first[out]",
                        "-map", "[out]", "-ac", "1", str(vs)], check=True)
        audio = vs
    if mood and mood != "brak":
        from . import music
        mpath = out_dir / "music.wav"
        music.generate(plan["total_frames"] / fps + 0.5, mood, hash(plan["story"].get("title", "")) % 1000, mpath)
        mixed = out_dir / "mix.wav"
        vol = plan["story"].get("music_volume", 0.22)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(audio), "-i", str(mpath), "-filter_complex",
                        f"[0:a]aresample=44100,asplit=2[v][sc];[1:a]volume={vol}[m];"
                        "[m][sc]sidechaincompress=threshold=0.03:ratio=6:attack=30:release=400[md];"
                        "[v][md]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11[out]",
                        "-map", "[out]", str(mixed)], check=True)
        audio = mixed
    else:
        norm = out_dir / "voice_norm.wav"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(audio), "-af",
                        "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "44100", str(norm)], check=True)
        audio = norm
    f_big, f_pop = font(104), font(118)
    vig = vignette()
    black = Image.new("RGB", (W, H))
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-i", str(audio),
                           "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", str(video)],
                          stdin=subprocess.PIPE)
    prev_scene = None
    for ln in plan["lines"]:
        caps = caption_chunks(ln["text"], ln["frames"], fps)
        for k in range(ln["frames"]):
            f = ln["start"] + k
            img = Image.open(frames / f"{f:05d}.png").convert("RGB").resize((W, H), Image.LANCZOS)
            img.paste(black, (0, 0), vig)
            t = k / fps
            for a, b, c in caps:
                if a <= t < b:
                    draw_caption(img, c, t - a, f_big, f_pop)
            if prev_scene is not None and ln["scene"] != prev_scene and ln["index"] == 0 and t < 0.2:
                img = Image.blend(img, black, 1 - t / 0.2)
            ff.stdin.write(img.tobytes())
        prev_scene = ln["scene"]
    ff.stdin.close()
    ff.wait()
    if ff.returncode:
        raise SystemExit("ffmpeg nie powiódł się")
    print(f"gotowe: {video} ({plan['total_frames'] / fps:.1f} s)")
    return video


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("plan"); ap.add_argument("--out", default=None)
    a = ap.parse_args()
    compose(a.plan, a.out)
