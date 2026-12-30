"""Kontrola geometrii ujęć (story.json) przed renderem: rzeczy, które w filmie wyglądają jak „tekstury nachodzą na siebie”.

Użycie: python studio/scripts/scene_check.py studio/projects/<nazwa> [--strict]

Sprawdza każde ujęcie (bryły z vfx "props", postacie z "actors", klucze kamery):
- KAMERA W BRYLE: kamera stoi w środku pudełka (widać jego wnętrze albo pół kadru jednego koloru).
- TWARZ ZASŁONIĘTA: między kamerą a głową postaci jest bryła (siedzenie, słupek, ściana).
- POSTAĆ W BRYLE: tułów albo nogi postaci przechodzą przez bryłę (np. „siedzi” w środku fotela).
- MIGOTANIE: dwie bryły mają ścianę w tej samej płaszczyźnie i z tej samej strony (z-fighting, plamy i paski
  migające z klatki na klatkę), albo płaska bryła leży dokładnie na ziemi.
- ZA DUŻO BRYŁ: ujęcie składa się z bardzo wielu pudełek (składane modele aut, autobusów itd. wychodzą brzydko).
- GŁOWA W BRYLE: rekwizyt (także ruchomy, w punkcie startu i końca) przechodzi przez głowę postaci.
- POSTACIE NACHODZĄ: dwie postacie stoją w sobie (tułowie się przenikają), albo tak blisko, że ręce/rzecz w ręce
  wchodzą w drugą postać (przytulas, kurtka w ręce obok kogoś). Silnik nie ma pozy przytulania: stań obok, 2.4+ odstępu.
- POSTAĆ W MEBLACH SETU / W ŚCIANIE: bohater stoi albo idzie (cała ścieżka "path") przez drzewo, latarnię, ławkę, stragan,
  szafki, lodówkę, stół albo ścianę domu; to samo sprawdzane jest dla dwóch postaci, które mijają się w ruchu.
- MIEJSCE JUŻ BYŁO: każdy film dzieje się gdzie indziej (główne miejsce inne niż w 6 poprzednich filmach).
- KAMERA W MEBLACH SETU: kamera stoi w drzewie, straganie albo regale.
- ŚCIANA SETU: w secie kitchen bryła ma ścianę dokładnie na ścianie pokoju (tył z = -10.7, lewa x = -14.7) albo
  wchodzi w meble, które set stawia sam (szafki, lodówka, komoda; dressing "full"), a nie ma ich w setParams.clear.
Bryły obrócone (rotX/Y/Z, mrot*) i ruchome (to, rot*1, wobble) liczone są tylko w ostatnim punkcie (ZA DUŻO BRYŁ).
Kod wyjścia 1, gdy jest jakikolwiek błąd (DO POPRAWY). --strict: ostrzeżenia też są błędami.
"""
import json
import math
import collections
import glob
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


def moving_boxes(shot):
    """rekwizyty ruchome i obrócone o 90/0 stopni: pudełko w punkcie startu i końca (do kontroli głów)"""
    out = []
    for v in shot.get("vfx", []) or []:
        if v.get("type") != "props":
            continue
        for it in v.get("items", []) or []:
            if "to" not in it or it.get("shape", "box") not in ("box", "plate"):
                continue
            s = it.get("size", [1, 1, 1])
            if len(s) < 3:
                continue
            for p in (it.get("pos", [0, 0, 0]), it["to"]):
                out.append(([p[i] - s[i] / 2 for i in range(3)], [p[i] + s[i] / 2 for i in range(3)], it.get("color", ""), f"ruchoma bryła pos={fmt(p)} size={fmt(s)} {it.get('color', '')}"))
    return out


# meble, które set kitchen stawia sam przy dressing "full" (homeDressing.ts): (x0, x1, y1, głębokość od ściany)
KITCHEN_FURNITURE = [(-14.65, -6.2, 3.5, 2.35, "szafki kuchenne"), (-5.9, -3.3, 7.2, 2.1, "lodówka"), (9.0, 13.8, 2.9, 1.65, "komoda")]
ARM_CLIPS = {"castUpBoth", "armsUp", "reachForward", "shrugOut", "wave", "pointUp", "handUpQuick", "hug"}
KITCHEN_BACK = -10.7   # lico tylnej ściany pokoju
KITCHEN_LEFT = -14.7   # lico lewej ściany


STREET = {"road": 8, "pavement": 4.5, "z0": 14, "z1": -150, "trees": True, "lamps": True, "benches": True, "clear": []}


