# Makieta: filmy w pełnym 3D

Silnik Blender Cycles (`bpy` 5.3.1, Python 3.13), wygląd plasteliny i winylu, 30 kl./s, 1080x1920. Film wzorcowy: `studio/projects/slimak`.

## Pliki

- `slimak.py` (klasa `Slimak`), `ludzik.py` (klasa `Ludzik`), `modele.py` (budynki, latarnie, bruk, drzewa, walizka, śluz): postacie i miejsca z metodą `poza(...)`.
- `paczki.py`: dzieli klatki na paczki dla maszyn GitHuba.
- `ujecia.py`: granice ujęć z `final.json`.
- `montaz.py`: skala, poświata, napisy, licznik u góry, kciuk „ZOSTAW LAJKA”, dźwięk.

## Projekt filmu (`studio/projects/<nazwa>`)

`script.txt`, `lektor.txt`, `words.json`, `audio/`, `pauzy.json` jak w innych filmach, a do tego:

- `film.py`: ujęcia jako funkcje `u_<nazwa>()` zwracające `anim(t, u)`. `python film.py info` wypisuje ujęcia, `python film.py <ujęcie> <wyj_%05d.jpg> 26 10 u=.1,.6` liczy szybki podgląd.
- `licznik.py` (napis u góry, kciuk, błyski), `dzwieki.py` (plan efektów i muzyki), `final.json` (ujęcia i liczba klatek).

## Droga do filmu

1. `python swiat3d/pauzy.py <nazwa>` w `studio/`, potem podglądy ujęć i poprawki.
2. Wpisz `<nazwa> 80 24` do `render.txt` i wypchnij gałąź `claude/...`: rusza „Makieta 3D - render klatek” (ok. 1,5-2 h). Same poprawki: `<nazwa> 80 24 <ujęcie> <ujęcie>`.
3. Wpisz `<nazwa> <id renderu> [<id poprawek>]` do `film.txt` i wypchnij: „Makieta 3D - montaż filmu” składa film i robi kontrolę.
4. Obejrzyj film klatka po klatce, wyślij podgląd, a po OK Michała uruchom `studio-publish.yml` z tej samej gałęzi z `run_id` montażu.

## Zasady z filmu „slimak”

- Napisy są na y 1395: ważne rzeczy przesuwaj wyżej (`PRZES` w `film.py`).
- Uderzenia i dotknięcia sprawdzaj na klatkach tuż przed i po, bo z daleka nie widać, że coś nie trafia.
- Ścieżki na mapie nie mogą ginąć w drzewach i domkach (`od()` w `makieta()`).
- Maksymalnie 20 maszyn naraz, wspólnie z innymi projektami na koncie.
