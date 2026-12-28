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
- (Od 26.12.2026 lajk tylko jako znak na ekranie, bez prośby lektora, §17.)
- Bez „dzięki za obejrzenie”, „subskrybuj”, „daj łapkę”, „część 2 wkrótce” w lektorze. Wezwanie najwyżej jako
  przypięty komentarz.
- Dobrze, gdy ostatni obraz/zdanie łączy się z pierwszym (pętla = dodatkowe odtworzenia), ale nie na siłę.

## 7. Tytuł, opis, tagi
- Tytuł ≤ 50 znaków, ciekawość + zasada świata, bez zdradzania finału, max 1 emoji. Polski język, bez CAPSLOCKA całości.
- Opis: 1–2 zdania haczyka (słowa kluczowe naturalnie), linia o serii/kanale, informacja o AI, na końcu 3–5 hashtagów.
- **Hashtagi (Michał 21.12.2026): NIGDY #shorts, #short, #youtubeshorts** (YouTube sam rozpoznaje Shorta po formacie, a te
  hashtagi zajmują miejsce i nic nie dają). Zamiast nich hashtagi z TEMATU filmu, żeby trafił do ludzi, którzy szukają tego
  tematu: co najmniej 2–3 z rzeczy, miejsca, sytuacji albo emocji z historii (np. dla „drzwi”: #drzwi #zima #tata #rodzina),
  najwyżej 1–2 ogólne (#animacja, #historyjka). Pierwsze 3 hashtagi YouTube pokazuje nad tytułem, więc najmocniejsze
  tematyczne idą pierwsze. Hashtagów nie ma w tytule. upload.py i tak wycina #shorts z tytułu, opisu i tagów.
- Tagi: 5–10 trafnych, z tematu (bez „shorts”), bez upychania.
- **Tytuł zostawia otwartą sprawę do finału (23.12.2026).** Zasada świata plus coś niedokończonego, np. „Twoja aura budzi potwora.
  Ja miałem zero”: widz zostaje, żeby poznać wynik. Finał musi to domknąć, a tytuł nie zdradza wyniku. Puste „zobacz, co na końcu”
  odpada. Gdy brakuje miejsca, ważniejsza jest konkretna zasada (§11).
- **Miniaturka pracuje poza feedem Shorts (23.12.2026).** W feedzie jej nie widać, ale widać ją na stronie głównej, w wyszukiwarce
  i na kanale, skąd wyświetlenia mogą przychodzić jeszcze długo po publikacji. YouTube przycina tam górę i dół, więc napis, twarz
  i najważniejszy przedmiot mieszczą się między 300. a 1620. pikselem wysokości (obraz 1080×1920). Miniaturkę robi Dizajner.
  Źródła tych dwóch rad: Money Guy „The RIGHT Way to Upload Shorts in 2026” (a-yeaMDQN8w, wskazał Michał; liczby autora
  niesprawdzone), pole bezpieczne: Creator Insider 27.11.2026 (środek 2:3) i vidIQ (ok. 380 px od góry i dołu); 300 px to nasz wybór.
- Z tego samego filmu NIE bierzemy: „nie klikaj w dźwięk” (sztuczne klikanie), „tylko z telefonu” (miniaturkę ustawia
  `yt-miniatura.yml`), „nigdy prywatny, bo YouTube nie sprawdzi praw” (pomoc YouTube tego nie potwierdza, a film z terminem jest prywatny).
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
Aktualizacja 15.12 wieczór: Niedziela z 20 urosła do 1371, więc bliski termin wrzutki NIE był główną przyczyną
słabych wyników (szczegóły w §11 i `analiza-filmow.md`). Zasada 1 Short dziennie zostaje, ale z innego powodu:
każdy film dostaje własny, czysty test i łatwo go potem ocenić.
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

## 10. Kanał poniżej 1000 subów (Zostać Youtuberem, „Jeśli masz mniej niż 1000 subów, NIGDY tego nie rób”, 15.12.2026)
- **Cierpliwość.** Wyniki przychodzą po miesiącach, nie po dniu. Nie zmieniamy kierunku po jednym słabym filmie;
  oceniamy film po 72 h, serię po ~10 filmach (§8).
- **Po słabym filmie analiza, nie „wrzuć więcej”.** Dopisz wpis w `analiza-filmow.md` (szablon tam): temat, format,
  tytuł, pierwszy kadr/miniatura, pierwsze zdanie, długość. Wskaż JEDNĄ najbardziej prawdopodobną przyczynę i zmień
  ją w następnym filmie. Nie zmieniaj wszystkiego naraz, bo nie będzie wiadomo, co pomogło.
- **AI to narzędzie, nie autor.** Zasada świata i zwrot muszą być wyraźnie nasze: nie bierz pierwszego pomysłu
  z automatu. Zanim powstanie scenariusz, zapisz w `beats.md` linię `Autorskie:` (co w tym pomyśle jest nowe,
  czego nie ma w 10 typowych „In This Town”). Z kilku propozycji AI wybierz i przerób, nie kopiuj 1:1.
- **Początek dowozi obietnicę tytułu.** To, co obiecuje tytuł i pierwszy kadr, widz słyszy i widzi w pierwszych
  2 zdaniach. Bez powitań, przedstawiania kanału i próśb o suby (kontrola: „tytuł = to, co słychać w 1.–2. zdaniu”,
  „początek bez próśb o suby”).
- **Nie kopiuj hitów w ciemno.** Najpierw ustal w `analiza-filmow.md`, CZEMU hit zadziałał (np. zasada w tytule,
  prosty obraz), i powtórz ten mechanizm z nową zasadą. Kopia tematu = szablon (§1, „inauthentic content”).
- **Każdy film samodzielny.** Bez „w poprzednim filmie”, „część 2”, „odc. 3”, numerów w tytule, „pamiętacie
  Skałę?”. Widz z feedu nie zna innych filmów (kontrola: „samodzielny”, „tytuł/opis bez numerów i nawiązań”).

## 11. Co odróżniało hity (dane publiczne z YouTube, 15.12.2026 ok. 22:00)
| Film | Wyśw. | Polub. | Dł. | Tytuł |
|---|---|---|---|---|
| Echo | 1508 | 51 | 149 s | Echo Odpowiada Na Pytania 🗣️ |
| Niedziela | 1371 | 22 | 36 s | W moim mieście w niedzielę nie wolno się ruszać… |
| Biały kolor | 1191 | 9 | 39 s | W moim mieście dostajesz kolor włosów w 12. urodziny… |
| Chmurka | 1142 (w kilka godzin) | 24 | 125 s | W tym mieście każdy ma myśli nad głową ☁️ |
| Guzik | 13 | 2 | 124 s | Nikt nie wie, po co naciskamy ten guzik 🔴 |
| Newton | 8 | 1 | 74 s | Nikt nie dawał mu szans do rana 👶 |
Wnioski (mała próba, bez danych z Analytics, więc to hipotezy do sprawdzenia na kolejnych filmach):
- **Tytuł mówi zasadę świata wprost** i jest konkretnym obrazem (skała odpowiada, kolor włosów, myśli nad głową).
  Oba słabe tytuły zaczynają się mglistym „Nikt nie…” i nie mówią, jaki jest świat. Kontrola: „tytuł konkretny”.
- **Pierwsze zdanie = zasada, krótko.** Hity: „U nas każdy nosi swoje myśli nad głową.” (8 słów). Guzik: 15 słów
  mieszające zasadę z przygodą bohatera; Newton: 18 słów scenerii („W wigilijną noc…”) bez dziwnej zasady.
- **Długość nie decyduje**: hity mają 36–149 s, Guzik (124 s) przepadł przy tej samej długości co Chmurka (125 s).
- **Termin wrzutki nie decyduje**: Echo wyszło godzinę po Niedzieli i oba są hitami; Niedziela ruszyła z opóźnieniem.
- **Format**: Newton (prawdziwa historia, „Zagadka narodzin”) to inna nisza i inna widownia; zostaje wstrzymany (§8).
- Echo ma najwięcej polubień na wyświetlenie (3,4 %): powracający gag (przezwisko „Pan Jak-Się-Masz”) i ciepły finał.
Mechanizm do powtarzania (nie treść): dziwna, łatwa do wyobrażenia zasada w tytule i w 1. zdaniu, zasada widoczna
w 1. kadrze, ciepły zwrot. Guzik i Newton zostają (nie usuwamy, §9); po 72 h od dziś sprawdzić, czy nie ruszyły
z opóźnieniem jak Niedziela, i dopisać wynik w `analiza-filmow.md`.

## 12. Jak robią to viralowe animowane Shorty (research 16.12.2026, po odrzuconym „dzwonku”)

Źródła: zestawienie hitów „Roblox storytelling” na virlo.ai (np. „In this town, the day before you die, your shadow disappears” 7,8 mln), streszczenia kompilacji „In This Town / In This World”, poradnik „How to Make Viral In This Town Shorts Using Claude”, devforum.roblox.com i poradniki o retencji animacji.
- **Historia**: jedna prosta zasada w 1. zdaniu → konflikt w ciągu ~5 s → osobista stawka (rodzina, przyjaciel, dom) → odkrycie → zwrot, który zmienia sens zasady. Jedna linia fabuły, bez wątków pobocznych. Hity trwają ok. 2–3 min.
- **Obraz**: zasada widoczna na ekranie; postać duża na środku kadru; zbliżenia na emocje, plany ogólne tylko do pokazania miejsca; niskie słońce i cienie; spokojne, celowe ruchy kamery; gotowe, dopracowane otoczenie zamiast budowanych na szybko modeli; najpierw szary układ ujęć, potem detale.
- **Dźwięk**: każda akcja ma efekt, muzyka pod nastrój, głos zawsze najlepiej słyszalny.
- **U nas**: „dzwonek” złamał prawie wszystko (6 wątków pobocznych, wnętrze autobusu z pudełek, szkoła w secie kuchni). Ograniczenia w lessons.md „PROSTA, CZYSTA ANIMACJA” i kontrola studio/scripts/scene_check.py (blokuje render).

## 13. Język: tylko polski (decyzja Michała 22.12.2026)
Koniec filmów na zmianę po angielsku i po polsku. Lektor, napisy, tytuł, opis, hashtagi i napisy w kadrze są po polsku, `youtube.json` ma `"language": "pl"`.
- Na początku filmu: `python studio/scripts/jezyk.py studio/projects/<nazwa>` (zapisuje `jezyk.txt`, niczego nie przełącza).
- Angielski film powstaje tylko na wyraźną prośbę Michała (`jezyk.py … en`); lektor i `shorts_check.py` dalej to umieją.

## 14. Szybciej, jaśniej, żywiej, pod trendy (decyzja Michała 22.12.2026)
Michał: kolory jaśniejsze i wyraźniejsze, postacie bardziej ludzkie, więcej dobrego tła, historia szybsza, zbliżenia i efekty dźwiękowe, lektor ma intonować, tematy popularne w danym momencie.
- **Trend.** Temat bierze się z tego, co jest popularne teraz (linia `TREND:` w zgłoszeniu: link i data albo „sezon”). Trend słychać w tytule i 1. zdaniu, widać w 1. kadrze. Bez nazw marek, gier i prawdziwych osób.
- **Długość: 170–230 słów, 60–85 s** (zastępuje 260–320 słów i 2–2,5 min z §5 i §12). Co 5–8 s coś nowego. Pierwsze 3 s to najmocniejszy obraz, już w trakcie akcji.
- **Lektor gra.** Obok `script.txt` powstaje `lektor.txt`: te same słowa w tej samej kolejności plus znaczniki `[excited]`, `[whispers]`, `[laughing]`, `[sad]`, `[sarcastic]`, `[suspenseful]`, WIELKIE LITERY na akcentowanym słowie i „…” na pauzę. Nowy ton co 1–3 zdania. Wzór: `projects/probka_zywa/lektor.txt`. Słowa WIELKIMI LITERAMI są na żółto w napisach.
- **Obraz** jest jaśniejszy sam z siebie (`vivid` w ujęciu 0–1.5, domyślnie 1). Ulica dostaje kawiarnie, stragany, rowery, girlandy i balony; pustej ulicy nie robimy.
- **Ruch** jest automatyczny: oddech, spojrzenia, gesty z emocji, zginane łokcie i kolana (`life` 0–1.5), znaczki emocji nad głową (`emote: false` wyłącza). Mina musi się zgadzać ze zdaniem, bo z niej biorą się gest, znaczek i dźwięk.
- **Energia** dokłada się w `build-video.ts`: doskoki na twarz, dźwięki cięć i min, odgłosy miejsca, wstrząs przy szoku, nastroje muzyki. Wyłącza ją `energy: false`. Muzyka ręcznie: `story.music: [{ "cue": "…", "mood": "zwawa" | "napiecie" | "ciepla" | "frytki" }]` (`frytki` = taneczna muzyczka Papafritasa, 135 bpm, z okrzykami).
- **Miks:** `python3 scripts/mix_audio.py … --sounds sounds.json` sam bierze nową muzykę i ścisza ją pod głosem.

## 15. Każdy film gdzie indziej, każda postać inna (decyzja Michała 22.12.2026)
Michał: „żeby każdy film dział się gdzie indziej, inna lokacja”, „postacie ludzkie, każda inaczej wyglądała i żeby nie wchodziły w tekstury”, „miejsca ładne i dopracowane”.
- **Miejsca** (`set`): `funfair` (wesołe miasteczko), `beach` (plaża), `forest` (las z namiotami), `school` (klasa), `shop` (sklep), `winter` (zimowy jarmark) oraz starsze `sunnyStreet`, `tabletPlaza`, `waterCourtyard`, `nightField`, `volcano`, `kitchen` (dom, tylko jako miejsce poboczne). Główne miejsce musi być inne niż w 6 poprzednich filmach, a miejsca z ostatniego filmu mają najwyżej 30% czasu. Kolejność jest w `projects/*/miejsce.json` (zapisuje `build-video.ts`), pilnuje jej `scene_check.py` („MIEJSCE JUŻ BYŁO”) i wypisuje wolne miejsca.
- Miejsce wybiera się przed scenariuszem i historia z niego korzysta (karuzela, fale, tablica, kasa, choinka), a nie tylko stoi na jego tle.
- **Scena wolna od mebli:** x od -7 do 7, z od 4 do -14 (w klasie i sklepie do -10). Własne drzwi albo stragan: `setParams.clear [[x0, z0, x1, z1]]`. Look na zewnątrz `SUNNY_TOY`, w klasie i sklepie `INTERIOR_BRIGHT`. Co gdzie stoi: `params/places.json`.
- **Każda postać inna:** fryzura, kolor ubrania, wzrost, dodatek (okulary, czapka, szalik, wąsy). `style_check.py` wypisuje pary zbyt podobne. Statyści różnią się sami.
- **Nikt nie wchodzi w tekstury:** błędy „POSTAĆ W MEBLACH SETU”, „POSTACIE NACHODZĄ”, „KAMERA W MEBLACH SETU” blokują render; sprawdzana jest cała ścieżka, nie tylko start.
- **Światło w dzień:** nie rozjaśniaj w `lookOverrides` ponad SUNNY_TOY, bo silnik i tak dodaje światła: `key.intensity` ≤ 2.3, `hemi.intensity` ≤ 0.9, `bloom.strength` ≤ 0.1 (próg 1.0). Więcej = białe twarze i świecące szyldy (film „potrzasanie”).
- **Kluczowy przedmiot w kadrze:** przy ujęciach z rzeczą albo kilkoma osobami daj `still`, bo automatyczny doskok na twarz wypycha je z ekranu.
- **Stwory** w cast.json: `"creature": "papafritas"` albo `"monster"` (Papafritas = ogromny ziemniak, zawsze `scale` 3, na dworze i 12–20 jednostek za ludźmi; gotowe wpisy: `nastepny_temat_pl.md`, a po starcie filmu `temat.md` projektu). Rekwizyt `fries`, klipy `frytki` i `frytkiSkok`.

## 16. Pierwsza klatka, „ty”, zero tłumaczenia, jeden pas (22.12.2026)
Źródło: kanał unswipeable, „My Shorts Were Stuck at 1,200 Views. Then One Hit 261,000 in 22 Hours” (twPFzwcJNhY, wskazał Michał). Autor porównał hity i klapy z tych samych kanałów (567 Shortów, 38 kanałów) i własne 16 filmów. Sam zaznacza, że to wyniki jednego kanału, a nie prawo. Dochodzi do §1–§15, niczego nie kasuje.
- **Pierwsza klatka = rzecz, która JUŻ idzie źle**, nie chwila przed nią. Jego film o wypadnięciu z samolotu zaczynał się od dwóch uśmiechniętych ludzi przy drzwiach i stracił 30 punktów oglądalności w 2 s. U nas: w klatce 0 zasada właśnie kogoś dopada (potwór już trzyma pana za kołnierz). Przed renderem zrób obraz klatki 0 (`npx remotion still … --frame=0`) i odpowiedz na pytanie „co tu idzie źle?”. Jeśli nie widać tego bez dźwięku, zmień ujęcie 1.
- **Pierwsze zdanie jest o widzu.** Zasadę świata mówimy na „ty”: „W moim mieście wystarczy, że potrząśniesz prezentem, i zabiera cię potwór.” Najpóźniej 2. zdanie. Czas teraźniejszy albo przyszły (bez „zrobiłeś/zrobiłaś”). Dalej narrator w 1. osobie. Bez imienia bohatera na starcie. Budowa zdania inna w każdym filmie (§1, szablon).
- **Nic nie stoi.** Każde zdanie ma własne ujęcie, a w ujęciu coś się rusza i odgrywa zdanie, nie tylko je ilustruje. Gdy film przystawał, żeby coś wytłumaczyć, wykres spadał za każdym razem. Zdanie, które tylko tłumaczy, wycinamy.
- **Koniec razem z historią.** Bez pytania do widza na końcu: kosztowało 15 punktów oglądalności i dało 3 komentarze.
- **Jeden pas kanału: zwykła rzecz z życia widza, która idzie źle** przez błąd, który popełnia każdy. Ten sam schemat scenariusza dawał 2,1 mln albo 45 tys. zależnie od tematu. U nas pasuje do tego „drzwi” (najlepszy film). Trend (§14) zostaje, ale przechodzi przez ten pas. Motyw wybrany przez Michała ma pierwszeństwo. Skutki śmieszne albo dziwne, bez grozy.
- **Dwie liczby po publikacji** (YouTube Studio, wpis w `analiza-filmow.md`):
  - „Obejrzane vs przesunięte” ocenia pierwszą sekundę. U niego 63 % = 1,2 tys., 67 % = 10 tys., 75 % = 26 tys., 79 % = 261 tys. wyświetleń. Cel: co najmniej 75 %.
  - „Średni procent obejrzenia” ocenia resztę filmu. U niego wszystkie 5 filmów z wynikiem od 79 % wzwyż ruszyło, a z 11 słabszych tylko 2 przekroczyły 3 tys. Cel: co najmniej 79 %.
  - Słaba pierwsza liczba: popraw klatkę 0 i 1. zdanie. Słaba druga: wytnij zdania, przy których wykres spada.
- Kontrola w `shorts_check.py`: „1.–2. zdanie mówi do widza”, „koniec bez pytania do widza”. Filmy z nagranym już lektorem (`words.json`) dostają przy tym tylko „info”.

## 17. Lajk bez zatrzymania filmu (decyzja Michała 26.12.2026)
Michał wybrał: „Lajk bez zatrzymania filmu”. Zastępuje pauzę z prośbą lektora z 23.12.2026, bo na niej wychodziło ok. 43 % oglądających w „gwiazdce” i ok. 20 % w „pierwszym” (`analiza-filmow.md`, „Stan 26.12.2026”).
- **Lektor nie prosi o lajka** ani o nic innego. Historia leci bez przerwy: bez „stop, pauza”, bez szarzenia, bez znaków `pauza` i `graj`, bez urwanej muzyki. Bohater nie odwraca się do widza.
- **Obraz:** raz w filmie, około połowy (35–65 %), na 1,5–2 s pojawia się biały kciuk z małym napisem „ZOSTAW LAJKA”. Spokojne ujęcie w ruchu, nigdy zwrot ani najmocniejszy efekt. Znak stoi z boku albo u góry i nie zasłania twarzy, napisów z lektorem ani ważnego przedmiotu.
- **Jak:** w jednym ujęciu dwa vfx `counter` z `solid: true` w tym samym miejscu, napis pod kciukiem: `t` = `lajk` i `t` = `ZOSTAW LAJKA`. Trzeci klucz z pustym `t` ("") chowa znak po 1,5–2 s, gdy ujęcie trwa dłużej.
- **Dźwięk:** najwyżej cichy `dzyn`, muzyka i efekty grają dalej.
- Filmy z 23–26.12 (`nikt`, `pierwszy`, `gwiazdka`, `lampka`, `jutro`, `ostatni`, `wszystkie`) mają starą pauzę. Nie bierz z nich ujęć `pauza`, `lajk`, `graj`.
- Kontrola w `shorts_check.py`: „lektor nie prosi o lajka” i „znak lajka na ekranie”. Po pierwszym takim filmie sprawdź na wykresie, czy w tym miejscu nie ma spadku.

## 18. Sekundy 5–10 i widownia rodzinna (dane z YouTube Studio, 23.12.2026)
Pierwsze prawdziwe dane z Analytics (wcześniej były tylko publiczne wyświetlenia). Tabela i wykresy zdanie po zdaniu: `analiza-filmow.md`, wpis „Stan 23.12.2026”. To 8 filmów i jeden duży hit, więc wnioski są mocną wskazówką, a nie dowodem.
- **O wyniku decydują sekundy 5–10.** Do 5. sekundy pięć porównanych filmów wygląda prawie tak samo (96–107 %). W 10. sekundzie „drzwi” mają 98 %, a pozostałe 68–78 %. Po 15. sekundzie „drzwi” też tracą powoli.
- **Zdania 2–4 pokazują zasadę na konkretnej osobie i kończą się zdarzeniem z dźwiękiem, przed 11. sekundą.** Wzór („drzwi”): skutek zasady → „U sąsiadów ostatni jest zawsze Olek” → „Trzask. To Olek wrócił.” Tuż po tym strata bohatera („tata pracował na morzu”, 13. s).
- **Czego nie ma w sekundach 5–10**, bo tam widzowie uciekali: opisu zwyczaju („Śpiewa codziennie na placu, całe miasto mu dziękuje…”: 99 → 70 %), scenerii („Szkoła była pusta…”: 96 → 75 %), tłumaczenia zasady („Sekretów tu nie ma, bo każdy je widzi”: 102 → 85 %).
- **Ostatnie zdanie to finał, nie epilog.** „Drzwi” tracą 9 punktów w ostatnich 10 s, już po rozwiązaniu; „wulkan” i „echo” podobnie. Po zwrocie najwyżej 2 krótkie zdania.
- **Oglądają nas głównie dorośli, często w domu przed telewizorem.** 25–44 lata to 63 % wyświetleń, telewizor to 36 % czasu oglądania (przy „drzwiach” 41 %), średnio 1,55 osoby przed ekranem. Pewnie rodzice z dziećmi (wniosek, nie pomiar). Najbezpieczniejszy temat: dom, rodzina, tęsknota, ktoś wraca, dziecko kontra dziwna zasada. Motyw od Michała ma pierwszeństwo, a serię „aura” oceniamy osobno, po jej własnych liczbach.
- **Cel z §16 potwierdza się u nas:** „drzwi” 79,1 % kontynuowało i 71 % średniego obejrzenia = 43 tys. wyświetleń; reszta 51–72 % i 30–68 % = 0,4–1,7 tys.
- **Pauza z lajkiem:** sprawdzona 26.12, widzowie na niej wychodzili, Michał ją zniósł (§17).
- **Podobny film** (§7): przy „drzwiach” pole było puste (23.12). Przy każdym nowym filmie ustaw je od razu po publikacji.

## 19. Efekty jak w „aurach”, mocny lektor, dźwięk od klatki 0 (decyzja Michała 23.12.2026)
Michał: jak już są efekty, to takie jak w aurach; lektor i efekty na najwyższym poziomie; efekty dźwiękowe „dopaminka od samego początku”. Obowiązuje każdy nowy film, także wesoły. Wzory: `projects/zero` i `projects/nikt`.
- **Efekt albo mocny, albo żaden.** Główna zasada świata i każdy zwrot dostają pełny zestaw, nie sam znaczek nad głową. Klocki z `src/engine/vfx/tytan.ts`: `aura`, `beam`, `bolts`, `rift`, `shockwave`, `blast`, `debris`, `crystal`, `counter`, `flare`, `flash`, `invert`, `embers`, `skystars`. Gotowe zestawienia: `hit(...)`, `aura(...)`, `V(...)` w `projects/nikt/make_story.py`. Barwy dobierz do historii (`pal`), kształtów i postaci z tamtych filmów nie kopiuj.
- **Światło robi efekt.** Aury i promienie świecą tylko w ciemniejszym kadrze: wieczór albo noc z kolorowym światłem jak w `projects/zero/swiatlo.py` i `vivid` ok. 0.3. Twarze dalej jasne i czytelne. W pełnym słońcu efekty bledną.
- **Rytm:** mocny efekt w klatce 0, następny przed 5. sekundą, potem co 5–8 s, a największy w zwrocie. Między nimi spokojniejsze ujęcia z twarzą, żeby było na czym budować.
- **Dźwięk od klatki 0.** Pierwsze uderzenie jest równo z pierwszym kadrem, muzyka gra od razu, bez ciszy i narastania. W pierwszych 3 s co najmniej 3 różne dźwięki zgodne z obrazem (np. `aura`, `cios`, `krysztal`, `blask`, `promien`, `dudnienie`). Każdy efekt na ekranie ma swój dźwięk, przed dużym jest krótki `riser` albo urwana muzyka.
- **Lektor zawsze najlepiej słyszalny.** Muzyka 13 dB pod głosem, mocniejsza tylko w chwilach bez słów. `lektor.txt` zmienia ton co 1–2 zdania: szept przed zwrotem, krzyk w uderzeniu, kpina w żarcie.
- **Muzyka** z `muzyka.json` (workflow `muzyka.yml` z `project`), prawdziwy utwór pasujący do tematu, uderza od pierwszej sekundy. Wzór miksu: `projects/nikt/dzwiek.py`. Nie skoczna i nie dziecinna.
- Bez krwi i broni. Efekty nie zasłaniają twarzy ani napisów i nie migają szybciej niż 3 razy na sekundę.

## 20. Sens ponad wszystko (decyzja Michała 28.12.2026, PRIORYTET)
Michał po filmie „północ”: „pomysł git, ale po co ten kubek, to nie miało żadnego sensu i ludzie to w komentarzach pisali, niech historia ma ręce i nogi i spójną całość”. Zwrot i ostatnie zdanie wisiały na kubku, który nie miał nic wspólnego z zasadą świata. Ta sekcja wygrywa z §1–§19.
- **Łańcuch.** Między kolejnymi zdarzeniami da się wstawić „więc” albo „ale”. Gdy pasuje tylko „a potem”, zdarzenie jest zbędne.
- **Przedmiot tylko z zasady.** Rzecz jest w historii, gdy bez niej fabuła się rozpada i widz od razu wie, po co ona jest. „Szczegół z początku wraca w finale” nie zmusza do wymyślania rekwizytu: najlepiej wraca sama zasada, cecha bohatera albo jego błąd.
- **Jeden zwrot**, z zasady z pierwszego zdania, zrozumiały po jednym obejrzeniu.
- **Stawka i powody** są prawdziwe: co bohater straci i czemu każda postać robi to, co robi.
- **Finał odpowiada na pytanie z początku.** Po ostatnim zdaniu widz nie pyta „ale po co było to…?”.
- **Kontrola przed nagraniem lektora:** opowiedz film w 4 zdaniach komuś, kto go nie widział, i przy każdym przedmiocie odpowiedz jednym zdaniem „po co jest?”. Bez odpowiedzi: usuń go z tekstu i z obrazu. Głupia może być sytuacja, nie logika.
