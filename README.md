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

Lektor: ElevenLabs (sekret `ELEVENLABS_API_KEY`, pole `eleven`: `voice` nazwa lub ID, `model` domyślnie eleven_v3, `stability`, `style`, `speed`); bez klucza albo przy błędzie zapasowo Piper. `"tts": "piper"` wymusza Pipera. Próbki głosów: akcja „Próbki głosów”. Szukanie głosu w bibliotece ElevenLabs po opisie (frazy, płeć, wiek) z próbkami: akcja „Szukaj głosu (ElevenLabs)” (`studio/scripts/szukaj_glosu.py`), wyniki w `probki-glosow/szukanie`; wybrane ID do `studio/nastepny_glos.txt` (jeden film).

Język filmu (od 22.12.2026): wszystkie nowe filmy po polsku. `studio/nastepny_jezyk.txt` = `pl`; `python studio/scripts/jezyk.py studio/projects/<nazwa>` zapisuje w projekcie `jezyk.txt` (angielski tylko po wpisaniu `en`, gdy Michał o to poprosi). Z `jezyk.txt` korzystają lektor (`lektor.yml`, `voice=auto`: Hubert, Karolina, Jakub, Mateusz, Vincent po kolei, `studio/scripts/kolejka_glosow.py`), `shorts_check.py` i wrzutka na YouTube (`defaultLanguage`). Jednorazowy temat następnego filmu: `studio/nastepny_temat_pl.md` (czyta go Planer OpenBota; `jezyk.py` przenosi go do projektu jako `temat.md`). Lektor z emocjami: `lektor.txt`, tempo i efekty: `studio/lab/zasady-shorts.md` §14.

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

## TikTok

`.github/workflows/tiktok.yml` wrzuca na TikToka (przez Buffera, sekret `BUFFER_API_KEY`) każdy film, który wychodzi na YouTube.
Rusza po publikacji, zmianie terminu i ustawieniu miniaturki. Film z terminem jest planowany na tę samą minutę, ale dopiero gdy ma `miniatura.jpg`, publiczny leci od razu.
`miniatura.jpg` jest okładką (doklejona na ostatnie 0,2 s, bo TikTok przyjmuje tylko klatkę z filmu). Opis powstaje z `youtube.json`: tytuł, zajawka, zachęta na kanał YT i 5 hashtagów. Stan: `studio/projects/<film>/tiktok.json`. Film ze stanem „wstrzymany” nie leci, dopóki ten plik nie zostanie usunięty.
Po błędzie film nie ponawia się sam: uruchom workflow z `project=<film>`. Podgląd opisów bez wrzutki: `dry_run`.