def street_furniture(sp):
    """drzewa, latarnie i ławki, które sunnyStreet stawia sam (ta sama pętla co w sunnyStreet.ts): (x, z), promień, wysokość, nazwa"""
    p = {**STREET, **sp}
    out, xs = [], p["road"] + 1.3
    clear = p.get("clear") or []
    def kept(cx, cz, rad):
        return any(cx + rad > min(a, c) and cx - rad < max(a, c) and cz + rad > min(b, d) and cz - rad < max(b, d) for a, b, c, d in clear)
    z, k = p["z0"] - 6, 0
    while z > p["z1"]:
        for sx in (-1, 1):
            x, odd = sx * xs, (k + (1 if sx > 0 else 0)) % 2 == 0
            if kept(x, z, 2.6 if odd and p["trees"] else 0.6):
                continue
            if p["trees"] and odd:
                out.append(((x, z), 2.3, 7.5, "drzewo"))
            elif p["lamps"]:
                out.append(((x, z), 0.4, 6.3, "latarnię"))
                if p["benches"] and k % 3 == 1 and not kept(sx * (xs + 1.6), z - 4, 1.4):
                    out.append(((sx * (xs + 1.6), z - 4), 1.4, 1.6, "ławkę"))
        z -= 11
        k += 1
    # stoliki, stragany, rowery i donice z streetLife.ts (ta sama pętla co decorSpots)
    if p.get("lively", True):
        xd, rects = p["road"] + p["pavement"] - 1.15, list(clear) + list(p.get("plain") or [])
        z, k = p["z0"] - 11.5, 0
        while z > p["z1"]:
            for sx in (-1, 1):
                odd = (k + (1 if sx > 0 else 0)) % 2 == 0
                if p["benches"] and not odd and k % 3 == 1:
                    continue
                x = sx * xd
                if any(x + 1.6 > min(a, c) and x - 1.6 < max(a, c) and z + 1.8 > min(b, d) and z - 1.8 < max(b, d) for a, b, c, d in rects):
                    continue
                kind = (k * 2 + (3 if sx > 0 else 0)) % 5
                out.append(((x, z), [1.5, 0.8, 1.2, 1.4, 0.8][kind], [5.1, 1.7, 2.2, 3.6, 2.0][kind], ["stolik z parasolem", "donicę", "rower", "stragan", "tablicę"][kind]))
            z -= 11
            k += 1
    return out


PLACES = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "params", "places.json"), encoding="utf-8"))


def place_furniture(name, sp):
    """co stoi w miejscach z params/places.json (te same koła co footprint() w places.ts): (x, z), promień, wysokość, nazwa"""
    out = []
    for kind, x, z, yaw, scale in PLACES["places"][name]["items"]:
        w, d, top, label = PLACES["kinds"][kind]
        r, long, a = min(w, d) / 2 * scale, max(w, d) * scale, math.radians(yaw)
        if not r:
            continue
        n, rounds = max(1, math.ceil(long / (2 * r))), []
        for i in range(n):
            t = 0 if n == 1 else -long / 2 + r + (long - 2 * r) * i / (n - 1)
            lx, lz = (t, 0) if w >= d else (0, t)
            rounds.append(((x + lx * math.cos(a) + lz * math.sin(a), z - lx * math.sin(a) + lz * math.cos(a)), r, top * scale, label))
        if any(cx + r > min(q[0], q[2]) and cx - r < max(q[0], q[2]) and cz + r > min(q[1], q[3]) and cz - r < max(q[1], q[3]) for (cx, cz), *_ in rounds for q in sp.get("clear") or []):
            continue
        out += rounds
    return out


def set_furniture(sh):
    sp = sh.get("setParams", {}) or {}
    return street_furniture(sp) if sh.get("set") == "sunnyStreet" else place_furniture(sh["set"], sp) if sh.get("set") in PLACES["places"] else []


