"""Kontrola geometrii ujęć (story.json) przed renderem: rzeczy, które w filmie wyglądają jak „tekstury nachodzą na siebie”.

Użycie: python studio/scripts/scene_check.py studio/projects/<nazwa> [--strict]

Sprawdza każde ujęcie (bryły z vfx "props", postacie z "actors", klucze kamery):
- KAMERA W BRYLE: kamera stoi w środku pudełka (widać jego wnętrze albo pół kadru jednego koloru).
- TWARZ ZASŁONIĘTA: między kamerą a głową postaci jest bryła (siedzenie, słupek, ściana).
- POSTAĆ W BRYLE: tułów albo nogi postaci przechodzą przez bryłę (np. „siedzi” w środku fotela).
- MIGOTANIE: dwie bryły mają ścianę w tej samej płaszczyźnie i z tej samej strony (z-fighting, plamy i paski
  migające z klatki na klatkę), albo płaska bryła leży dokładnie na ziemi.
- ZA DUŻO BRYŁ: ujęcie składa się z bardzo wielu pudełek (składane modele aut, autobusów itd. wychodzą brzydko).
Bryły obrócone (rotX/Y/Z, mrot*) i ruchome (to, rot*1, wobble) liczone są tylko w ostatnim punkcie (ZA DUŻO BRYŁ).
Kod wyjścia 1, gdy jest jakikolwiek błąd (DO POPRAWY). --strict: ostrzeżenia też są błędami.
"""
import json
import math
import os
import sys

EPS_PLANE = 0.004      # ściany bliżej niż tyle uznajemy za jedną płaszczyznę
MIN_AREA = 0.02        # mniejsze wspólne kawałki ścian pomijamy
MAX_PROPS = 140        # więcej brył w jednym ujęciu = model zbyt skomplikowany
ROT_KEYS = ("rotX", "rotY", "rotZ", "mrotX", "mrotY", "mrotZ", "rotX1", "rotY1", "rotZ1", "wobble", "to")


def boxes_of(shot):
    """statyczne, nieobrócone pudełka ujęcia jako (min, max, kolor, opis)"""
    out, total = [], 0
    for v in shot.get("vfx", []) or []:
        if v.get("type") != "props":
            continue
        for it in v.get("items", []) or []:
            total += 1
            if it.get("shape", "box") not in ("box", "plate"):
                continue
            if any(k in it and it[k] not in (0, None) for k in ROT_KEYS):
                continue
            p, s = it.get("pos", [0, 0, 0]), it.get("size", [1, 1, 1])
            if len(s) < 3:
                continue
            lo = [p[i] - s[i] / 2 for i in range(3)]
            hi = [p[i] + s[i] / 2 for i in range(3)]
            out.append((lo, hi, it.get("color", "#8a7a6a"), f"bryła pos={fmt(p)} size={fmt(s)} {it.get('color', '')}"))
    return out, total


def fmt(v):
    return "[" + ", ".join(f"{x:g}" for x in v) + "]"


def inside(pt, b, m=0.05):
    return all(b[0][i] + m < pt[i] < b[1][i] - m for i in range(3))


def seg_hits(a, c, b, t0=0.02, t1=0.96):
    """czy odcinek a→c przecina pudełko b (slab test) w części t0..t1"""
    lo, hi = t0, t1
    for i in range(3):
        d = c[i] - a[i]
        if abs(d) < 1e-9:
            if a[i] <= b[0][i] or a[i] >= b[1][i]:
                return False
            continue
        ta, tb = (b[0][i] - a[i]) / d, (b[1][i] - a[i]) / d
        if ta > tb:
            ta, tb = tb, ta
        lo, hi = max(lo, ta), min(hi, tb)
        if lo >= hi:
            return False
    return True


def covered(bxs, ax, side, plane, a, b, i, j):
    """czy wspólny kawałek ściany przykrywa trzecia bryła leżąca tuż za nią (ściana niewidoczna)"""
    lo = [max(a[0][q], b[0][q]) for q in range(3)]
    hi = [min(a[1][q], b[1][q]) for q in range(3)]
    for k, c in enumerate(bxs):
        if k in (i, j):
            continue
        if abs(c[1 - side][ax] - plane) > EPS_PLANE:
            continue
        if all(c[0][q] - EPS_PLANE <= lo[q] and hi[q] <= c[1][q] + EPS_PLANE for q in range(3) if q != ax):
            return True
    return False


def overlap(a_lo, a_hi, b_lo, b_hi):
    return [max(0.0, min(a_hi[i], b_hi[i]) - max(a_lo[i], b_lo[i])) for i in range(3)]


def actor_parts(a, cast):
    ch = cast.get(a["character"], {}) if isinstance(cast, dict) else {}
    sc = a.get("scale", ch.get("scale", 1.0) if isinstance(ch, dict) else 1.0)
    lift = a.get("lift", 0.0)
    x, z = a["pos"]
    yaw = math.radians(a.get("yaw", 0) or 0)
    if abs(a.get("pitch", 0) or 0) > 20:
        return None  # leżąca postać: pomijamy
    # szerokość w osi x/z zależnie od obrotu (tułów 2 szer., ręce razem 4, głębokość 1)
    w, d = 2.0 * sc, 1.0 * sc
    hx = abs(math.cos(yaw)) * w / 2 + abs(math.sin(yaw)) * d / 2
    hz = abs(math.sin(yaw)) * w / 2 + abs(math.cos(yaw)) * d / 2
    torso = ([x - hx, lift + 2.0 * sc, z - hz], [x + hx, lift + 4.0 * sc, z + hz])
    legs = ([x - hx, lift + 0.15 * sc, z - hz], [x + hx, lift + 2.0 * sc, z + hz])
    head = [x, lift + 4.56 * sc, z]
    return torso, legs, head, sc


