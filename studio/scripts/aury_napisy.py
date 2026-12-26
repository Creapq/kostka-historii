"""Napisy filmów z aurami: WIELKIE LITERY, po 1-2 słowa, słowa kluczowe w kolorze (projects/<p>/kolory.json: {"#hex": "słowa po spacji"}). Po build-video.ts.
Użycie (z folderu studio): python scripts/aury_napisy.py projects/<p>"""
import json, os, re, sys
P = os.path.join(sys.argv[1], "final.json"); R = lambda n: json.load(open(os.path.join(sys.argv[1], n), encoding="utf-8"))
F = R("final.json"); W = R("words.json")["words"]; OF = {w: c for c, ws in R("kolory.json").items() for w in ws.split()}
bare = lambda s: re.sub(r"[^\w'-]", "", s); fr = lambda i: max(0, round(W[i]["t"] * 30))
caps, i = [], 0
while i < len(W):
    g = [bare(W[i]["w"])]; first = i; stop = bool(re.search(r"[.,?!:”]$", W[i]["w"]))
    while not stop and i + 1 < len(W) and (len(g[-1]) <= 3 or W[i + 1]["t"] - W[first]["t"] < 0.2) and len(" ".join(g)) + len(bare(W[i + 1]["w"])) <= 10 and len(g) < 3:
        i += 1; g.append(bare(W[i]["w"])); stop = bool(re.search(r"[.,?!:”]$", W[i]["w"]))
    col = next((OF[x.lower()] for x in g if x.lower() in OF), None)
    caps.append({"w": " ".join(g).upper(), "f": fr(first), **({"e": True, "c": col} if col else {})}); i += 1
    if i < len(W) and W[i]["t"] - W[i - 1]["end"] > 0.8: caps.append({"w": "", "f": round(W[i - 1]["end"] * 30) + 6})   # bez słów: czysty ekran
k = 0
while k + 1 < len(caps):                                       # napis krótszy niż 5 klatek mignąłby nie do przeczytania: idzie razem z następnym
    a, b = caps[k], caps[k + 1]
    if a["w"] and b["w"] and b["f"] - a["f"] < 5 and len(a["w"]) + len(b["w"]) < 15: b["w"] = a["w"] + " " + b["w"]; b["f"] = a["f"]; caps.pop(k); b.update({q: a[q] for q in ("e", "c") if q in a and q not in b})
    else: k += 1
caps[0]["f"] = 0; caps.append({"w": "", "f": round(W[-1]["end"] * 30) + 18})
F["captions"] = caps; json.dump(F, open(P, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(len(caps), "napisów; najkrótszy", min(b["f"] - a["f"] for a, b in zip(caps, caps[1:])), "klatek")
