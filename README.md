# Kostka Historii: pipeline Shortsów

Prompt → scenariusz (`stories/<nazwa>/story.json`) → lektor (Piper, polskie głosy CC0) →
klockowa animacja 9:16 z napisami → upload na YouTube jako Short.

## Jak to działa
1. Claude pisze `stories/<nazwa>/story.json` i wrzuca go na `main`.
2. Akcja **Zrób Shorta** renderuje film (artefakt `shorts` do pobrania).
3. Jeśli w historii jest `"upload": true`, film trafia na kanał (prywatnie, dopóki aplikacja API nie przejdzie audytu YouTube),
   a jego ID zapisuje się w `stories/<nazwa>/uploaded.json`, żeby nie wrzucić go drugi raz.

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
