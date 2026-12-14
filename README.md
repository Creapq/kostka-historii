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
- `scenes`: `text` (lektor + napisy), `setting` (laka, wioska, zamek, noc, pustynia, zima, jaskinia, plaza),
  `props` (drzewo, choinka, dom, wieza, skrzynia, kamien, kaktus, balwan, ognisko, krysztal),
  `cast` (`id` + `at` albo `from`/`to` w kratkach 0–8), `speaker`, `effect` (iskry, snieg)

Lokalnie: `python -m kostka.render stories/test-pierwszy/story.json`

Każdy film jest oznaczany jako treść zmieniona/wygenerowana syntetycznie (`containsSyntheticMedia`).
Bez postaci, nazw i grafik z cudzych gier.
