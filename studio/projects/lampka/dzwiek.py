"""Muzyka i miks filmu „lampka” (z folderu studio, po build-video.ts):
1) audio/muzyka/lampka.mp3 (ElevenLabs Music, muzyka.json) -> audio/muzyka_film.wav: na pauzie z lajkiem (§17) utwór staje jak
   zatrzymana taśma i gra cicho „zza ściany”, a w pierwszym ujęciu po pauzie wraca od razu pełną mocą;
2) scripts/mix_audio.py: lektor + ta muzyka (13 dB pod głosem) + dźwięki z sounds.json -> public/audio/lampka.wav.
Efekty, które wypadają w pauzie (poza „click” i „dzyn”), są z sounds.json wyrzucane, żeby świat naprawdę stanął."""
import json, os, subprocess, sys, wave
import numpy as np, imageio_ffmpeg
HERE = os.path.dirname(os.path.abspath(__file__)); ST = os.path.join(HERE, "..", ".."); SR = 48000
SH = json.load(open(os.path.join(HERE, "final.json"), encoding="utf-8"))["shots"]["shots"]
START, f = {}, 0
for s in SH: START[s["id"][3:]] = f / 30; f += s["frames"]
total = f / 30; N = int(total * SR) + SR
p0, p1 = START["pauza"], START[[s["id"][3:] for s in SH][[s["id"][3:] for s in SH].index("graj") + 1]]
raw = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-i", os.path.join(HERE, "audio", "muzyka", "lampka.mp3"), "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True, check=True).stdout
m = np.frombuffer(raw, np.int16).astype(np.float64) / 32768
m = np.resize(m, N).copy()
def lp(y, c):
    s = np.fft.rfft(y); fr = np.fft.rfftfreq(len(y), 1 / SR); return np.fft.irfft(s / np.sqrt(1 + (fr / c) ** 6), len(y))
a, b = int((p0 + 0.05) * SR), int(p1 * SR)
k = int(0.45 * SR); u = np.arange(k) / k; src = a + k * (u - u ** 2 / 2)                  # taśma zwalnia i staje
stop = np.interp(src, np.arange(a, a + k), m[a:a + k]) * (1 - u ** 4)
quiet = lp(m[a + k:b], 600) * 0.18                                                         # pod prośbą: cicho, zza ściany
m[a:a + k] = stop; m[a + k:b] = quiet
q = int(0.02 * SR); m[b:b + q] *= np.linspace(0.3, 1, q)
out = os.path.join(HERE, "audio", "muzyka_film.wav")
with wave.open(out, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(m, -1, 1) * 32767).astype("<i2").tobytes())
snd = json.load(open(os.path.join(HERE, "sounds.json"), encoding="utf-8"))
keep = [s for s in snd if not (p0 + 0.1 < s["t"] < p1 - 0.05 and s["type"] not in ("click", "dzyn")) and not (s["t"] < p0 < s["t"] + float(s.get("dur", 0) or 0))]
json.dump(keep, open(os.path.join(HERE, "sounds_film.json"), "w", encoding="utf-8"), indent=1)
print(f"pauza {p0:.2f}-{p1:.2f} s; dźwięki {len(snd)} -> {len(keep)}")
def smooth(x, d): k = int(d * SR) | 1; q = np.cumsum(np.pad(x, (k // 2 + 1, k // 2), mode="edge")); return (q[k:] - q[:-k]) / k
def load(p, ch=1):
    raw = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-i", p, "-ac", str(ch), "-ar", str(SR), "-f", "s16le", "-"], capture_output=True, check=True).stdout; return np.frombuffer(raw, np.int16).reshape(-1, ch).T / 32768
def save(p, y):
    with wave.open(p, "wb") as w: w.setnchannels(len(y)); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y, -1, 1).T * 32767).astype("<i2").tobytes())
# lektor: ciche zdania bliżej głośnych
v = load(os.path.join(HERE, "audio", "narration.wav"))[0]; on = np.abs(v) > 0.02; ref = np.sqrt((v[on] ** 2).mean())
loc = np.sqrt(smooth(v ** 2 * on, 1.6) / np.maximum(smooth(on.astype(float), 1.6), 1e-3)); v = v * smooth(np.clip((ref / np.maximum(loc, 1e-3)) ** 0.75, 0.7, 2.4), 0.5)
narr = os.path.join(HERE, "audio", "narration_film.wav"); save(narr, (v / max(1, np.abs(v).max() / 0.98))[None]); final = os.path.join(ST, "public", "audio", "lampka.wav")
subprocess.run([sys.executable, os.path.join(ST, "scripts", "mix_audio.py"), narr, os.path.join(HERE, "words.json"),
                final, "--music", out, "--sounds", os.path.join(HERE, "sounds_film.json"), "--sfx-dir", os.path.join(ST, "sfx")], check=True)

# całość: zbyt głośne sceny (uderzenia lampki) ściszone łagodnie, szczyty zaokrąglone, zapas na AAC
y = load(final, 2); lev = np.sqrt(smooth((y ** 2).mean(0), 0.35)); y = y * smooth(np.clip((0.235 / np.maximum(lev, 1e-3)) ** 0.7, 0.4, 1.35), 0.12)
o = np.abs(y) > 0.62; y[o] = np.sign(y[o]) * (0.62 + 0.30 * np.tanh((np.abs(y[o]) - 0.62) / 0.30)); save(final, y * 0.92)
print("szczyt", round(float(np.abs(y * 0.92).max()), 2))
