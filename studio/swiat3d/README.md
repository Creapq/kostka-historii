# swiat3d: rysunkowe postacie w świecie 3D
Standard filmów na YouTube od 28.12.2026 (wzór: film „Kitsault”, Michał: „super temat, fajna animacja, od dziś nowy standard”). Tła to prawdziwe sceny 3D z Blendera (Cycles) z zapisaną głębią, a na nich płaskie, rysunkowe postacie z grubym konturem. Kamera porusza się w tej głębi. Ołówek dorysowuje ludzi i miejsca, gumka ich wymazuje.

## Pliki projektu `studio/projects/<p>/`
| Plik | Co to |
|---|---|
| `script.txt` | jedno zdanie w linii (słowa oddzielone spacją muszą się zgadzać z `words.json`) |
| `lektor.txt`, `voice.json`, `glos.txt`, `jezyk.txt` | nagranie lektora (`lektor.yml`) |
| `audio/narration.wav`, `words.json` | wynik nagrania |
| `pauzy.json` | (opcja) dodatkowe pauzy: `{"po":{"4":0.35},"slowo":{"6:3":0.4},"ogon":1.7}`; `po` = sekundy po linii, `slowo` = przed słowem `linia:słowo` (od zera), `ogon` = ile film trwa po ostatnim słowie |
| `muzyka.json`, `audio/muzyka/*.mp3` | utwory na części historii (`muzyka.yml`) |
| `ujecia.js` | ujęcia filmu |
| `miejsca.py` | miejsca 3D tylko do tego filmu |
| `tla.json` | lista teł, robi ją `render.mjs info`; musi być w repo przed renderem |
| `youtube.json`, `zrodla.md` | opis i źródła |

## Komendy (z katalogu `studio/`)
```
python3 swiat3d/pauzy.py <p>                         # lektor z pauzami i czasy słów w /tmp/swiat3d/<p>
node swiat3d/render.mjs info <p>                     # długości ujęć, tla.json
node swiat3d/tla/png.mjs <p>                         # tekstury SVG na PNG (przed tłami)
python3.13 swiat3d/tla/miejsca.py <p> <miejsce> 40 8 # szybki podgląd tła (pełne: 100 18)
node swiat3d/render.mjs kadry <p> /tmp/kadry 0:.05,.5,.95 1:.5
python3 swiat3d/dzwiek.py <p>                        # miks: lektor, muzyka, efekty
```
Potrzebne: `npm install --prefix swiat3d --no-save`, zmienna `CHROME` ze ścieżką Chrome, ffmpeg i Blender w osobnym środowisku Pythona 3.13: `python3.13 -m venv /tmp/bv && /tmp/bv/bin/pip install bpy==5.3.1 numpy`, potem w komendach zamiast `python3.13` wpisujesz `/tmp/bv/bin/python`. Tła leżą w `/tmp/swiat3d/<p>/pl/` jako `<nazwa>.png`, `.z`, `.json`.
Pełne tło liczy się 1–8 minut na 4 rdzeniach, więc wszystkie naraz liczy GitHub: `swiat3d-render.yml` z `etap=tla`, a cały film `etap=film`. Po `etap=tla` tła pobierasz komendą `python3 swiat3d/pobierz_tla.py <p>` (artefaktów GitHuba nie da się pobrać z kontenera automatu). Tła, które się nie zmieniły, biorą się z pamięci podręcznej.

## `ujecia.js`
Wzór całego filmu: `wzor/kitsault_ujecia.js` (tekst do niego: `wzor/kitsault_lektor.txt`). Eksporty:
- `build(at,END)` zwraca tablicę ujęć. `at(linia,słowo)` to sekunda, w której lektor zaczyna to słowo, `END` to koniec filmu.
- `MUZYKA(at,END)` zwraca `[[utwór, start, dB?], …]`. Pierwszy start = 0.
- `LAJK(at)` to chwila znaku „ZOSTAW LAJKA” (2 s), `LAJK_GDZIE=[x,y]` miejsce na ekranie.

