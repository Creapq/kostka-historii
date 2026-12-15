# Zasady Shortsów (z researchu, 2026-12-14)

Czytaj przed każdym filmem, razem z `lessons.md`. Tekst sprawdzaj skryptem
`python scripts/shorts_check.py projects/<nazwa>` (sprawdza script.txt i youtube.json).
Źródła: vidIQ „Jak uciec z KAŻDEGO więzienia wyświetleń” (fEeZhVkvywI), „How to Make Viral In This Town Shorts
Using Claude” (qGhhl_mp5Pk), Poorsonpan „3 ways… ai slop” (__dIX8DJ3dY), Phenix „In This Town Videos Are Hiding
Something” (n1wU-PsRygY), Zostać Youtuberem „Masz mały kanał” (KJQIQQvmQtc), vidIQ/OpusClip/Social Media Examiner,
zasady YouTube o „inauthentic content” (od 16.07.2026).

## 1. Pomysł: jedna zasada świata
- Jedna dziwna zasada, która rodzi pytanie „i co wtedy?”. Jak nie rodzi, pomysł odpada.
- Temat ma być zrozumiały dla każdego, bez znajomości niszy (szeroka publika = dalsze zasięgi).
- Każdy film inny niż poprzednie: inna zasada, inne imiona, inne miejsca, inny rodzaj zwrotu.
  Szablon, w którym zmieniają się tylko rzeczowniki, YouTube traktuje jako „inauthentic” (bez monetyzacji).

## 2. Haczyk (0–3 s)
- Pierwsze zdanie = zasada świata, powiedziana jak coś zupełnie normalnego. Bez powitań, „cześć”, „dawno temu”.
- Pierwszy kadr = najmocniejszy obraz: zasada widoczna na ekranie, postać w zbliżeniu, ruch kamery od 1. klatki.
  Pierwsza klatka to też miniatura w feedzie, więc ma być czytelna bez dźwięku.
- Zasadę POKAZUJ w świecie: jeśli to liczba nad głową, wisi nad każdym w każdym ujęciu.

## 3. Kształt historii (najlepsze „In This Town”)
zasada → życie pod zasadą (3 przykłady, coraz absurdalniej, z żartem) → ja, wyjątek → „aż pewnego dnia” coś
się psuje → 2 nieudane próby, stawka rośnie → zwrot → krótki finał.
- Zasiej 2–3 drobiazgi na początku (przedmiot, zdanie, ksywka), które wracają w finale. Najlepszy zwrot to
  szczegół, który widz widział od początku („Niewidomi nie zapalają zapałek”).
- Powracający gag/słowo (jak „Hus” w hicie o imionach) zamiast tłumaczenia.
- Co 15–20 s nowa rzecz: przeszkoda, żart, odkrycie. Środek filmu to miejsce, gdzie widzowie odpadają.

## 4. Czego NIE robić (AI slop wg widzów)
- Morał na końcu („najlepsze życzenie to takie, które pomaga wszystkim”). Finał pokazuje, nie tłumaczy.
- Ckliwość pod publiczkę (chore dziecko, ratowanie zwierzątka) i szokowanie dla wyświetleń: YouTube nazywa to
  „off-putting” i zdejmuje monetyzację.
- Generyczne imiona i zdania-wypełniacze, opisywanie głosem tego, co widać.
- Martwe, brzydkie twarze: każda postać ma żywą minę, mruga, mówi ustami, patrzy na coś.
- Statyczny kadr. Kamera rusza się w każdym ujęciu (najazdy, czasem ostre doskoki na słowo, lekki przechył).
- Ciemne zwroty (rodzic oddaje dziecko) działają u konkurencji, ale my trzymamy humor i ciepło: bez przemocy.

## 5. Tempo i długość
- Jedno zdanie = jedno ujęcie, cel ~35 cięć/min (echo: 29). Zdania 3–10 słów, max 14.
- Trend „In This Town”: 2–3 min (dużo czasu oglądania). Ogólne porady: najkrótsza wersja, która niesie pomysł.
  U nas: 60–150 s; wytnij każde zdanie, bez którego nic się nie zmienia (pierwszy szkic zwykle o ~20–30 %).
