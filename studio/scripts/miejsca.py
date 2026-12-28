"""Lista miejsc dla Planera: gdzie działy się ostatnie filmy i które miejsca są wolne (zasady-shorts.md §15).
usage: python studio/scripts/miejsca.py   zapisuje studio/ostatnie_miejsca.md z projects/*/miejsce.json; woła go studio-render.yml."""
import glob
import json
import os

STUDIO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
NAMES = {"funfair": "wesołe miasteczko", "beach": "plaża", "forest": "las z namiotami", "school": "klasa w szkole", "shop": "sklep", "winter": "zimowy jarmark", "rynek": "rynek z ratuszem", "podworko": "podwórko kamienic", "zimowaUlica": "zimowa ulica",
         "sunnyStreet": "ulica miasteczka", "tabletPlaza": "plac", "waterCourtyard": "dziedziniec", "nightField": "pole nocą", "volcano": "wulkan", "kitchen": "dom/kuchnia"}

films = sorted(((json.load(open(f, encoding="utf-8")), os.path.basename(os.path.dirname(f))) for f in glob.glob(os.path.join(STUDIO, "projects", "*", "miejsce.json"))), key=lambda q: q[0]["data"])[-6:]
used = [m["miejsce"] for m, _ in films]
name = lambda s: NAMES.get(s, s)
out = ["# Miejsca ostatnich filmów (plik pisze skrypt, nie zmieniaj ręcznie)", "Główne miejsce nowego filmu wybierz z listy WOLNE. Miejsca z ostatniego filmu mogą wrócić najwyżej na chwilę.", ""]
out += ["WOLNE: " + ", ".join(name(s) for s in NAMES if s not in used and s != "kitchen"), "", "ZAJĘTE (6 ostatnich filmów, od najnowszego):"]
out += [f"- {p}: {name(m['miejsce'])}" + (f" (poza tym: {', '.join(name(s) for s in m['miejsca'][1:])})" if m["miejsca"][1:] else "") for m, p in reversed(films)]
open(os.path.join(STUDIO, "ostatnie_miejsca.md"), "w", encoding="utf-8").write("\n".join(out) + "\n")
print("\n".join(out))