Pola ujęcia: `t0`, `plate` (miejsce), `cam(t,u)` → `{x,y,z (minus = do przodu),zoom,u,v (środek kadru na tle 0..1),yaw,pitch,roll,shake}`, `actors`, `over(t,u,s)` (rysowanie na ekranie, `O` z engine.js), `sfx:[[sekunda,nazwa,dB,długość?]]`, `tint:[r,g,b]` postaci, `grade(t,u)` → `[r,g,b,nasycenie]` tła, `revealPlate` + `reveal(t)` (ołówek zamienia tło `plate` w `revealPlate`), `mixPlate` + `mix(t)` (przenikanie), `szyld:[nazwa,podpis,od]`, `haslo:[tekst,od,trwanie,y]` (pasek wyszukiwania), `bezNapisow`, `id`.
Aktor: `who` (wygląd: `C.*` albo własny obiekt), `u`,`v` (gdzie stoją stopy na tle), `H` (wzrost jako część wysokości kadru), `d` (odległość w metrach, domyślnie z głębi tła), `bias` (0.93; 1 = dokładnie w `d`), `z` (kolejność), `flip`, `draw(t)` (ołówek rysuje, 0→1.25), `erase(t)` (gumka, 0→1), `from`,`to`, `lineOnly`, `pose(t,u)`, albo `custom(g,t,u)` do rysowania czegokolwiek w układzie 860×1560 (stopy y=1500). `u`, `v`, `H` mogą być funkcjami czasu.
Poza: `L`,`R` = `[x,y,obrót,otwarta dłoń]`, `handsTop`, `armsBack`, `lean`, `tilt`, `hx`,`hy`,`dy`, `walk` (0..1), `wf`, `dir`, `mid(g)`, `top(g)`, `over(g)` (rekwizyty), `face:{look:[x,y],mouth:smile|flat|sad|o|scream|grin|talk|wob,brow,blink,wide,lid,sweat,blush}`.
Wygląd: `skin, hair:[mess|short|long|bun|bald|curly|pony|cap|helmet|hat|bandana, kolor], top, stripe, overall, suit, buttons, collar, skirt, pants, shoes, glasses, beard, lash, glove, pack, bare`.

Stałe elementy serii (`seria.js`): `globus` jako `custom` w miejscu `gabinet`:
```js
import {globus,obrot} from '/silnik/seria.js';
const CEL=[-129.5,55.5]; // długość, szerokość
shot(0,'gabinet',{cam:(t,u)=>({z:-.35*u,zoom:1.02}),actors:[{u:.5,v:.70,H:.62,custom:(g,t)=>globus(g,{...obrot(t,CEL,1.3),cel:CEL,pin:(t-1.2)/.3,kraj:'Canada'})}],szyld:['KITSAULT','puste miasteczko w Kanadzie',1.5],sfx:[[0,'whoosh_air',-2],[1.3,'pop_b',0]]});
```
`kraj` po angielsku, jak w `swiat.json`. Koniec filmu: dowolne miejsce z historii i `haslo:['Kitsault ghost town',od]`.