def place_repeats(proj, shots):
    """każdy film gdzie indziej (Michał 22.12.2026): główne miejsce inne niż w 6 poprzednich filmach, a miejsca z ostatniego filmu
    najwyżej 30% czasu. Kolejność filmów: projects/<p>/miejsce.json, zapisuje je build-video.ts.
    Wyjątek: dalszy ciąg historii (plik kontynuacja.txt z nazwą projektu poprzedniej części) może wrócić do miejsc z tamtej części."""
    here, films = os.path.abspath(proj), []
    cont, back = os.path.join(here, "kontynuacja.txt"), set()
    if os.path.exists(cont):
        prev = os.path.join(os.path.dirname(here), open(cont, encoding="utf-8").read().strip(), "miejsce.json")
        if not os.path.exists(prev):
            return [f"film: kontynuacja.txt wskazuje na projekt bez miejsce.json: {prev}"]
        back = set(json.load(open(prev, encoding="utf-8"))["miejsca"])
    for f in glob.glob(os.path.join(os.path.dirname(here), "*", "miejsce.json")):
        films.append((json.load(open(f, encoding="utf-8")), os.path.dirname(os.path.abspath(f))))
    mine = next((m["data"] for m, d in films if d == here), "9999")
    before = [m for m, d in sorted(films, key=lambda q: q[0]["data"]) if d != here and m["data"] < mine]
    if not before:
        return []
    time = collections.Counter()
    for s in shots:
        time[s.get("set")] += s["frames"]
    main, out, total = time.most_common(1)[0][0], [], sum(time.values()) or 1
    last = [m["miejsce"] for m in before[-6:]]
    free = [p for p in [*PLACES["places"], "sunnyStreet", "tabletPlaza", "waterCourtyard", "nightField", "volcano"] if p not in last]
    if main in last and main not in back:
        out.append(f"film: MIEJSCE JUŻ BYŁO: główne miejsce {main} było w jednym z 6 ostatnich filmów; przenieś akcję, wolne są: {', '.join(free)}")
    again = sum(v for k, v in time.items() if k in before[-1]["miejsca"] and k not in back)
    if again / total > 0.3:
        out.append(f"film: MIEJSCE JUŻ BYŁO: {100 * again / total:.0f}% czasu w miejscach z poprzedniego filmu ({', '.join(before[-1]['miejsca'])}), dozwolone 30%")
    return out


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


def track(a, frames=None):
    """punkty (klatka, x, z), w których jest postać: stała pozycja albo cała ścieżka co ok. 3 klatki"""
    path = a.get("path") or []
    if len(path) < 2:
        return [(0, *a["pos"])]
    out = []
    for p, q in zip(path, path[1:]):
        n = max(1, int((q["f"] - p["f"]) / 3))
        out += [(p["f"] + (q["f"] - p["f"]) * k / n, *(p["pos"][i] + (q["pos"][i] - p["pos"][i]) * k / n for i in (0, 1))) for k in range(n)]
    return out + [(path[-1]["f"], *path[-1]["pos"])]


def pos_at(a, f):
    path = a.get("path") or []
    if len(path) < 2 or f <= path[0]["f"]:
        return (path[0]["pos"] if len(path) > 1 else a["pos"])
    for p, q in zip(path, path[1:]):
        if f <= q["f"]:
            u = (f - p["f"]) / ((q["f"] - p["f"]) or 1)
            return [p["pos"][i] + (q["pos"][i] - p["pos"][i]) * u for i in (0, 1)]
    return path[-1]["pos"]


