"""Oś czasu: linie lektora + pauzy (po pytaniach 5, 7, 9 czas na odpowiedź) -> os.json"""
import json
from pathlib import Path
H = Path(__file__).resolve().parent; P = H.parent; FPS = 24
ws = json.load(open(P/"words.json"))["words"]; Z = {}; G = []; t = .05; i = 0
PRZED = {2: .35, 3: .5, 4: .45, 5: .35, 6: 1.5, 7: .45, 8: 1.5, 9: .5, 10: 1.5, 11: .6, 12: .35, 13: .4, 14: .45, 15: .5, 16: .9, 17: .8, 18: .5}
for n, l in enumerate((P/"script.txt").read_text().strip().splitlines(), 1):
    k = len(l.split()); w = ws[i:i+k]; i += k; a = w[0]["t"]; t += PRZED.get(n, .3) if n > 1 else 0
    Z[str(n)] = [round(t, 3), round(t+w[-1]["end"]-a, 3)]; G.append(dict(n=n, src=a, end=w[-1]["end"], t=t, slowa=[dict(w=x["w"], t=round(t+x["t"]-a, 3), end=round(t+x["end"]-a, 3)) for x in w])); t += w[-1]["end"]-a
Z["koniec"] = [t+1.3]
json.dump(dict(fps=FPS, n=round((t+1.3)*FPS), Z=Z, glosy=G), open(H/"os.json", "w"), ensure_ascii=False, indent=1)
if __name__ == "__main__":
    print(t+1.3, i, len(ws)); [print(g["n"], " ".join(f'{j}{x["w"]}@{x["t"]:.2f}' for j, x in enumerate(g["slowa"]))) for g in G]
