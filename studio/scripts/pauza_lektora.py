"""Wstawia ciszę w nagranie lektora za wybranym słowem i przesuwa czasy dalszych słów (miejsce na pauzę w filmie).
usage: python studio/scripts/pauza_lektora.py <projekt> <nr słowa od 0> <sekundy>
Uruchom raz: każde uruchomienie dokłada kolejną ciszę. Po nowym nagraniu lektora trzeba zrobić to ponownie."""
import json
import sys
import wave
from pathlib import Path

proj, nr, ile = sys.argv[1], int(sys.argv[2]), float(sys.argv[3])
P = Path(__file__).resolve().parent.parent / "projects" / proj
d = json.loads((P / "words.json").read_text(encoding="utf-8"))
w = d["words"]
gdzie = (w[nr]["end"] + w[nr + 1]["t"]) / 2
plik = P / "audio" / "narration.wav"
with wave.open(str(plik)) as f:
    par, dane = f.getparams(), f.readframes(f.getnframes())
ramka = par.sampwidth * par.nchannels
i = int(gdzie * par.framerate) * ramka
with wave.open(str(plik), "wb") as f:
    f.setparams(par)
    f.writeframes(dane[:i] + bytes(int(ile * par.framerate) * ramka) + dane[i:])
for x in w[nr + 1:]:
    x["t"], x["end"] = round(x["t"] + ile, 3), round(x["end"] + ile, 3)
d["speech_end"] = round(d["speech_end"] + ile, 3)
(P / "words.json").write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"{proj}: {ile} s ciszy po „{w[nr]['w']}” ({gdzie:.2f} s)")
