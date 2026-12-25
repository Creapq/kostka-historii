#!/usr/bin/env python3
"""Podmienia w gotowym filmie zepsute klatki na wyrenderowane od nowa; dźwięk zostaje bez zmian.
Użycie: podmien.py film.mp4 wynik.mp4 669-705=/tmp/a.mp4 706-742=/tmp/b.mp4 …
Fragment powstaje z `remotion render … --frames=669-705 --muted`; numery klatek są włącznie z ostatnią.
Film jest cięty po numerach klatek i sklejany; `overlay` gubił klatki przez zaokrąglenia czasu."""
import subprocess, sys


def klatki(plik):
    o = subprocess.check_output(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v", "-show_entries",
                                 "stream=nb_read_frames", "-of", "csv=p=0", plik], text=True)
    return int(o.strip().strip(","))


film, wynik, *czesci = sys.argv[1:]
razem = klatki(film)
lista = sorted((*map(int, z.split("-")), p) for z, p in (c.split("=", 1) for c in czesci))
wejscia, kawalki, od = ["-i", film], [], 0
for i, (a, b, plik) in enumerate(lista, 1):
    if a < od or b >= razem or klatki(plik) != b - a + 1:
        sys.exit(f"{plik}: zakres {a}-{b} nie pasuje do filmu ({razem} klatek) albo do pliku ({klatki(plik)} klatek)")
    wejscia += ["-i", plik]
    if a > od:
        kawalki.append(("film", od, a))
    kawalki.append((i, 0, b - a + 1))
    od = b + 1
if od < razem:
    kawalki.append(("film", od, razem))

z_filmu = [k for k in kawalki if k[0] == "film"]
filtr = [f"[0:v]split={len(z_filmu)}" + "".join(f"[f{j}]" for j in range(len(z_filmu)))]
j = 0
for n, (skad, a, b) in enumerate(kawalki):
    if skad == "film":
        wej, j = f"[f{j}]", j + 1
    else:
        wej = f"[{skad}:v]"
    filtr.append(f"{wej}trim=start_frame={a}:end_frame={b},setpts=N/30/TB,setsar=1[k{n}]")
filtr.append("".join(f"[k{n}]" for n in range(len(kawalki))) + f"concat=n={len(kawalki)}:v=1:a=0,setpts=N/30/TB[v]")
subprocess.run(["ffmpeg", "-v", "error", "-y", *wejscia, "-filter_complex", ";".join(filtr), "-map", "[v]", "-map", "0:a", "-r", "30",
                "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "copy",
                "-movflags", "+faststart", wynik], check=True)
if klatki(wynik) != razem:
    sys.exit(f"wynik ma {klatki(wynik)} klatek zamiast {razem}")
