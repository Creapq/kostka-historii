"""Język filmu: na przemian angielski i polski (decyzja Michała 21.12.2026: mała widownia, więc raz EN, raz PL).

Stan: studio/nastepny_jezyk.txt ("en" albo "pl") = język NASTĘPNEGO nowego filmu. OpenBot (PLANER) czyta go z repo,
żeby wiedzieć, w jakim języku pisać. Projekt zapisuje swój język w studio/projects/<nazwa>/jezyk.txt.

użycie:
  python studio/scripts/jezyk.py studio/projects/<nazwa> [en|pl]
      Nadaje projektowi język (raz, na początku filmu): z argumentu (np. z linii „JĘZYK:” w zgłoszeniu)
      albo z nastepny_jezyk.txt, zapisuje jezyk.txt w projekcie i przełącza nastepny_jezyk.txt na drugi język.
      Jeśli istnieje studio/nastepny_temat_<język>.md (jednorazowy temat), przenosi go do projektu jako temat.md.
      Gdy projekt ma już jezyk.txt, niczego nie zmienia (bezpieczne przy ponownym uruchomieniu).
  python studio/scripts/jezyk.py studio/projects/<nazwa> --pokaz
      Wypisuje język projektu (en/pl), niczego nie zmienia.
  python studio/scripts/jezyk.py --nastepny
      Wypisuje język następnego filmu.
Wypisuje sam kod języka na stdout (do użycia w skryptach), komunikaty na stderr."""
import json, sys
from pathlib import Path

LANGS = ("pl", "en")
NEXT_FILE = Path(__file__).resolve().parents[1] / "nastepny_jezyk.txt"
# Jednorazowy temat dla następnego filmu w danym języku (np. adaptacja hitu z innego kanału, decyzja Michała).
# Gdy projekt dostaje ten język, plik przechodzi do projektu jako temat.md, więc działa tylko raz.
TOPIC_FILES = {lang: NEXT_FILE.parent / f"nastepny_temat_{lang}.md" for lang in LANGS}


def norm(x):
    x = (x or "").strip().lower()
    return {"en": "en", "eng": "en", "english": "en", "angielski": "en", "pl": "pl", "pol": "pl", "polish": "pl", "polski": "pl"}.get(x)


def lang_of(proj):
    """Język projektu: jezyk.txt, potem pole "language" w youtube.json, inaczej polski (wszystkie filmy sprzed 21.12.2026)."""
    proj = Path(proj)
    f = proj / "jezyk.txt"
    if f.exists():
        words = f.read_text(encoding="utf-8").split()
        if words and norm(words[0]):
            return norm(words[0])
    yt = proj / "youtube.json"
    if yt.exists():
        try:
            v = norm(json.loads(yt.read_text(encoding="utf-8")).get("language"))
            if v:
                return v
        except Exception:
            pass
    return "pl"


def next_lang():
    if NEXT_FILE.exists():
        words = NEXT_FILE.read_text(encoding="utf-8").split()
        if words and norm(words[0]):
            return norm(words[0])
    return "pl"


def main(argv):
    if not argv:
        sys.exit(__doc__)
    if argv[0] == "--nastepny":
        print(next_lang()); return
    proj = Path(argv[0])
    if "--pokaz" in argv:
        print(lang_of(proj)); return
    if not proj.is_dir():
        sys.exit(f"Nie ma projektu {proj}")
    if (proj / "jezyk.txt").exists():
        lang = lang_of(proj)
        print(f"{proj.name}: język już ustawiony ({lang}), nic nie zmieniam", file=sys.stderr)
        print(lang); return
    asked = norm(argv[1]) if len(argv) > 1 else None
    if len(argv) > 1 and not asked:
        sys.exit(f"Nieznany język {argv[1]!r} (en albo pl)")
    lang = asked or next_lang()
    (proj / "jezyk.txt").write_text(lang + "\n", encoding="utf-8")
    other = "pl" if lang == "en" else "en"
    NEXT_FILE.write_text(other + "\n", encoding="utf-8")
    topic = TOPIC_FILES[lang]
    if topic.exists():
        topic.replace(proj / "temat.md")
        print(f"{proj.name}: temat z {topic.name} przeniesiony do temat.md (zapisz też usunięcie pliku)", file=sys.stderr)
    print(f"{proj.name}: język {lang}; następny film: {other} (zapisz oba pliki w tym samym commicie)", file=sys.stderr)
    print(lang)


if __name__ == "__main__":
    main(sys.argv[1:])