## Miejsca 3D
Gotowe w `tla/miejsca.py` (nazwa = funkcja + pora `_day`, `_night`, `_dusk`, `_empty`): `gabinet` (globus), `living` (salon z lat 70.), `street_*`, `front_*` (ulica domków i jeden dom), `aerial_*` (miasteczko w lesie z góry), `store` (sklep), `library`, `mapdesk` (mapa Kanady na stole), `pool`, `hospital`, `mall`, `mine`. To Ameryka z lat 70. i 80., więc nadają się tylko do takiej historii. Do każdej innej budujesz własne w `projects/<p>/miejsca.py`:
- plik jest wczytywany wewnątrz `tla/miejsca.py`, więc ma wszystko z `lib.py` (`box, cyl, ball, tube, lathe, mat, light, cam, imgmat, card, world`) i pomocników (`grid, skycard, capture, inst, hide, house, maple, fir, lamp, mount, shelfbooks, lights_out`) oraz zmienne `NIGHT, DUSK, LIT, name, s`,
- jedna funkcja = jedno miejsce, bez argumentów, na końcu `s.view_settings.exposure=…` i `cam(skąd,dokąd,kąt)`; na dworze wywołaj `lights_out()` albo wpisz `global FAR; FAR=150`,
- kadr jest pionowy i wąski: na głębokości 3 m widać około 1.6 m szerokości. Najważniejsze rzeczy stawiasz blisko środka, a z tyłu, u góry i po bokach musi coś być (sufit, niebo, las), żeby nie było pustych pasów,
- środek podłogi na pierwszym planie zostaje wolny dla postaci, dolne 25 % spokojne (napisy),
- co najmniej trzy plany (przód, środek, tło), 15 lub więcej drobnych rzeczy z tej epoki, światło z jednej strony, ciepłe z zimnym, żadnych płaskich jednokolorowych ścian (`var`, `bump`),
- własne tekstury i szyldy: `projects/<p>/tekstury/<nazwa>.svg`, w Pythonie `T+'<nazwa>.png'`.

### Detal (`tla/detal.py`, wczytywany sam)
- `tx(rodzaj,kolor,kolor2,ax=,sc=)`: tekstura z kilku warstw. `drewno` ma słoje wzdłuż `ax`, `gont` układa dachówki w płaszczyźnie XY bryły.
- `las(n,x0,x1,y0,y1,zf,jesien,sc,omin=,odstep=,daleko=)`: drzewa z liśćmi, korony się nie przenikają; `omin(x,y)` zwraca True tam, gdzie nie wolno sadzić.
- `gory_las(y,h,glab,ziarno,jesien=)`: wzgórze w całości w lesie. `mgla(kolor,od,do,ile)`: powietrze w oddali, liczone po renderze z głębi.
- `trawa`, `kamyki`, `sciezka(srodek(y),szerokosc,y0,y1,zf)`: pierwszy plan. Droga i trawa muszą mieć tę samą funkcję wysokości `zf`, inaczej ziemia przebija przez drogę.

## Pułapki
- Rzeczy bliżej niż 0.45 m od kamery robią dziury w głębi.
- Aktor z ręcznym `d` większym niż głębia podłogi ma obcięte stopy. Najpierw spróbuj bez `d`.
- Postać za meblem: `v` i `d` tak, żeby stała za nim naprawdę, bo mebel ją zasłoni.
- Dach dwuspadowy: połać po prawej (sx=1) obraca się o DODATNI kąt wokół Y, `(0,sx*math.radians(17),0)`. Z minusem powstaje litera V, czyli rynna zamiast kalenicy. Pod dachem musi być trójkątny szczyt. Wzór: `dom` w `projects/huescar/miejsca.py`.
- Dwie powierzchnie w tym samym miejscu dają czarne plamy. Odsuń drzwi i ściany od siebie o co najmniej 3 cm.
- Budynek stoi w całości przed najbliższym grzbietem `gory_las`, inaczej drzewa wyrastają ze ściany. Droga nie kończy się na ścianie.
- Tłum rzeczy, które lektor liczy (np. siedem traktorów), ustaw w rzędach mijankowo i z wyższej kamery, żeby było widać każdą.
- Grupa postaci: głowy i ręce osobno, najwyżej lekko zachodzą barkami. To, o czym mówi lektor (np. kajdanki), leży nad napisami.
- Napisy są na wysokości 1395 px z 1920. Tam nie ma twarzy, tabliczek ani ważnych rzeczy. Szyld i hasło są u góry.
- Kamera z `x` większym niż 10 % głębi pierwszego planu rozciąga krawędzie przedmiotów.
