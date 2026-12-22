"""Napisy filmu „zero”: WIELKIE LITERY, po 1-2 słowa, słowa kluczowe w kolorze. Uruchamiać po build-video.ts (poprawia final.json).
usage: python projects/zero/napisy.py"""
import json, os, re
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "final.json")
F = json.load(open(P, encoding="utf-8")); W = json.load(open(P.replace("final", "words"), encoding="utf-8"))["words"]
BLUE, RED, VIO, GOLD, ORA = "#4FC3FF", "#FF3B30", "#C06BFF", "#FFD91F", "#FF9A2E"
COL = {BLUE: "zero zera aura zerem kryształu kryształ licznik wstałem mój świeczkę", RED: "kasjan król króla rogaty rogatego dziewięćdziesiąt siedem promień kolana kolanach uderzył rykiem mur",
       VIO: "potwora potwór góra góry oczy nikogo pokazał drugą część", GOLD: "raz spodnie siedemnaście oddał róg przekręcił", ORA: "śmiechem śmiała niebo ziemia pięść dachy wkurzył wylatujesz pył"}
OF = {w: c for c, ws in COL.items() for w in ws.split()}
bare = lambda s: re.sub(r"[^\w'-]", "", s)
fr = lambda i: max(0, round(W[i]["t"] * 30))
caps, i = [], 0
while i < len(W):
    g = [bare(W[i]["w"])]; first = i; stop = bool(re.search(r"[.,?!”]$", W[i]["w"]))
    # krótkie słowo dokleja się do następnego, żeby napis nie migał
    while not stop and i + 1 < len(W) and (len(g[-1]) <= 3 or W[i + 1]["t"] - W[first]["t"] < 0.2) and len(" ".join(g)) + len(bare(W[i + 1]["w"])) <= 10 and len(g) < 3:
        i += 1; g.append(bare(W[i]["w"])); stop = bool(re.search(r"[.,?!”]$", W[i]["w"]))
    col = next((OF[x.lower()] for x in g if x.lower() in OF), None)
    caps.append({"w": " ".join(g).upper(), "f": fr(first), **({"e": True, "c": col} if col else {})}); i += 1
caps[0]["f"] = 0; caps[-1]["w"] += "?"
F["captions"] = caps; json.dump(F, open(P, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(len(caps), "napisów; najkrótszy", min(b["f"] - a["f"] for a, b in zip(caps, caps[1:])), "klatek"); print(" | ".join(c["w"] for c in caps))
