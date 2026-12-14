"""Kontrola gotowego filmu przed publikacją.

    python studio/scripts/gate.py <project_dir> <video.mp4> --run-id <id> [--out <dir>]

Zapisuje <out>/kontrola.json ({ok, run_id, project, errors, warnings, metrics, video_sha256})
i <out>/kontrola.jpg (arkusz klatek: 1-2 z każdego ujęcia). Kod wyjścia zawsze 0, gdy udało się
zapisać raport; o wyniku mówi pole ok (i linia ok=true/false w $GITHUB_OUTPUT, jeśli jest).
Progi dobrane tak, żeby film „echo” przechodził z zapasem.
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np

# --- progi ---
FPS_TOL = 0.01
UNIFORM_STD = 4.0          # odchylenie jasności (0-255) poniżej = klatka jednolita/czarna
FREEZE_DIFF = 0.15         # średnia różnica między klatkami poniżej = brak ruchu
FREEZE_MAX_S = 4.0         # tyle sekund bez ruchu = obraz zamrożony
SILENCE_DB = -50.0         # okno 100 ms ciszej niż to = cisza
SILENCE_MAX_S = 3.0        # najdłuższa cisza dozwolona przed końcem mowy
AUDIO_END_TOL_S = 0.25     # dźwięk musi trwać co najmniej do speech_end - tol
CLIP_LEVEL = 0.999
CLIP_MAX_FRAC = 2e-4       # odsetek próbek przy 0 dBFS
CLIP_MAX_RUNS = 50         # serie >= 4 próbek przy 0 dBFS
AR = 16000
SMALL_W, SMALL_H = 72, 128
TILE_W, TILE_H = 180, 320
SHEET_MAX = 5 * 1024 * 1024


def run(cmd, **kw):
    return subprocess.run(cmd, check=True, capture_output=True, **kw)


def probe(video):
    out = run(["ffprobe", "-v", "error", "-count_packets", "-show_streams", "-show_format", "-of", "json", str(video)]).stdout
    return json.loads(out)


def fps_of(rate):
    a, b = rate.split("/")
    return float(a) / float(b) if float(b) else 0.0


def decode_gray(video, w, h):
    raw = run(["ffmpeg", "-v", "error", "-i", str(video), "-map", "0:v:0", "-vf", f"scale={w}:{h}:flags=area,format=gray",
               "-f", "rawvideo", "-"]).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w)


def decode_audio(video):
    raw = run(["ffmpeg", "-v", "error", "-i", str(video), "-map", "0:a:0", "-ac", "1", "-ar", str(AR), "-f", "f32le", "-"]).stdout
    return np.frombuffer(raw, np.float32)


def decode_audio_peak(video):
    """Pełna rozdzielczość, wszystkie kanały — do sprawdzenia przesteru."""
    raw = run(["ffmpeg", "-v", "error", "-i", str(video), "-map", "0:a:0", "-f", "f32le", "-"]).stdout
    return np.frombuffer(raw, np.float32)


def runs_of(mask):
    """Lista (start, długość) serii True."""
    if not mask.any():
        return []
    m = np.concatenate([[0], mask.astype(np.int8), [0]])
    d = np.diff(m)
    starts, ends = np.where(d == 1)[0], np.where(d == -1)[0]
    return list(zip(starts.tolist(), (ends - starts).tolist()))


def fmt_t(sec):
    return f"{int(sec // 60)}:{sec % 60:05.2f}"


def sheet(video, shots, fps, out_jpg):
    from PIL import Image, ImageDraw, ImageFont
    per = 2 if len(shots) <= 40 else 1
    picks, start = [], 0
    for s in shots:
        n = int(s["frames"])
        fr = [start + n // 2] if per == 1 else [start + n // 4, start + (3 * n) // 4]
        picks += [(f, s.get("id", "?")) for f in fr]
        start += n
    sel = "+".join(f"eq(n\\,{f})" for f, _ in picks)
    raw = run(["ffmpeg", "-v", "error", "-i", str(video), "-map", "0:v:0", "-vf",
               f"select='{sel}',scale={TILE_W}:{TILE_H}:flags=area,format=rgb24", "-vsync", "0", "-f", "rawvideo", "-"]).stdout
    tiles = np.frombuffer(raw, np.uint8).reshape(-1, TILE_H, TILE_W, 3)
    cols = 10
    rows = -(-len(tiles) // cols)
    img = Image.new("RGB", (cols * TILE_W, max(rows, 1) * TILE_H), "black")
    d = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("DejaVuSans-Bold.ttf", 15)
    except OSError:
        font = ImageFont.load_default()
    for i, t in enumerate(tiles):
        x, y = (i % cols) * TILE_W, (i // cols) * TILE_H
        img.paste(Image.fromarray(t), (x, y))
        f, sid = picks[i] if i < len(picks) else (0, "?")
        label = f"{sid} · {fmt_t(f / fps)}"
        d.rectangle([x, y, x + TILE_W, y + 20], fill=(0, 0, 0))
        d.text((x + 4, y + 2), label, fill=(255, 230, 80), font=font)
    for q in (82, 70, 55, 40):
        img.save(out_jpg, quality=q, optimize=True)
        if os.path.getsize(out_jpg) <= SHEET_MAX:
            break
    return len(tiles)


def check(project, video):
    errors, warnings, m = [], [], {}
    final = json.loads((project / "final.json").read_text(encoding="utf-8"))
    sh = final["shots"]
    fps_want, w_want, h_want = float(sh.get("fps", 30)), int(sh.get("width", 720)), int(sh.get("height", 960))
    frames_want = sum(int(s["frames"]) for s in sh["shots"])
    words_p = project / "words.json"
    speech_end = json.loads(words_p.read_text(encoding="utf-8")).get("speech_end") if words_p.exists() else None
    m.update(fps_want=fps_want, size_want=f"{w_want}x{h_want}", frames_want=frames_want, speech_end=speech_end)

    if not video.exists() or video.stat().st_size == 0:
        return [f"Brak pliku wideo: {video}"], warnings, m, None
    try:
        info = probe(video)
    except subprocess.CalledProcessError as e:
        return [f"Plik się nie otwiera (ffprobe): {e.stderr.decode(errors='replace')[-300:]}"], warnings, m, None
    vs = [s for s in info.get("streams", []) if s.get("codec_type") == "video"]
    aus = [s for s in info.get("streams", []) if s.get("codec_type") == "audio"]
    if not vs:
        return ["Plik nie ma ścieżki wideo"], warnings, m, None
    v = vs[0]
    fps = fps_of(v.get("avg_frame_rate") or v.get("r_frame_rate", "0/1"))
    m.update(size=f"{v.get('width')}x{v.get('height')}", fps=round(fps, 3), duration=float(info["format"].get("duration", 0)))
    if (int(v.get("width", 0)), int(v.get("height", 0))) != (w_want, h_want):
        errors.append(f"Rozdzielczość {m['size']} zamiast {w_want}x{h_want}")
    if abs(fps - fps_want) > FPS_TOL:
        errors.append(f"Klatki na sekundę {fps:.3f} zamiast {fps_want:g}")

    try:
        g = decode_gray(video, SMALL_W, SMALL_H)
    except subprocess.CalledProcessError as e:
        return errors + [f"Nie da się zdekodować obrazu: {e.stderr.decode(errors='replace')[-300:]}"], warnings, m, None
    n = len(g)
    m["frames"] = n
    if n != frames_want:
        errors.append(f"Liczba klatek {n} zamiast {frames_want} (suma ujęć z final.json)")
    if n:
        gf = g.astype(np.float32)
        std = gf.reshape(n, -1).std(axis=1)
        mean = gf.reshape(n, -1).mean(axis=1)
        m["min_frame_std"] = round(float(std.min()), 2)
        bad = np.where(std < UNIFORM_STD)[0]
        if len(bad):
            k = bad[:5].tolist()
            errors.append(f"Czarne lub jednolite klatki: {len(bad)} (np. {', '.join(f'{i} @ {fmt_t(i / fps_want)}' for i in k)}; jasność {mean[k[0]]:.0f})")
        if n > 1:
            diff = np.abs(np.diff(gf, axis=0)).reshape(n - 1, -1).mean(axis=1)
            frozen = runs_of(diff < FREEZE_DIFF)
            longest = max((l for _, l in frozen), default=0)
            m["longest_still_s"] = round((longest + 1) / fps_want, 2)
            for s0, l in frozen:
                if (l + 1) / fps_want > FREEZE_MAX_S:
                    errors.append(f"Obraz zamrożony {(l + 1) / fps_want:.1f} s od {fmt_t(s0 / fps_want)}")

    if not aus:
        errors.append("Brak ścieżki dźwiękowej")
    else:
        try:
            a = decode_audio(video)
            full = decode_audio_peak(video)
        except subprocess.CalledProcessError as e:
            errors.append(f"Nie da się zdekodować dźwięku: {e.stderr.decode(errors='replace')[-300:]}")
            a = full = np.zeros(0, np.float32)
        m["audio_s"] = round(len(a) / AR, 2)
        if len(a) == 0:
            errors.append("Ścieżka dźwiękowa jest pusta")
        else:
            win = AR // 10
            nw = len(a) // win
            rms = np.sqrt((a[: nw * win].reshape(nw, win) ** 2).mean(axis=1) + 1e-12)
            db = 20 * np.log10(rms)
            loud = np.where(db > SILENCE_DB)[0]
            if not len(loud):
                errors.append("Dźwięk jest cały cichy")
            else:
                last_sound = (loud[-1] + 1) * 0.1
                m["last_sound_s"] = round(last_sound, 2)
                if speech_end and last_sound < speech_end - AUDIO_END_TOL_S:
                    errors.append(f"Dźwięk kończy się w {fmt_t(last_sound)}, a mowa trwa do {fmt_t(speech_end)}")
                lim = int((speech_end or len(a) / AR) * 10)
                sil = runs_of(db[:lim] <= SILENCE_DB)
                longest = max((l for _, l in sil), default=0) / 10
                m["longest_silence_s"] = round(longest, 2)
                for s0, l in sil:
                    if l / 10 > SILENCE_MAX_S:
                        errors.append(f"Cisza {l / 10:.1f} s od {fmt_t(s0 / 10)} (przed końcem mowy)")
            peak = float(np.abs(full).max()) if len(full) else 0.0
            clip = np.abs(full) >= CLIP_LEVEL
            frac = float(clip.mean()) if len(full) else 0.0
            clip_runs = sum(1 for _, l in runs_of(clip) if l >= 4)
            m.update(peak_db=round(20 * np.log10(peak + 1e-12), 2), clip_frac=frac, clip_runs=clip_runs)
            if frac > CLIP_MAX_FRAC or clip_runs > CLIP_MAX_RUNS:
                errors.append(f"Przester: {frac * 100:.3f}% próbek przy 0 dBFS, {clip_runs} serii")
    return errors, warnings, m, sh


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("video")
    ap.add_argument("--run-id", default="")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    project, video = Path(a.project), Path(a.video)
    out = Path(a.out) if a.out else project / "preview"
    out.mkdir(parents=True, exist_ok=True)
    try:
        errors, warnings, m, sh = check(project, video)
    except Exception as e:  # noqa: BLE001 — raport ma powstać zawsze
        errors, warnings, m, sh = [f"Kontrola nie zadziałała: {type(e).__name__}: {e}"], [], {}, None
    jpg = out / "kontrola.jpg"
    if sh is not None:
        try:
            m["sheet_tiles"] = sheet(video, sh["shots"], float(sh.get("fps", 30)), jpg)
        except Exception as e:  # noqa: BLE001
            warnings.append(f"Arkusz klatek nie powstał: {e}")
    sha = None
    if video.exists():
        h = hashlib.sha256()
        with open(video, "rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                h.update(chunk)
        sha = h.hexdigest()
    rep = {"ok": not errors, "run_id": str(a.run_id), "project": project.name, "errors": errors,
           "warnings": warnings, "metrics": m, "video_sha256": sha}
    (out / "kontrola.json").write_text(json.dumps(rep, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(rep, ensure_ascii=False, indent=2))
    gho = os.environ.get("GITHUB_OUTPUT")
    if gho:
        with open(gho, "a") as f:
            f.write(f"ok={'true' if rep['ok'] else 'false'}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