def in_view(cam, tgt, pt, fov_deg, aspect=720 / 1280):
    f = [tgt[i] - cam[i] for i in range(3)]
    v = [pt[i] - cam[i] for i in range(3)]
    nf = math.sqrt(sum(c * c for c in f)) or 1
    nv = math.sqrt(sum(c * c for c in v)) or 1
    cos = sum(f[i] * v[i] for i in range(3)) / (nf * nv)
    half = math.radians(fov_deg) / 2
    hfov = math.atan(math.tan(half) * aspect)
    return cos > math.cos(max(half, hfov) * 1.0)


def check(proj):
    sp = os.path.join(proj, "story.json")
    if os.path.exists(sp):
        story = json.load(open(sp, encoding="utf-8"))
    else:  # sam final.json: {"shots": {"shots": [...]}}
        story = json.load(open(os.path.join(proj, "final.json"), encoding="utf-8")).get("shots", {})
    cast = {}
    cp = os.path.join(proj, "cast.json")
    if os.path.exists(cp):
        cast = json.load(open(cp, encoding="utf-8"))
    errs, warns = [], []
    for sh in story.get("shots", []):
        sid = sh.get("id", "?")
        bxs, total = boxes_of(sh)
        if total > MAX_PROPS:
            warns.append(f"{sid}: ZA DUŻO BRYŁ ({total}); zamiast składać model z pudełek pokaż rzecz prościej albo z innego kadru")
        cam = sh.get("camera", {})
        keys = cam.get("keys", [])
        fov = cam.get("fov", 47)
        # 1. kamera w bryle
        for k in keys[:1] + keys[-1:]:
            for b in bxs:
                if inside(k["pos"], b):
                    errs.append(f"{sid}: KAMERA W BRYLE ({b[3]}), kamera {fmt(k['pos'])}")
                    break
        # 2./3. postacie
        for i, a in enumerate(sh.get("actors", []) or []):
            parts = actor_parts(a, cast)
            if not parts:
                continue
            torso, legs, head, sc = parts
            who = a["character"]
            for b in bxs:
                o = overlap(torso[0], torso[1], b[0], b[1])
                if min(o) > 0.12 * sc:
                    errs.append(f"{sid}: POSTAĆ W BRYLE: tułów {who} przechodzi przez {b[3]}")
                    break
                o = overlap(legs[0], legs[1], b[0], b[1])
                if min(o) > 0.2 * sc:
                    warns.append(f"{sid}: nogi {who} w bryle ({b[3]}); daj lift albo odsuń")
                    break
            for k in keys[:1] + keys[-1:]:
                if not in_view(k["pos"], k["target"], head, fov):
                    continue
                for b in bxs:
                    if inside(head, b, 0):
                        continue
                    if seg_hits(k["pos"], head, b):
                        msg = f"{sid}: TWARZ ZASŁONIĘTA: {who} za {b[3]}"
                        (errs if i == 0 else warns).append(msg)
                        break
                else:
                    continue
                break
        # 4. migotanie (coplanarne ściany z tą samą normalną)
        seen = set()
        for i in range(len(bxs)):
            a = bxs[i]
            for ax in range(3):
                for side in (0, 1):
                    pa = a[side][ax]
                    if side == 1 and abs(pa) < EPS_PLANE and ax == 1:
                        o1 = [(a[1][j] - a[0][j]) for j in range(3) if j != ax]
                        if o1[0] * o1[1] > MIN_AREA and a[1][1] - a[0][1] < 0.05:
                            errs.append(f"{sid}: MIGOTANIE: płaska {a[3]} leży dokładnie na ziemi (podnieś o 0.02)")
                    for j in range(i + 1, len(bxs)):
                        b = bxs[j]
                        if abs(b[side][ax] - pa) > EPS_PLANE:
                            continue
                        o = overlap(a[0], a[1], b[0], b[1])
                        area = 1.0
                        for q in range(3):
                            if q != ax:
                                area *= o[q]
                        if side == 0 and ax == 1 and pa <= EPS_PLANE:
                            continue  # spody brył na ziemi: niewidoczne
                        if area > MIN_AREA and a[2].lower() != b[2].lower() and not covered(bxs, ax, side, pa, a, b, i, j):
                            key = (i, j)
                            if key not in seen:
                                seen.add(key)
                                errs.append(f"{sid}: MIGOTANIE: {a[3]} i {b[3]} mają wspólną ścianę (oś {'xyz'[ax]}={pa:g}); przesuń jedną o 0.02 albo zmień grubość")
    return errs, warns


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    strict = "--strict" in sys.argv
    if not args:
        print(__doc__)
        sys.exit(2)
    errs, warns = check(args[0])
    errs, warns = list(dict.fromkeys(errs)), list(dict.fromkeys(warns))
    # te same powody z wielu ujęć: pokaż wszystkie, ale skróć listę na ekranie
    for e in errs[:80]:
        print("DO POPRAWY", e)
    if len(errs) > 80:
        print(f"... i jeszcze {len(errs) - 80} błędów")
    for w in warns[:40]:
        print("UWAGA", w)
    if len(warns) > 40:
        print(f"... i jeszcze {len(warns) - 40} uwag")
    print(f"scene_check: {len(errs)} błędów, {len(warns)} uwag")
    sys.exit(1 if errs or (strict and warns) else 0)


if __name__ == "__main__":
    main()