- Pauzy krótkie (tighten_pauses.py). Napisy słowo po słowie, duże, kontrastowe, wyróżnienia na żółto.

## 6. Koniec
- Short po prostu się kończy: ostatnie zdanie krótkie (≤ 10 słów), zmienia sens początku, potem cięcie.
- Bez „dzięki za obejrzenie”, „subskrybuj”, „daj łapkę”, „część 2 wkrótce” w lektorze. Wezwanie najwyżej jako
  przypięty komentarz.
- Dobrze, gdy ostatni obraz/zdanie łączy się z pierwszym (pętla = dodatkowe odtworzenia), ale nie na siłę.

## 7. Tytuł, opis, tagi
- Tytuł ≤ 50 znaków, ciekawość + zasada świata, bez zdradzania finału, max 1 emoji. Polski język, bez CAPSLOCKA całości.
- Opis: 1–2 zdania haczyka (słowa kluczowe naturalnie), linia o serii/kanale, informacja o AI, 2–3 hashtagi.
- Tagi: 5–10 trafnych, bez upychania.
- Po publikacji dodaj „powiązany film” (inny nasz Short) w YouTube Studio.
- Oznaczenie „treści syntetyczne” nie jest wymagane dla kreskówek, ale u nas i tak jest ustawiane (upload.py).

## 8. Kanał i analiza
- Jedna nisza: klockowe historie z jedną zasadą świata. Seria „Zagadka narodzin” wstrzymana do czasu, aż
  zbierze się 10 filmów „W moim mieście…” (decyzja Michała 15.12.2026); potem testujemy ją osobno.
- Ocena serii dopiero po ~10 filmach, ocena pojedynczego filmu dopiero 72 h po publikacji.
- Po 2–3 dniach sprawdź w Studio: „Obejrzane vs przesunięte” (słaby = słaby haczyk/pierwszy kadr), wykres
  utrzymania (spadek w środku = nudny środek, spadek na końcu = za długi finał).
- Utknięcie na ~1 tys.: zmień coś istotnego (temat albo formę), nie wrzucaj więcej tego samego.
  Na ~10 tys.: temat musi obchodzić kogoś spoza niszy. Na ~30 tys.: wytnij sekundy, gdzie ludzie odpadają.
- Co zadziałało (temat, typ zwrotu, ksywka), powtórz mechanizm w następnym filmie, nie treść.

## 9. Publikacja (strategia od 15.12.2026, decyzja Michała)
Dane z 1. dnia kanału: 5 Shortów publicznych w 7 h. Echo 1433 i Biały kolor 1094 wyświetleń, a filmy wrzucone
niedługo po nich 20, 9 i 4. YouTube testuje każdy film osobno na małej grupie; „więzienia kanału” nie ma.
- Najwyżej 1 Short publicznie na dzień, około 17:00–19:00 czasu polskiego. Nigdy dwa w odstępie krótszym niż 24 h.
  Gotowe filmy czekają jako niepubliczne. Po OK Michała uruchamia się yt-publikuj.yml z privacy=zaplanuj
  (domyślne): film dostaje termin na najbliższą wolną 17:00 i YouTube sam go upublicznia.
- W komentarzu po niepublicznej wrzutce napisz: „Po obejrzeniu uruchom yt-publikuj.yml (project=<nazwa>,
  privacy=zaplanuj) — film sam wyjdzie o najbliższej wolnej 17:00.” Nie proponuj privacy=public.
- Tytuł zawiera zasadę świata albo jej zapowiedź (jak „W moim mieście…”, „Skała, która odpowiada…”).
- Filmów nie usuwaj i nie wrzucaj ponownie (YouTube może uznać to za spam). Słaby film zostaje, wnioski idą do
  następnego.
- Po publikacji sprawdź w Studio pole „Odbiorcy”: YouTube potrafi sam oznaczyć klockowy film jako „dla dzieci”
  (stało się z Białym kolorem i Niedzielą), co wyłącza komentarze i zawęża zasięg. Wtedy zmienić albo poprosić
  o weryfikację.
