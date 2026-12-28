# Kreska: silnik filmów o prawdziwych historiach

Kreskówka 2D (Canvas w Chromium), jeden styl na wesoło, smutno i strasznie. Michał wybrał go 28.12.2026.
Wzór całego projektu: `studio/projects/tristan` (tekst, lektor, muzyka, `film.js`). Klatka liczy się ok. 0,2–0,5 s.

## Polecenia (z katalogu głównego repo)
```
node studio/kreska/render.mjs info  <p>                       # ujęcia, czasy, final.json
node studio/kreska/render.mjs kadry <p> /tmp/kadry            # środek każdego ujęcia
node studio/kreska/render.mjs kadry <p> /tmp/kadry 3:.1,.9 7  # wybrane chwile wybranych ujęć
python studio/kreska/dzwiek.py <p>                            # miks: lektor + muzyka + efekty
```
Gotowy film robi workflow „Kreska - render i podgląd” (`kreska-render.yml`).

## film.js
Dwie rzeczy: `const OBSADA={…}` i `const FILM=(at,KONIEC)=>({…})`. `at(linia,słowo)` to chwila, w której lektor mówi to słowo (numery od 0, linie jak w `script.txt`). Obraz zmienia się razem ze słowem, więc czasów nie wpisuje się z palca.

FILM zwraca: `muzyka:[['plik',start],…]` (nazwy z `audio/muzyka`, bez `.mp3`), `lajk` (chwila znaku lajka), `lajkX`, `lajkY`, `napisyY` (330), `ujecia:[…]`.

Ujęcie:
| pole | znaczenie |
|---|---|
| `id`, `t` | nazwa i start (`at(…)`) |
| `miejsce`, `opcje`, `nastroj` | tło, jego opcje i paleta: `wesolo smutno strasznie wieczor zima lawa` |
| `kam:[[x,y,z],[x,y,z]]` | przesunięcie środka i zoom na początku i na końcu; `kamStop` = ułamek ujęcia, po którym kamera staje |
| `wstrzas:[[t,siła]]`, `doskok:[[t,ile]]` | trzęsienie, szybki najazd |
| `aktorzy:[{kto,x,y,s,mina,gest,…}]` | `x` 0–1080, `y` = stopy (ok. 1700–1800), `s` ok. 0.8–1.1 |
| aktor: `zmiany:[[t,mina,gest]]` | zmiana miny w trakcie zdania (dawaj prawie zawsze) |
| aktor: `idzieDo:[x,y]`, `idzieOd`, `idzieKoniec`, `odwroc`, `patrz:[-1..1,-1..1]`, `mowi`, `od`, `doT` | ruch, kierunek, wzrok, usta, wejście i wyjście |
| `psy:[{x,y,s,jak}]` | pies: `wesolo smutno strasznie` |
| `rys(g,t,u,i)`, `nad(g,t,u,i)`, `ekran(g,t,u)` | własny rysunek za postaciami, przed nimi, na ekranie bez kamery |
| `pogoda:[…]` | `deszcz snieg pyl iskry popiol liscie mgla` |
| `sfx:[[t,nazwa,głośność_dB,długość]]` | pliki z `studio/sfx`; długość tylko dla tła (morze, ulica) |
| `przejscie` | `blysk` albo `ciemno` |

**Miny:** spokoj radosc usmiech smutek placz strach zlosc zdziwienie znudzenie determinacja spryt niepokoj sen
**Gesty:** stoi wiwat macha opuszczone boi wskazuje biodra mysli glowa trzyma podaje rozklada grozi
**Wygląd:** `wlosy` loki krotkie przedzialek dlugie bob kok lysy (`boki`), `gora` kurtka sweter sukienka marynarka mundur plaszcz, `czapka` kaszkiet welniana chustka kapelusz helm, `broda wasy okulary szalik fartuch rzesy zmarszczki bezReki`, `skora kolorWlosow kolorGory kolorGory2 dol buty kolorCzapki`, `nogi` (wzrost: dziecko 0–10, dorosły 25–60), `tusza` (0.9–1.2). `TY` = chłopiec w żółtej kurtce, czyli widz.
**Miejsca:** wybrzeze (`wulkan` 0–2, `lawaPlaza`, `duzo`), laka (`dom`, `drzewo`), morze (`wyspa`, `sztorm`), ulica (`kolory`, `latX`), pokoj (`sciana okno oknoX obraz obrazX regal regalX dywan podloga firanka lampa`), fabryka, las, pustynia, mapa (z `globus`, `pinezka`, `trasa`).
**Rekwizyty:** chata lodz statek auto autobus latarnia telewizor kartka koperta stozek wulkanZywy blaskLampy fala.
**Stałe elementy serii:** `szyldMiejsca(g,t,nazwa,podpis)` na globusie i `wyszukiwarka(g,t,hasło,od,sekundy)` na końcu, oba w polu `ekran`. Pierwsze ujęcia `globus` i `tytul` oraz ostatnie `sprawdz` weź z tristan i zmień miejsce.
**Rysowanie:** `pr` prostokąt, `el` elipsa, `pk` wielokąt, `ln` linia, `blob`+`st` miękki kształt, `napis` tekst. Wszystko z konturem `LN`.

Nowe miejsce filmu: `MIEJSCA.nazwa=(m,i,o)=>[{k:.5,rys:g=>…,zywe:(g,t,T)=>…}]` w `film.js` (k = głębia, 1 = plan postaci). `rys` maluje się raz, `zywe` w każdej klatce. Rzecz, która przyda się w następnych filmach, przenieś do `tlo.js`.

## Na co uważać
- Napisy stoją na y ok. 330. Głowy, tabliczki i ważne rzeczy poniżej 460, stopy powyżej 1850.
- Przy zoomie z i przesunięciu x widać tylko `540+x ± 540/z`. Bohater na skraju świata wypada z kadru.
- Ujęcie trwa 0,7–3,5 s. Dłuższe potrzebuje ruchu, zmiany miny albo nowej rzeczy w środku.
- Najpierw obejrzyj środki ujęć, potem początki i końce: tam widać ucięte głowy i rzeczy, które jeszcze nie weszły.
- Postać w łodzi, łóżku lub za stołem: przytnij ją (`g.clip()`), inaczej wystają nogi.
- Cienie ludzi rób zwykłą postacią w ciemnych kolorach (`zbir1` w tristan), nie powiększoną z przezroczystością.

## Pauza na globusie (styl `mrok`)
Zmierzone na nagraniu wzoru od Michała (28.12.2026): globus kręci się ok. 3,9 s i zwalnia z tykaniem, kraj się zapala, pada nazwa, potem miejsce; po chwili muzyka cichnie, twarde cięcie na szary, nieruchomy obraz (0,9 s, prawie bez ściemnienia) z dramatycznym dźwiękiem i 0,45 s płynnego przejścia do pierwszej sceny.
Gotowy wzór w kodzie: ujęcia `globus` i `szkocja` w `projects/stac/film.js`.
1. Cisza przed lektorem (ok. 2 s) i po nazwie kraju: `python studio/scripts/pauza_lektora.py <p> <nr słowa> <sekundy>`; raz na nagranie.
2. Ujęcie globusa: `pauza:[STOP,99]` (szare do końca ujęcia); następne ujęcie: `przenik:.45`.
3. `muzyka`: `['a_globus',0],['a_globus',STOP-.3,-60],['dramat',STOP,6],…`; trzecia liczba to głośność w dB. `dramat` leży w `kreska/muzyka`, wspólnym dla wszystkich filmów.