def in_set(sh, a, sc):
    """nazwa mebla, drzewa albo ściany setu, w którą wchodzi postać (z całą ścieżką), albo None"""
    sp, half = sh.get("setParams", {}) or {}, 0.75 * sc      # połowa tułowia bez rąk
    if a.get("lift", 0) > 1.5:
        return None
    for _, x, z in track(a):
        if sh.get("set") == "sunnyStreet":
            p = {**STREET, **sp}
            if p["z1"] < z < p["z0"] and abs(x) > p["road"] + p["pavement"] - half * 0.6 and not any(min(r[0], r[2]) - 1 <= x <= max(r[0], r[2]) + 1 and min(r[1], r[3]) - 1 <= z <= max(r[1], r[3]) + 1 for r in list(p.get("clear") or []) + list(p.get("plain") or [])):
                return f"ścianę domu (x={x:.1f}, z={z:.1f})"
            for pos, rad, _, name in street_furniture(sp):
                rad = 0.4 if name == "drzewo" and 5.2 * sc < 3.6 else 1.4 if name == "drzewo" else rad * 0.85   # małe dziecko mieści się pod koroną
                if math.hypot(x - pos[0], z - pos[1]) < rad + half:
                    return f"{name} (x={pos[0]:g}, z={pos[1]:g})"
        if sh.get("set") in PLACES["places"]:
            for pos, rad, _, name in set_furniture(sh):
                if math.hypot(x - pos[0], z - pos[1]) < rad * 0.9 + half * 0.9:
                    return f"{name} (x={pos[0]:.1f}, z={pos[1]:.1f})"
            room = PLACES["places"][sh["set"]].get("room")
            if room and not (room["left"] + half < x < room["right"] - half and room["back"] + half < z < room["front"] - half):
                return f"ścianę (x={x:.1f}, z={z:.1f})"
        if sh.get("set") == "kitchen":
            if z - half < KITCHEN_BACK or x - half < KITCHEN_LEFT:
                return f"ścianę pokoju (x={x:.1f}, z={z:.1f})"
            if sp.get("dressing", "full") != "none":
                for x0, x1, _, dep, name in KITCHEN_FURNITURE:
                    if not any(max(x0, min(c)) < min(x1, max(c)) for c in sp.get("clear", []) or []) and x + half > x0 + 0.1 and x - half < x1 - 0.1 and z - 0.4 * sc < KITCHEN_BACK + dep - 0.1:
                        return f"{name} (x={x:.1f}, z={z:.1f})"
            t = sp.get("table", {})
            if t is not None:
                t = {"x": -6.4, "z": -3.0, "yaw": 90, "length": 15, "width": 2.6, **t}
                c, s, dx, dz = math.cos(math.radians(t["yaw"])), math.sin(math.radians(t["yaw"])), x - t["x"], z - t["z"]
                if abs(dx * c - dz * s) < t["length"] / 2 + half * 0.6 and abs(dx * s + dz * c) < t["width"] / 2 + half * 0.6:
                    return f"stół (x={t['x']:g}, z={t['z']:g})"
    return None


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
    fp = os.path.join(proj, "final.json")
    if os.path.exists(fp) and os.path.exists(sp):   # długość ujęć i ścieżki w klatkach zna dopiero final.json
        built = {s.get("id"): s for s in json.load(open(fp, encoding="utf-8")).get("shots", {}).get("shots", [])}
        for sh in story.get("shots", []):
            b = built.get(sh.get("id"), {})
            sh["frames"] = b.get("frames", sh.get("frames", 30))
            for a, q in zip(sh.get("actors", []) or [], b.get("actors", []) or []):
                if q.get("path"):
                    a["path"] = q["path"]
    for sh in story.get("shots", []):
        sh.setdefault("frames", 30)
        for a in sh.get("actors", []) or []:
            if any("f" not in q for q in a.get("path") or []):
                a.pop("path")                       # ścieżka na słowach, jeszcze przed build-video.ts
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
        # 3b. głowy w bryłach (statycznych i ruchomych)
        acts = [(a, actor_parts(a, cast)) for a in (sh.get("actors", []) or [])]
        for a, parts in acts:
            if not parts:
                continue
            torso, legs, head, sc = parts
            hb = ([head[0] - 0.55 * sc, head[1] - 0.6 * sc, head[2] - 0.55 * sc], [head[0] + 0.55 * sc, head[1] + 0.65 * sc, head[2] + 0.55 * sc])
            for b in bxs + moving_boxes(sh):
                o = overlap(hb[0], hb[1], b[0], b[1])
                if min(o) > 0.1 * sc:
                    errs.append(f"{sid}: GŁOWA W BRYLE: głowa {a['character']} przechodzi przez {b[3]}")
                    break
        # 3c. postacie nachodzą na siebie
        for i in range(len(acts)):
            for j in range(i + 1, len(acts)):
                (a, pa), (b, pb) = acts[i], acts[j]
                if not pa or not pb:
                    continue
                o = overlap(pa[0][0], pa[0][1], pb[0][0], pb[0][1])
                d = math.dist(a["pos"], b["pos"])
                reach = 1.9 * max(pa[3], pb[3]) + (1.0 if a.get("prop") or b.get("prop") or a.get("clips") or b.get("clips") else 0.4)
                if min(o) > 0.05:
                    errs.append(f"{sid}: POSTACIE NACHODZĄ: {a['character']} i {b['character']} stoją w sobie (odstęp {d:.1f}); rozsuń na 2.4+")
                elif d < reach and any(c.get("clip") in ARM_CLIPS for c in (a.get("clips", []) or []) + (b.get("clips", []) or [])) or (d < reach and (a.get("prop") or b.get("prop"))):
                    errs.append(f"{sid}: POSTACIE NACHODZĄ: {a['character']} i {b['character']} za blisko ({d:.1f} < {reach:.1f}) przy ruchu rąk albo rzeczy w ręce; ręka przejdzie przez drugą postać (silnik nie ma przytulania: stańcie obok)")
                elif d < reach:
                    warns.append(f"{sid}: postacie {a['character']} i {b['character']} bardzo blisko ({d:.1f} < {reach:.1f}); ręce lub rzecz w ręce wejdą w drugą postać")
        # 3c2. postacie w drzewach, meblach i ścianach setu oraz mijanie się w ruchu
        for a, parts in acts:
            hit = in_set(sh, a, parts[3]) if parts else None
            if hit:
                errs.append(f"{sid}: POSTAĆ W MEBLACH SETU: {a['character']} wchodzi w {hit}; przesuń postać albo ścieżkę, a gdy to jej drzwi lub ławka, dodaj setParams.clear")
        for i in range(len(acts)):
            for j in range(i + 1, len(acts)):
                (a, pa), (b, pb) = acts[i], acts[j]
                if not pa or not pb or not (a.get("path") or b.get("path")):
                    continue
                if abs(a.get("lift", 0) - b.get("lift", 0)) >= 3:  # sylwester78: dziecko niesione na barkach idzie razem z tatą, nad jego tułowiem
                    continue
                near = min(math.dist(pos_at(a, f), pos_at(b, f)) for f in sorted({q[0] for q in track(a) + track(b)}))
                if near < 0.95 * (pa[3] + pb[3]) and math.dist(a["pos"], b["pos"]) >= near:
                    errs.append(f"{sid}: POSTACIE NACHODZĄ: {a['character']} i {b['character']} przechodzą przez siebie w ruchu (odstęp {near:.1f}); poprowadź ścieżkę bokiem")
        # 3d. set kitchen: rekwizyty na licu ściany pokoju i w meblach setu
        if sh.get("set") == "kitchen":
            spar = sh.get("setParams", {}) or {}
            clear = spar.get("clear", []) or []
            dressed = spar.get("dressing", "full") != "none"
            for b in bxs:
                if abs(b[0][2] - KITCHEN_BACK) < EPS_PLANE or abs(b[0][0] - KITCHEN_LEFT) < EPS_PLANE:
                    errs.append(f"{sid}: MIGOTANIE ZE ŚCIANĄ SETU: {b[3]} leży dokładnie na ścianie pokoju; odsuń o 0.03")
                if not dressed:
                    continue
                for x0, x1, y1, dep, name in KITCHEN_FURNITURE:
                    if any(max(x0, min(c)) < min(x1, max(c)) for c in clear):
                        continue
                    o = overlap(b[0], b[1], [x0, 0, KITCHEN_BACK], [x1, y1, KITCHEN_BACK + dep])
                    if min(o) > 0.05:
                        errs.append(f"{sid}: BRYŁA W MEBLACH SETU: {b[3]} wchodzi w {name} (set stawia je sam; usuń bryłę albo dodaj [{x0:g}, {x1:g}] do setParams.clear)")
                        break
        # 3e. set sunnyStreet: rekwizyty w drzewach i latarniach, które set stawia sam (sunnyStreet.ts)
        if sh.get("set") == "sunnyStreet" or sh.get("set") in PLACES["places"]:
            for pos, rad, top, name in set_furniture(sh):
                for b in bxs:
                    if b[0][1] > top or b[1][1] < 0.2 or (b[1][1] - b[0][1] < 0.15 and b[1][1] < 0.6):
                        continue  # nad drzewem albo płaska warstwa na ziemi (śnieg, chodnik)
                    dx = max(b[0][0] - pos[0], 0, pos[0] - b[1][0])
                    dz = max(b[0][2] - pos[1], 0, pos[1] - b[1][2])
                    if dx * dx + dz * dz < rad * rad:
                        errs.append(f"{sid}: BRYŁA W MEBLACH SETU: {b[3]} wchodzi w {name} (x={pos[0]:.1f}, z={pos[1]:.1f}); dodaj ten kawałek do setParams.clear [x0, z0, x1, z1], nie wyłączaj trees/lamps/benches")
                        break
            # kamera w środku drzewa, straganu albo regału
            for k in sh["camera"]["keys"]:
                hit = next((n for pos, rad, top, n in set_furniture(sh) if k["pos"][1] < top and math.hypot(k["pos"][0] - pos[0], k["pos"][2] - pos[1]) < rad + 0.4), None)
                if hit and sh.get("set") in PLACES["places"]:
                    errs.append(f"{sid}: KAMERA W MEBLACH SETU: kamera {fmt(k['pos'])} stoi w: {hit}; odsuń ją albo dodaj setParams.clear")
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
    errs += place_repeats(proj, story.get("shots", []))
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
    kinds = {}
    for e in errs:
        k = e.split(": ", 2)[1] if e.count(": ") >= 2 else e
        k = k.split(":")[0]
        kinds[k] = kinds.get(k, 0) + 1
    if kinds:
        print("rodzaje błędów: " + ", ".join(f"{k} x{n}" for k, n in sorted(kinds.items(), key=lambda kv: -kv[1])))
    print(f"scene_check: {len(errs)} błędów, {len(warns)} uwag")
    sys.exit(1 if errs or (strict and warns) else 0)


if __name__ == "__main__":
    main()
