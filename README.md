# Kostka Historii: pipeline Shortsów

Prompt → scenariusz (`stories/<nazwa>/story.json`) → lektor (Piper, polskie głosy CC0) →
klockowa animacja 9:16 z napisami → upload na YouTube jako Short.

## Jak to działa (Blender 3D)
1. Claude pisze `stories/<nazwa>/story.json` i wrzuca na `main`.
2. Akcja **Zrób Shorta**:
   - `plan`: lektor Piper dla każdego zdania, plan ujęć (`kostka/plan.py`), tekstury min (`kostka/faces.py`),
   - `render`: 16 równoległych maszyn renderuje klatki w Blenderze/Cycles (`kostka/blender_render.py`),
   - `publish`: napisy słowo po słowie i montaż (`kostka/compose.py`), upload na YouTube (domyślnie publiczny).
3. ID filmu zapisuje się w `stories/<nazwa>/uploaded.json`.

Lektor: ElevenLabs (sekret `ELEVENLABS_API_KEY`, pole `eleven`: `voice` nazwa lub ID, `model` domyślnie eleven_v3, `stability`, `style`, `speed`); bez klucza albo przy błędzie zapasowo Piper. `"tts": "piper"` wymusza Pipera. Próbki głosów: akcja „Próbki głosów”.

Język filmu (od 21.12.2026): nowe filmy na zmianę po angielsku i po polsku. `studio/nastepny_jezyk.txt` = język następnego filmu; `python studio/scripts/jezyk.py studio/projects/<nazwa> [en|pl]` nadaje projektowi `jezyk.txt` i przełącza plik. Z `jezyk.txt` korzystają lektor (`lektor.yml`, `voice=auto`: PL Hubert/Karolina, EN Liam/Brian), `shorts_check.py` i wrzutka na YouTube (`defaultLanguage`). Jednorazowy temat następnego filmu w danym języku: `studio/nastepny_temat_<en|pl>.md` (czyta go Planer OpenBota; `jezyk.py` przenosi go do projektu jako `temat.md`). Szczegóły: `studio/lab/zasady-shorts.md` §13.

Muzyka: pole `music` (tajemnicza, wesola, smutna, napiecie, brak), `music_volume` (domyślnie 0.22); generowana kodem, ściszana pod lektorem.

Postacie: klockowe ludziki (nogi, tułów, ręce, kanciasta głowa) z własnymi minami.
Pola postaci: `shirt`, `pants`, `skin`, `shoes`, `hair`, `hair_style` (krotkie, grzywka, kolce, dlugie, kucyk, lyse),
`sleeves` (long/short), `jacket`, `hat`, `pattern` (paski) + `pattern_color`.
Wnętrza: pokoj, klasa, kuchnia, korytarz, sypialnia_noc. Plener: laka, wioska, ulica, plaza, pustynia, zima, zamek, noc, jaskinia.
Rekwizyty: lozko, szafa, stol, biurko, krzeslo, lawka, lodowka, lampa, telewizor, skrzynia, zegar, drzewo, choinka,
dom, latarnia, samochod, kamien, ognisko, krysztal, balwan, kaktus, wieza.

Lokalnie: `python -m kostka.render stories/<nazwa>/story.json --preview`

## Sekrety repozytorium (Settings → Secrets and variables → Actions)
- `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`

## Format story.json
- `title`, `description`, `tags`, `voice` (`pl_PL-gosia-medium` lub `pl_PL-darkman-medium`), `made_for_kids`, `upload`
- `characters`: `id`, `name`, `color`, `skin`, `legs`, opcjonalnie `hat`
- `characters`: dodatkowo `hair` (kolor włosów)
- `scenes`: `setting` (dwór: laka, wioska, zamek, noc, pustynia, zima, jaskinia, plaza, ulica;
  wnętrza: pokoj, klasa, kuchnia, korytarz), `props`, `cast` (`id` + `at` albo `from`/`to`, kratki 0–8),
  `moods` (miny postaci w scenie), `effect` (iskry, snieg, wstrzas)
- `lines`: każda linia = jedno ujęcie i jedno zdanie lektora:
  `text` (`*słowo*` = żółte wyróżnienie w napisach), `shot` (wide, medium, close), `on` (na kogo kamera),
  `mood` (normal, radosc, smutek, szok, strach, zlosc), `talk` (czy postać mówi, rusza ustami)

Styl: narracja w 1. osobie z haczykiem na początku, cięcie co zdanie, zbliżenia na miny,
napisy po 1–2 słowa na środku ekranu.

Lokalnie: `python -m kostka.render stories/bialy-kolor/story.json`

Każdy film jest oznaczany jako treść zmieniona/wygenerowana syntetycznie (`containsSyntheticMedia`).
Bez postaci, nazw i grafik z cudzych gier.

## Zasady Shortsów
Przed każdym filmem: `studio/lab/zasady-shorts.md` (haczyk, kształt historii, tempo, finał, tytuł/opis, anty-AI-slop) i kontrola `python studio/scripts/shorts_check.py studio/projects/<nazwa>`.
