"""Kontrola wyglądu filmu wg STYLU KANAŁU (studio/lab/lessons.md, zatwierdzony przez Michała 15.12.2026).
Czyta projects/<nazwa>/final.json i cast.json. Wzór: studio/lab/styl-wzor.png.
użycie: python scripts/style_check.py projects/<nazwa> [--strict]
--strict: kod wyjścia 1, gdy coś jest „DO POPRAWY”."""
import sys, os, json, math

args = [a for a in sys.argv[1:] if not a.startswith("--")]
strict = "--strict" in sys.argv
if not args: sys.exit(__doc__)
proj = os.path.abspath(args[0])
final = json.load(open(os.path.join(proj, "final.json"), encoding="utf-8"))
shots = final["shots"]["shots"]; cast = final["shots"].get("cast", {})
issues = []
def row(ok, label, value, hint=""):
    print(f"  {'ok         ' if ok else 'DO POPRAWY '} {label:44s} {value}{('   <- ' + hint) if hint and not ok else ''}")
    if not ok: issues.append(label)

NIGHT = ("NIGHT", "DUSK", "RAIN", "INTERIOR")  # looks that a story may need instead of SUNNY_TOY
OLD_TOWN = {"fireStreet", "waterStreet"}
frames = sum(s["frames"] for s in shots) or 1
day = [s for s in shots if not any(k in s.get("look", "") for k in NIGHT)]
sunny = sum(s["frames"] for s in day if s.get("look") in ("SUNNY_TOY", "INTERIOR_BRIGHT"))
dayf = sum(s["frames"] for s in day) or 1
print(f"styl: {proj}  ({len(shots)} ujęć, {frames / 30:.0f} s)")
row(not day or sunny / dayf >= 0.8, "ujęcia dzienne w SUNNY_TOY / INTERIOR_BRIGHT (≥ 80%)", f"{100 * sunny / dayf:.0f}%", "dzień na zewnątrz = look SUNNY_TOY")
old = [s["id"] for s in shots if s.get("set") in OLD_TOWN]
row(not old, "ulica = sunnyStreet (nie fire/waterStreet)", old[:5] or "tak", "zamień set na sunnyStreet, chyba że historia wymaga innego miejsca")

# sceneria (Michał 21.12.2026 po „drzwi”: „sceneria wybrakowana i biedna”): nie wyłączaj wyposażenia setów
POOR = []
for s_ in shots:
    sp = s_.get("setParams", {}) or {}
    if s_.get("set") == "sunnyStreet":
        off = [k for k in ("trees", "lamps", "benches", "awnings") if sp.get(k) is False or sp.get(k) == 0]
        if off: POOR.append(f"{s_['id']}: ulica bez {', '.join(off)}")
    if s_.get("set") == "kitchen" and sp.get("dressing") == "none":
        POOR.append(f"{s_['id']}: dom bez wystroju (dressing none)")
row(not POOR, "pełna sceneria (ulica z drzewami, latarniami, ławkami; dom umeblowany)", POOR[:4] or "tak",
    "nie wyłączaj trees/lamps/benches; w domu zostaw dressing \"full\" i odsuń tylko kawałek ściany przez setParams.clear")
uniq = {json.dumps(s_.get("setParams", {}), sort_keys=True) + s_.get("set", "") for s_ in shots}
print(f"  info        {'różne wersje miejsc (set + setParams)':44s} {len(uniq)}")

def busy(s):
    n = len(s.get("actors", [])) + sum(c.get("count", 0) > 0 for c in s.get("crowds", []))
    props = sum(len(v.get("items", [])) for v in s.get("vfx", []) if v.get("type") == "props")
    return n >= 2 or props >= 3 or any(v.get("type") not in ("props",) for v in s.get("vfx", []))
b = sum(s["frames"] for s in shots if busy(s)) / frames
row(b >= 0.6, "dużo się dzieje (≥ 60% czasu: 2+ postacie, tłum, rekwizyty lub efekty)", f"{100 * b:.0f}%", "dodaj tło: ludzi, tłum, rekwizyty, chmurki, ptaki")
empty = [s["id"] for s in shots if not s.get("actors") and not s.get("crowds")]
row(len(empty) <= max(2, len(shots) // 10), "mało pustych ujęć (bez postaci)", len(empty), f"np. {empty[:4]}")

first = shots[0]; cam = first["camera"]["keys"][0]["pos"]
acts = first.get("actors", [])
dist = min((math.dist(cam, [a["pos"][0], 4.5, a["pos"][1]]) for a in acts), default=99)
row(bool(acts) and dist <= 10, "pierwszy kadr: bohater blisko (≤ 10)", f"{dist:.1f}", "okładka jak miniaturka: bohater blisko, wyraźna mina")
row(first.get("look") == "SUNNY_TOY" or any(k in first.get("look", "") for k in NIGHT), "pierwszy kadr: słońce (SUNNY_TOY)", first.get("look"))

bald = [k for k, c in cast.items() if not c.get("creature") and c.get("hair", {}).get("style") == "bald"]
row(len(bald) <= 1, "postacie z fryzurą lub czapką", bald or "wszystkie", "łysy najwyżej jeden, jeśli historia tego chce")
cols = {c.get("outfit", {}).get("torso", {}).get("color", "").lower() for c in cast.values()}
row(len(cols) >= min(len(cast), 3), "kolorowe, różne ubrania", f"{len(cols)} kolorów na {len(cast)} postaci", "każda postać inny, nasycony kolor")
# każda postać inna (Michał 22.12.2026: „każda inaczej wyglądała”); wersje tej samej osoby mają wspólny początek nazwy (zosia, zosiaWild)
def traits(c):
    o, g = c.get("outfit", {}), c.get("gear", {}) or {}
    return {"fryzura": c.get("hair", {}).get("style"), "kolor włosów": (c.get("hair", {}).get("color") or "").lower(), "ubranie": ((o.get("torso", {}).get("color") or "").lower()),
            "krój": o.get("torso", {}).get("kind"), "spodnie": (o.get("legs", {}).get("color") or "").lower(), "skóra": (c.get("skin") or "").lower(),
            "wzrost": round(c.get("scale", 1.0) * 5), "dodatki": tuple(sorted(k for k in g if k not in ("lashes", "stain")))}
twins, names = [], list(cast)
for i, a in enumerate(names):
    for b in names[i + 1:]:
        if a.lower().startswith(b.lower()) or b.lower().startswith(a.lower()): continue
        ta, tb = traits(cast[a]), traits(cast[b]); same = [k for k in ta if ta[k] == tb[k]]
        if ta["ubranie"] == tb["ubranie"] and ta["fryzura"] == tb["fryzura"] or len([k for k in ta if k not in ("dodatki", "krój") and ta[k] == tb[k]]) >= 4: twins.append(f"{a}/{b} ({', '.join(same)})")
row(not twins, "każda postać wygląda inaczej", twins[:4] or "tak", "zmień fryzurę, kolor ubrania, wzrost albo daj okulary, czapkę, szalik")
lash = [k for k, c in cast.items() if c.get("gear", {}).get("lashes")]
print(f"  info        {'rzęsy (gear.lashes) mają':44s} {lash or 'nikt'}   <- daj je kobietom i dziewczynkom")
print(f"\n{'WSZYSTKO OK' if not issues else str(len(issues)) + ' do poprawy'}; wzór: studio/lab/styl-wzor.png")
if strict and issues: sys.exit(1)
