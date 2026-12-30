# Lessons

Read this file before every stage of every video and apply what it says. After each finished video, add at most five
new lessons at the top of "Open" (newest first). A lesson must name the thing to change (a file, a field, a number)
and the evidence. When a lesson has been built into the engine or a preset default, move it to "Built in".
Remove a lesson that turned out to be wrong, and say so in the report.

## ŻYWO I SZYBKO (Michał, 22.12.2026)
Zasady i nazwy pól: `zasady-shorts.md` §14. Czego nauczyła próbka `projects/probka_zywa`:
- Białe i żółte rzeczy szybko się przepalają w nowych kolorach: nie dodawaj im `emissive`, a w domu nie podnoś `vivid` powyżej 1.
- Przechodzień tuż za głową bohatera z `life: 1` macha mu ręką przy uchu. Odsuń go albo daj mu `life: 0.3`.
- `eleven_v4` gra znaczniki, ale mówi wolniej; `eleven_narration.py` sam przyspiesza nagranie do ok. 185 słów/min (najwyżej 1,25×). Nie przyspieszaj drugi raz.

## STYL KANAŁU (Michał zatwierdził 15.12.2026, obowiązuje w KAŻDYM filmie)

Wzór: studio/lab/styl-wzor.png (Tola na słonecznej ulicy). Styl „pomiędzy LEGO a Robloxem”: nasze proporcje klocków, błyszczący plastik, zaokrąglone krawędzie, żywe twarze, kolorowe miasto, ciepłe słońce. Dobieraj szczegóły do historii (miejsce, pora, pogoda), ale wygląd zostaje ten sam.
- **Dzień na zewnątrz**: `look: "SUNNY_TOY"` (jasne niebieskie niebo, ciepłe słońce, połysk). Inne looki tylko gdy historia tego wymaga (noc, burza, wnętrze), i wtedy też z kolorowym, bogatym tłem.
- **Miasto / ulica**: `set: "sunnyStreet"` (ceglany bruk, chodniki, kolorowe kamienice z zaokrąglonymi szczytami, markizy, skrzynki z kwiatami, drzewa, latarnie, ławki, miasto na końcu). Parametry: `walls`, `roofs`, `awnings`, `trees`, `lamps`, `benches`, `road`, `pavement`. Plac, ulica i pole mają też gęstą zabudowę w tle (`sets/skyline.ts`).
- **Postacie**: połysk i zaokrąglenia są domyślne w silniku. Każda twarz ma brwi (domyślnie miękkie). Kobietom i dziewczynkom dawaj `gear: {"lashes": true}`. Fryzury gładkie z `hair.ts` (warkocz, kok, bob, long, ponytail, sidePart, curly...).
- **Czego NIE kopiować**: kształtów figurek LEGO (dłonie w kształcie litery C, głowa i nogi figurki, wypustka na głowie), logo i nazw LEGO ani Roblox.
- Pierwszy kadr (okładka Shorta) ma wyglądać jak miniaturka: bohater blisko, wyraźna mina, kolorowe tło, słońce.
- **Standard: każdy kadr co najmniej tak dobry jak wzór** (Michał: „bogate tło, ładne kolorowe postacie, dużo się dzieje”). Tło nigdy puste ani szare: ludzie, tłum, rekwizyty, drzewa, chmurki, ptaki. Każda postać w innym, nasyconym kolorze.
- **Przed renderem uruchom `python studio/scripts/style_check.py studio/projects/<nazwa> --strict`** i popraw każde „DO POPRAWY” (wyjątek tylko, gdy historia wprost tego wymaga, np. noc; wtedy napisz dlaczego w komentarzu). Render też ją pokazuje w podsumowaniu. Porównaj storyboard z studio/lab/styl-wzor.png.

## SCENOGRAFIA I MIMIKA TOP (Michał 21.12.2026 po filmie „drzwi”; obowiązuje w KAŻDYM filmie)

„Drzwi” to nasz najlepszy film (ponad 4 tys. wyświetleń), bo historia w końcu ma sens: ten poziom historii zostaje. Ale obraz Michał ocenił ostro: „tekstury na siebie nachodzą, sceneria wybrakowana i biedna; tekstury, mimika i sceneria mają być jeszcze bardziej TOP”. Co było źle w „drzwi” i co robić:
- **Dom ze skrzynek.** Bot wyłączył meble setu (`table: null, chairs: []`) i postawił własne szafki, lodówkę i komodę z gołych pudełek wciśniętych w ścianę (ich tył na licu ściany = migotanie), a domyślny ciemny pas kamienia wyglądał jak dziura w ścianie. **Teraz set `kitchen` sam urządza dom** (`dressing: "full"`, domyślnie): tapeta, drewniana podłoga, listwy, szafki kuchenne z blatem, kafelkami, garnkiem, czajnikiem, miską owoców i półką ze słoikami, miętowa lodówka z magnesami i rysunkiem, obrazki, zegar, komoda z kwiatkiem, lampką i książkami, firanki, kaloryfer, duży kwiat, okrągły dywan, lampa pod sufitem. **Nie buduj mebli z pudełek.** Własne rzeczy na tylnej ścianie (drzwi, haczyk, tablica) stawiaj w kawałku ściany zwolnionym przez `setParams.clear` (zakresy x, np. `[[3, 8.5], [-0.2, 1.4]]`); reszta ściany zostaje urządzona. scene_check zgłasza „BRYŁA W MEBLACH SETU” i „MIGOTANIE ZE ŚCIANĄ SETU”.
- **Kamera na gołą ścianę.** W „drzwi” połowa ujęć w domu to postać na tle pustej ściany. Ustawiaj kamerę tak, żeby za postacią były meble (szafki x -14…-6, lodówka x -6…-3.3, komoda x 9…14, obrazki i zegar w środku), a nie tylko zwolniony kawałek ściany.
- **Ulica bez wyposażenia.** Bot dał `trees: false, lamps: false, benches: false` (bo drzewa wchodziły w jego drzwi) i ulica była łysa. Nigdy tego nie wyłączaj: miejsce na własne drzwi, ławkę czy stragan zwalniasz prostokątem w `setParams.clear` (`[x0, z0, x1, z1]`, np. `[[-12, -16, -6, -4]]`), reszta ulicy zostaje z drzewami. style_check --strict zgłasza „pełna sceneria”, scene_check „BRYŁA W MEBLACH SETU … drzewo/latarnię/ławkę ulicy”. Do tego tłum przechodniów w 2–3 pasach głębi.
- **Przytulas i kurtka przez ciało.** Tata z `castUpBoth` stał 1.7 od Leny (ręce przeszły przez nią), kurtka w ręce przy `armsUp` przechodziła przez czapkę. Silnik nie ma przytulania: postacie stoją co najmniej 2.4 od siebie, rzecz w ręce daleko od głów. scene_check: „POSTACIE NACHODZĄ”, „GŁOWA W BRYLE” (sprawdza też ruchome bryły z `to`).
- **Mimika.** Twarze są teraz większe i wyraźniejsze (większe oczy z brązową tęczówką, grube brwi, usta 1.4x, otwarty uśmiech `dotSmile`, uniesione brwi przy radości i zdziwieniu). Wykorzystaj to: w każdym ujęciu mina pasuje do zdania, zmienia się na ważnym słowie (`faces` z `word`), przy mocnej emocji zbliżenie na twarz (`close`), a dziecko (skala 0.6) kręć z jego wysokości, żeby twarz była duża.
- **Kontrola obrazu przed renderem:** obejrzyj storyboard i sprawdź każdy kadr: czy tło jest pełne (nie gołe), czy mina jest czytelna, czy nic nie przenika przez postacie.

## STATYŚCI NATURALNIE (Michał 21.12.2026: „niech wyglądają naturalnie, a nie chodzą w przód i w tył”; obowiązuje w KAŻDYM filmie)

Silnik (`src/engine/avatar/crowdMotion.ts`) sam pilnuje: idący statysta ma jeden kierunek przez całe ujęcie, część raz przystaje i rusza dalej, a kto dojdzie do końca prostokąta, zatrzymuje się. Stojący rozmawiają w grupkach 2-3 osób. Nikt nie przechodzi przez innych statystów ani przez bohaterów; kto się nie mieści, odpada.
- **Prostokąt `area` długi w kierunku marszu**: co najmniej 0.2 × liczba klatek ujęcia (bieg 0.42 ×), najlepiej 25-40 studów. W krótszym statyści szybko dochodzą i stoją.
- **Ulica**: `walk` 0.4-0.6, `bothWays: true`, `count` 5-9 na prostokąt 10 × 30. `groups` (0..1) ustawia, ile stojących rozmawia (domyślnie 0.7, gdy `walk` > 0). Widownia patrząca na coś: `walk` 0 i `facing` w stronę tej rzeczy.
- Nie udawaj przechodnia postacią z `path` tam i z powrotem: ścieżka tła też idzie w jedną stronę.

## PROSTA, CZYSTA ANIMACJA (Michał 16.12.2026 po filmie „dzwonek”: „autobus jak gówno, tekstury na siebie nachodzą”; obowiązuje w KAŻDYM filmie)

„Dzwonek” odpadł, bo bot składał duże rzeczy z gołych pudełek: autobus z zewnątrz i w środku, siedzenia zasłaniające dzieci do piersi, słupki przed twarzami, kamera wewnątrz brył, szkoła grana w secie kuchni. scene_check znalazł w nim 327 błędów, w Echo 0.
- **Każdy film gdzie indziej** (Michał 22.12.2026, zasady-shorts.md §15): nowe sety `funfair`, `beach`, `forest`, `school`, `shop`, `winter`; główne miejsce inne niż w 6 poprzednich filmach.
- **Akcja tylko w gotowych setach**: te z §15 oraz `sunnyStreet` (ulica), `tabletPlaza` (plac), `waterCourtyard`/`fireCourtyard` (dziedziniec), `kitchen` (kuchnia, dom), `nightField` (pole nocą), `volcano`, `aerialKingdoms` (widok z góry). Najwyżej 3 miejsca w filmie. Set ma pasować do miejsca z tekstu: autobusu czy szpitala nie udawaj kuchnią z szafkami (klasa = `school`, sklep = `shop`).
- **Bez wnętrz pojazdów i budynków, których silnik nie ma** (autobus, auto, pociąg, samolot, klasa, sklep, kościół). Jeśli historia ich potrzebuje: pokaż z zewnątrz, z daleka, jako tło, a ludzi przed nimi na ulicy. Lepiej zmienić scenę w scenariuszu niż budować model.
- **Rekwizyt z najwyżej ~12 brył**, prosty i czytelny w 1 s (tablica, skrzynia, ławka, lampa). Żadnych składanych pojazdów, maszyn, mebli z wieloma częściami. Więcej niż 140 brył w ujęciu = ZA DUŻO BRYŁ.
- **Dwie bryły nigdy nie mają ściany w tej samej płaszczyźnie** (to są „nachodzące tekstury”, migoczą). Nakładka (szyba, pas, napis) wystaje co najmniej 0.02 przed ścianę. Płaska rzecz leży 0.02 nad ziemią.
- **Postacie stoją wolno**: nic nie przechodzi przez tułów ani nogi, nic nie stoi między kamerą a twarzą mówiącego. Nie „sadzaj” postaci w pudełkach (silnik nie ma pozy siedzącej).
- **Kamera zawsze na zewnątrz brył**, a zbliżenie przedmiotu nie wypełnia całego kadru jednym kolorem (bałwan w „dzwonku”).
- **Kadr jak w viralowych animowanych Shortsach** (research 16.12: hity „In this town…”, poradniki twórców historii z klocków): w każdym ujęciu JEDNA rzecz na środku i ostro (twarz mówiącego w zbliżeniu, głowa i tułów na ~1/3 kadru, albo ważny przedmiot); tło ładne, ale spokojne i dalej (nic nie stoi między kamerą a twarzą); zbliżenia na emocję, plan ogólny tylko do pokazania miejsca; ruch kamery spokojny i celowy (najazd, lekki obrót), szybkie „whip” tylko na zwrotach; niskie, ciepłe słońce z cieniami; każda akcja ma swój dźwięk. Najpierw ułóż szare ujęcia (pozycje i kamera), obejrzyj storyboard, dopiero potem detale.
- **Przed renderem: `python studio/scripts/scene_check.py studio/projects/<nazwa>` ma dać 0 błędów „DO POPRAWY”**. Uwagi (nogi w bryle, ZA DUŻO BRYŁ) poprawiaj, gdy tylko się da.

## Open

From "ogorek" (2026-12-28, issue #62, night shop, set `shop`, render 52288149040 passed first time):
- **ElevenLabs credits can run out mid-day** (two films on 28.12): eleven_v4 costs about 0.4 credit per character of lektor.txt, tags and newlines included (1716 characters = 686 credits). Before lektor.yml, count `len(lektor.txt) * 0.4` against what is left; cut tags first (`[panicked, shouting]` -> `[shouts]`), then sentences. Without credits use the studio music generator (`story.music` moods, `mix_audio.py` without `--music`) instead of muzyka.yml.
- **New engine pieces**: creatures `cucumber` and `pizza` (avatar/creature.ts, shared `limbs()` helper), gear `shades` + `shadesLow` (sunglasses slid down the nose, eyes free) and `redEyes`, held props `bottle` and `pizzaHeld`; vfx palettes `green` and `pink`. A creature standing on a crate = actor `lift` equal to the crate height (scene_check: 0 errors).
- **Gesture arms cover faces in close-ups**: auto gestures from `dotSmile`/`happyArcs` and a held `bottle` put Darek's arm in front of his face (storyboard shots 13, 16, 19). Drop the prop in close-ups and give `life` 0.15 there.
- **A character facing a side shelf shows the back of the head**: yaw has to turn toward the camera side (`makaron`: yaw -35 -> +30 with the camera to his right-front); same for walkers (`dumny`: yaw 200 -> -25, camera ahead).
- **style_check counted INTERIOR_BRIGHT as night** ("INTERIOR" in the night list), so a film only in a shop got "0 % dziennych"; fixed (`not day or ...`). Text in the frame that must be readable (the sign) is a props `plate` with `text` "A|B" and `textSize`, not a `counter` (counters draw on top of everything).

From "kac" (2026-12-28, issue #61, giants on a new set `zimowaUlica`, render 52285901951 passed first time):
- **ElevenLabs Music can run out of credits right after the narration** (muzyka.yml failed: 460 credits left, 1062 needed). Then drop `--music` in the project's dzwiek.py: mix_audio.py uses music_bed.py with the moods from `story.music`. Order the music first, before the narration, when both are needed.
- **Giants (actor scale 3-4.2) work as plain cast members**: face height ≈ 4.6 × scale, close-up from ≈ 6.5 × scale in front (`close()` in projects/kac/make_story.py). scene_check wants ~9 studs between a 4.2 giant and anyone else, so a figure jumping from its pocket must start its path 9+ studs in front, not at the pocket.
- **New engine pieces**: set `zimowaUlica` (two rows of `snowHouse` with doors facing the street at x ±12.6, door z = house z), gear `eyeBags`, `stubble`, `bowtie`, `pocket`, `pocketCuke`, held props `cucumber`/`cucumberBit`/`cucumberTiny`(Bit), vfx palettes `green` and `pink`. A prop on a facade has to stand 0.18+ in front of the house front: the footprint circle reaches 0.1 past it (36 „BRYŁA W MEBLACH SETU” at x -12.5).
- **A camera within ~7 studs of a two-shot hides one face behind the other's arm** (przysięgam, obiecałem, first storyboard): shoot over the listener's shoulder with the speaker facing the camera, or drop the second person from the shot.
- **`spin` on a hero in a close-up turns the face away** (29_leb showed the back of Marek's head); use it only on wide shots.

From "polnoc" (2026-12-26, issue #59, New Year's Eve night, new set `podworko`, render 51997625314 passed first time):
- **A vortex beam on the person washes the frame white at night**: the first storyboard had 6 white tiles (shots 1, 33-39) with `beam` r 1.1-1.4 and gain 1.1-1.3. What worked: `beam` r 0.35-0.5, gain 0.3-0.38, and no beam at all when the camera is within ~10 studs of it (rift + `drain` + a flat glowing ring instead); `VORTEX(...)` in projects/polnoc/make_story.py.
- **Two-person shots longer than ~1 s need `still: true`**: the automatic punch-in from build-video.ts zooms on actor 0 and pushed Iga off the frame edge in 41_polnoc and 47_jeden (camera 15 studs away, she stood only 1.8 off the axis).
- **New engine pieces**: set `podworko` (params/places.json + `DRESS.podworko`; props `kamienica`, `zegarDom` with a hand-less clock face at y 16.6, z -41.7, draw the hands as `props` boxes with `pivot` + `rotZ`), held prop `mug`, actor `rise` [{f, v}] + `spin` (deg/frame) for a figure pulled into the sky, clips `earsCover` and `doze`; a `counter` with `follow` now rises with its owner.
- **A floating figure's close-up must aim below the face**: with the target on the head (y 9.4) the face of the lifted neighbour sat under the caption three storyboard rounds in a row; target y 6.8 from a camera at y 4.4 put it in the upper half.
- **Mug steam and a flare at the hand covered faces** in every two-shot (10_ziewa, 13_kubek, 46_specjalnie); drop `steam` near heads and keep flares at least 2 studs behind the face.

From "jutro" (2026-12-24, issue #55, New Year's Eve, new set `rynek`):
- **A beam that runs along the camera's line of sight is invisible**: Kuba's beam goes from the square back to the town-hall clock (mostly -z), so every front shot showed only a glow at the clock. Film the target from the side (`clockC(side=13..15)` in projects/jutro/make_story.py) and give day-time beams `gain` 2-2.6 (additive light disappears on a blue sky).
- **New place `rynek`** (params/places.json + `DRESS.rynek` in sets/places.ts): snowy town square in daylight with a town hall and clock tower (`townHall`, face at y 21.6, z -36.2), striped `squareStall`s (PĄCZKI, CZAPKI...), `potPine`, lamps, flag/lamp garlands. Close views of the tower fill the frame yellow below ~30 studs: use dist 24-34 with the camera 8-12 lower than the face.
- **Engine pieces**: `gear.freckles`, held props `donut` and `lantern`, clips `bow`, `munch`, `capDown`, `fingerUp`, `offer`, sound `sfx/psss.wav`. A 0.72 kid close-up reads with `kC` target y 2.5 from h 2.95; with y 2.85 the caption sat on his mouth (5 storyboard tiles).
- **No flash on frame 0**: a `flash` at f 0 washed the whole first frame (thumbnail) white; start hits at f 3-4. Check frame 0 with `npx remotion still ... --frame=0` after every change to shot 1.
- **Storyboard renders need `--timeout=240000`** for a busy place (first try died on the 33 s timeout); 48 frames take ~5 min at concurrency 4.

From "lampka" (2026-12-24, issue #54, kitchen at night, 76 s, render 51575095417 passed first time):
- **The kitchen window can show a story's own view**: lower it (`setParams.window` y0 4.4, y1 8.6) and put a dark facade (box at x -15.43) with glowing window boxes at x -15.38 in the opening, in front of the sky pane at -15.5. At the default y0 6.0 the window sat above a 0.72 kid's head and her close-ups showed only wallpaper (storyboard 2, shots 38-41).
- **Keep the set table clear of the window corner**: with `table.x` -8 it stood between the camera and Ola at the window in every close-up (only her head showed). `table.x` -4 (x -6.7..-1.3) left the corner x -15..-7 free for the camera.
- **Gesture clips toward the camera hide faces**: mama's `pointFwd` and Ola's `reachForward`/`armsUp` covered the face in 5 storyboard tiles. In close-ups use `stomp`, `clap`, `shrugOut`, or put the camera 60°+ off the pointing direction; also set `life` 0.2-0.6 on a scared kid in a close-up (fear gestures raise the arms).
- **A lamp that blinks = static props + `flare` with a `lit` track + flat `shockwave` (`dome: false`) at table height**; `blink_keys()` in `projects/lampka/make_story.py`. Frame 0 with flash k 0.3 and flare size 5 washed the hero white; k 0.12 and size 2.6 kept her face readable.
- **New engine prop `pawn`** (held chess pawn, `src/engine/avatar/held.ts`); `projects/lampka/dzwiek.py` makes the §17 tape-stop by editing the music file before `mix_audio.py --music`, so standard films get it without a custom mixer.

From "gwiazdka" (2026-12-23, issue #47, Wigilia, night market + snowy field):
- **Glow effects at night wash faces out fast**: first storyboard had 10+ white frames. What worked: aura `gain` ~0.3 (helper multiplies by 0.55) and `front` 0.08, `flare` size ≤ 0.7 × shockwave size with `lit` ≤ 0.6, `flash` k 0.25, `beam` r ≤ 0.35 and never between the camera and the hero (put it 8+ studs to the side), star point light ≤ 2.5 (0 in close-ups).
- **New engine pieces**: vfx `gwiazda` (star on a path, `red`, `trail`), `rysy` (sky cracks, `k` track, `gain` ≤ 0.8, put at y 120 so close-ups still see faces), `lampki` (fairy-light string going out/on), all in `src/engine/vfx/gwiazda.ts`; `gear.backpack`; clips `pointDown/pointSky/pointFwd/hideHand/elbowUp/starHold/windUp/throwUp/pockets/scratchHead/countFingers/stomp/fly`; crowd mood `angry`.
- **Fairy lights near the camera turn into giant colour discs**: keep `lampki` strings 8+ studs from the camera (z ≤ -9 with the camera at z ≥ 0) and bulbs at 1.35× colour, halo 0.45.
- **Faces under the caption**: captions sit at ~67 % of the frame; for the 0.6 child aim the camera at y 2.4 from h 2.7, for the 0.8 kid in the pause shots aim at y 2.6–3.1, or the face lands under the word.
- **`storyboard.ts` overwrites `beats.md`**: keep your own "Autorskie" part in a separate file and prepend it after the last storyboard run; `projects/*/final.json` and `public/audio/` are git-ignored, add them with `git add -f` before the render.

From "pokretlo" (2026-12-21, issue #24, first speed-dial film):
- **Never use `motionBlur` ranges in a film**: a blurred frame (8 samples) takes 30+ s on swangle, and every render chunk starting on one died on Remotion's 33 s first-frame timeout (run 50896918115, 4 of 20 chunks). For speed use the new actor `trail` (see-through copies; `trailLag` in frames so copies sit ~1 stud apart: 0.9 at 1 stud/frame, 0.2 at 5) — it also smears fast-shaking arms (`jarShake`).
- **The speed dial is an engine feature**: actor `dial` {v, changes [{f, v, rust}], rust}, crowd `dial` (fraction), vfx `dial` for close inserts (pos, r, changes); `src/engine/avatar/dial.ts`. A pure white face bloomed out in full sun until it got a grey tint (#c4c0b8).
- **Face and belt in one close-up**: a 0.76 kid needs distance ~6.4 with target y 3.0 (`kubaD` in projects/pokretlo/make_story.py); at 4.4 the head was cut and the caption sat on the dial. Clips that bring a hand to the belt (`dialTwist`) hide the dial: keep the inward roll small (-8).
- **Runners and tracking shots: camera ahead, looking back** (again, as in "promise"): four storyboard shots (cantStop, caught, dadBlur, focus) first showed only backs of heads.
- **Insert shots of a prop need a frame around it**: a 3.2-wide coat patch behind the dial filled the frame yellow; 2.6 wide with the camera ~5 away shows the square around it.

From "promise" (2026-12-21, issue #20, first English film):
- **A glowing hand is an engine feature now**: actor `glow` (`hand` R/L/pocket, `on`/`off` frames with a flash, `size`, `light`) and crowd `glow` (fraction of passers-by with a glowing right hand), in `src/engine/avatar/glow.ts`. Keep `size` at 1.0-1.3: the first storyboard used 2.2 and the halo covered whole faces.
- **Never raise a glowing (or any lit) hand with `handUpQuick` in a close-up**: at 120 degrees it sits in front of the face. Use the new `showHand` clip (hand at chest height, out to the side) and put the camera on the character's left side (`side` +2), so the hand lights the face without hiding it.
- **Walking shots need the camera AHEAD of the walkers** (camera further along the path, looking back): with the camera behind them both walk shots and "pastLamp" showed only the backs of heads. Same for a character looking at a door: turn them to the camera and let the door sit behind.
- **A right-hand prop or glow points to the character's right (screen left when they face the camera)**: in the opening shot the lady's glowing hand was off frame until she was moved to the right of Leo and turned toward him. Place the person so the hand points into the frame.
- **Re-render only the changed storyboard frames** (`--frames=n-n` per range, copy into the board folder): 11 fixed shots took about 3 minutes instead of 7 for the whole board.

From "wulkan" (2026-12-21, issue #16):
- **Frames are 0-indexed in storyboard renders**: `--frames=a-b` and `element-NN.jpeg` start at 0, so shot n is frame n-1. Re-render only changed shots (`--frames=k-k` into its own folder, copy over) instead of the whole board (5.5 min).
- **Far camera targets need an explicit `to`**: `cam()` pushes 12 % of the distance toward the target, which at 100 studs moves the camera 12+ studs and puts the hero inside the lens or out of the frame. For targets beyond ~40 studs pass `push=0, to=[...]`, and aim the target only 10-15 degrees above the horizon so the hero stays in the lower third.
- **The volcano set's own houses are 9-15 studs wide** (made for a 150-radius cone): set `houses: None` and build small colour houses as props (`VILL()` in `projects/wulkan/make_story.py`); the new `meadow` param adds flowers, trees and a path on the plain.
- **The kitchen set still adds its old plank table and two chairs** next to the dressing: pass `table: None, chairs: []`, or they block half the shots.
- **Street trees and lamps stand at x ±8.3 every 11 studs** (z 8, -3, -14, -25...): a camera at x 6.6, z -0.2 sat inside a tree (green frame). Keep street cameras within x ±5 or check the storyboard tile.

From "drzwi" (2026-12-20, issue #14):
- **Doors with a counter are a reusable helper**: `DOOR()` in `projects/drzwi/make_story.py` builds frame, swinging leaf (pivot + `rotY`→`rotY1`), glowing doorway and a plate that swaps text on one frame (old plate `to` far behind the wall, new one from there). Every part sits 0.02+ off the wall, or scene_check flags it (360 errors in the first draft).
- **Street lamps and benches of sunnyStreet stand right in front of facade doors**: set `lamps: false, benches: false` when the story happens at a house door.
- **Snow flakes near the camera read as big white squares**: size 0.08 outdoors, 0.06 indoors and only a small box at the open door.
- **A character facing a wall shows the back of the head from the room side**: turn them sideways (yaw ±90) and put the camera on the side they face.
- **Snow footprints read as paper sheets on a pale floor**: make the floor dark wood (`floor`, `floorDark`) and build each print from a sole and a heel.

From "dzwonek" (2026-12-16, issue #12):
- **Portrait frames are narrow**: at 12 studs and fov 47 only about ±3 studs fit sideways. Keep two-person shots within x ±1.8 of the camera axis or pull back to 14+ (flashA lost both children at x ±4).
- **Interior cameras sit inside seat boxes easily**: put the camera in the aisle (x 0) and keep seat backs on the camera side only for people facing the camera; a seat back between camera and a person who faces away hides them (shoes shot, Antek).
- **Ground-level detail needs a lift**: people standing on a 0.3 floor box sink 0.3 (laces vanished); give them `lift` equal to the floor height.
- **Render storyboard frames with `--concurrency=4` at most (4 CPUs) and at most 2-3 renders in parallel**: six parallel renders were killed for memory and left white or black placeholder frames; check every frame after patching single shots.
- **Own sounds are cheap**: `scripts/sfx_synth.py` makes bell, horn, whistle, engine, keys etc. in code (no foreign recordings); the style check wants at most 10% empty shots, so put a person or crowd in every exterior.

From the hits analysis (2026-12-15, zasady-shorts.md §10–11):
- **Title states the world's rule as a concrete picture** ("W tym mieście każdy ma myśli nad głową"), never a vague
  "Nikt nie…" (guzik 13 views, newton 8, hits 1100–1500). The same rule must be heard in the first 2 sentences;
  `shorts_check.py` now checks both, plus no references to other videos ("w poprzednim filmie", "część 2").
- **Write `Autorskie:` in beats.md** before the script: what is new in this idea. After 72 h add an entry to
  `lab/analiza-filmow.md` and change ONE thing in the next video.

From "chmurka" (2026-12-15, issue #9):
- **Thought clouds are an engine feature now**: `vfx: thought` (icon or `icons` list, `dark`/`glow` keys, `appear`) over a head, `crowds[].thoughts` (0..1) for the crowd; pictograms live in `src/engine/avatar/icons.ts`. Put clouds at y 7.6 (size 3.4) over adults and y 4.9 (size 2.3) over the child.
- **A big cloud must hang FAR away** (z -95, y 36, size 50) and be filmed from 100+ studs; closer than that the camera sits inside it and the frame turns flat grey or white (three storyboard rounds). Keep `glow` at 0.2 for a lit cloud, bloom does the rest.
- **Default rain is far too thick for 720x1280**: use `count 1300, length 2.2, width 0.016, opacity 0.32` (helper RAINX in projects/chmurka/make_story.py). The water vfx needs grey `deep/light/line` colours in a storm; the default is turquoise pool.
- **Crowd members stand between camera and subject in close shots**: end the crowd rectangle behind the subject (`z1`) and widen the gap (`gap` 9-10) around a prop like the bench; a sign in front of a kiosk worker hid her face, so put signs on the roof.
- **Since 15.12.2026 nothing goes to YouTube before Michał's OK**: studio-render only renders and checks, preview is a draft release (`preview/podglad.json`), upload happens after his comment "OK" (studio-zatwierdz.yml). `youtube.json` needs `"issue": <number>` so the workflow can answer in the right issue.

From the Shorts research (2026-12-14):
- **Read `lab/zasady-shorts.md` before writing any script, title or description**, and run
  `python scripts/shorts_check.py projects/<name>` on script.txt and youtube.json; fix every „DO POPRAWY” line before
  the voice is recorded. Key points: the world's rule in the first sentence and visible in the first frame, 2–3 planted
  details that return in the finale, no moral and no call to action at the end, a new rule/names/twist type every video.


From "guzik" (2026-12-14, issue #3):
- **Remotion cannot download its own browser here.** Render storyboards with `--browser-executable=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell --gl=swangle --concurrency=4`; 49 frames take about 4 minutes, so run them in the background.
- **A props item with a `pivot` turns about the pivot, not its own centre.** Use `mrotX/Y/Z` for the item's own turn (clock face, hand). A missing default for `to` once displaced a whole wobbling tower out of frame (fixed in `vfx/index.ts`).
- **Static props sit between the camera and the subject.** The first plate stood in front of the button and hid it in most shots; keep the tablet to the side (x 3.3) and aim close-ups at it. Check that the key object is visible in every shot of the storyboard.
- **A tower or building on the camera side of the set blocks wobble shots.** Put the camera on the clear side (x +13) and keep set pieces out of the 3-4 studs around the medium-shot lane.
- **Cat, scarf and bread are cheap props, not characters.** `vfx: cat` (walk, yawn) and boxes held near the hand read fine at medium range; the scarf reads as a "T" on the chest, so keep it narrow.

From the user's sound pack (2026-11-21):
- **Use the user's 18 labelled sounds in every video**, as `sfx/usage.md` says: pops and clicks on appearances and changes,
  whooshes on whips, risers ending on reveals (`lead` = the riser's length), `transition` on changes of place or time,
  `riser_fear` before the disaster, `money` on money. They are added to the rain, fire and crowd layers, not instead of them.

From the user's frame-by-frame review and round 3 (2026-11-21, final 75.3: measured 83.5, visual 56):
- **Faces must be alive in every shot** (the user). Nobody holds one expression: the speaker's mouth follows the words
  (`talk` on the actor), everyone blinks (automatic), expressions change on the meaningful word, eyes look at things
  (`look`). The generator adds a second expression to any actor left on one.
- **Walking and running must really travel** (the user). Give the actor `to` or `path`; attach what belongs to them
  with `follow` on the effect; move the camera with them. Keep crowds out of the walker's lane.
- **Crowds have faces and move** (the user): set `mood` to fit the beat and `walk` above 0 in street scenes.
- **Never put a table or prop between two characters and the camera side-on** (the user). Use over-the-shoulder,
  then a close-up, then a front two-shot with furniture low in the frame.
- **Day scenes need haze as well as a blue sky.** Keep fog density near 0.004 with a pale blue fog colour, and add
  bloom 0.3: a clean sky without haze reads flatter than the target.
- **Caption on the face:** in any close-up, keep the chin above 62 % of the frame height (the mop shot and Grandma's
  close-up failed). Check the last frame of each close-up.
- **Reviewer scores vary by about 4 points** between runs on similar pictures. Do not read a 2-point change as real;
  compare item by item.
- **Check a patch script saved its file.** An assertion half-way through a patch aborted before writing, and a
  20-minute render started on the old shots. Verify one changed line after every patch.

From "rain-liars" round 2 (2026-11-21, final 76.6: measured 84.1, visual 59):
- **A push-in on a close-up ends on a torso.** For close-ups use a push of 8 % at most (or a sideways drift only),
  so the last frame still holds the whole head. Check the LAST frame of each close-up, not the middle one.
- **The day act is the weak act.** `DAY_SUN` and `DAY_COOL` skies read as flat grey: give day scenes a blue sky with
  cumulus (`sky.top` bluer, `cloudCover` 0.35, brighter `cloudLight`), a warm key with visible shadows, and haze.
- **One street, one square, one kitchen is too few places for 2 minutes.** Plan at least six distinct locations and
  open each with a wide or high establishing shot; use one low angle for the threat.
- **The hero's saturated top looks pasted in at night.** Lower its saturation a step, or tint characters with the
  scene (lower hemisphere light, stronger coloured key) so they take the firelight.
- **White-outs:** cap bloom on shots with many flames (`post.bloom.strength` 0.35) and keep the lightning frame's
  exposure at 1.1.

From "rain-liars" (2026-11-20, final 74.4: measured 82.7, visual 55):
- **Too few sound effects** (the user, 2026-11-21: "very less sfx"). Hit and whoosh are not enough. Every video gets
  recorded sounds for what is on screen: fetch them with `scripts/sfx_fetch.py` and place them with `sfx` on the
  shots (rain-liars went from 17 sounds to 120: rain under every cloud, fire, pops, drips, thunder, crowd).
- **Close-ups show too much torso and crop the head.** Use camera target y 4.6-4.8 and distance 7.5-8.5 for a
  close-up, so the face sits in the upper-middle and the torso takes under half the frame.
- **Night flames blow out to white discs.** Keep `flame` size at 3 or less at night, or lower its burst and halo
  gain in `src/engine/vfx/index.ts`; add a `steam` puff above each as smoke.
- **Crowds stand in one flat row; sets are bare.** Use two or three crowd bands at different depths and at least two
  props in every shot longer than 1.5 s (kitchen and street especially).
- **Day and dusk scenes are flatly lit and skies are flat.** `DUSK_MAGENTA` needs cloud cover and a key from the
  camera side; always add the street fog override to `DAY_SUN`.
- **A resolved story ends in daylight, which flattens the arc score.** Grade the coda as late afternoon (lower
  exposure, warmer key) instead of full day.
- **A long video must be rendered with `--timeout=180000`**, and storyboards in batches of about 17 frames
  (`--frames=a-b`, then rename to three-digit numbers); frame files from short ranges get two-digit names.

Earlier:
- **Scenes are too still.** Both test videos measured a frame-to-frame change of 1.3–1.7 against the target's 9.6
  (QA category "camera", 48–49 of 100). In `story.json`: push in 15–25 % on every shot instead of 8–15 %; use more
  whip-ins on new subjects; put a crowd, a moving effect (embers, flames, fireballs, rain) or a second gesture in
  every shot longer than 1.5 s.
- **Frames are too empty.** Edge density 6–9 % against the target's 13.6 % (category "detail", 50–56). Stage shots with
  crowds, props and textured walls behind the subject; avoid framings that are mostly plain ground or sky.
- **Night shots run too warm.** Warmth in the last third was 2.8–3.0 times the first third; the target's is 1.7
  (category "arc", 51–66). For night shots add `lookOverrides` with a less saturated key light
  (`"color": "#ffd8c0"`) or a lower `post.grade.gain` red, and check the storyboard's colour score.
- **Cut more often.** By this tool's detector the target has 40 cuts per minute and a mean shot of 1.46 s. One shot
  per sentence is the minimum; add cuts on clause starts and punchline words.
- **Pauses.** The stand-in voice left a median pause of 0.56–0.58 s; the target's is 0.36 s. Ask the narrator to keep
  the gaps between sentences short.

## Built in

- **Scenes are too still / frames too empty** (first two tests): push-ins of 15-25 %, crowds and effects in every shot. Camera rose from 48 to 78 and detail from 50-56 to 75 on rain-liars. Now the default in the story helpers (`projects/rain-liars/make_story.py`).
- **Pauses too long:** `scripts/tighten_pauses.py` shortens them in the recording.

## SWIAT3D
- **Postać leżąca (np. czołganie pod wagonem):** obrót w `custom` wokół stóp wyrzuca głowę poza płótno postaci (x < -270). Najpierw `translate(1060,1480)`, potem `rotate`, `scale(.78)` i dopiero `translate(-425,-1500)`; `u` przesuń w lewo. Bez ręcznego `d` (głębia z tła), bo leżąca postać za płaszczyzną ziemi znika.
- **`d` aktora nie może być funkcją** (tylko `u`, `v`, `H`): z funkcją postać po cichu znika z kadru. Ruch w głąb robi się samym `v` i `H`.
- **Szybkie sprawdzanie teł lokalnie:** `miejsca.py <p> <nazwa> 40 8` liczy się 5–20 s, a głębia ma zawsze pełny rozmiar, więc `render.mjs kadry` działa na takich podglądach. Kadry próbne poprawiaj na podglądach, a `etap=tla` puść raz na końcu.
- **Postać za stołem lub ladą w sali:** `d` musi być większe niż odległość TYLNEJ krawędzi stołu od kamery (y_stołu − y_kamery + pół głębokości stołu, np. 6.9 przy stole 6.2 m dalej). Z mniejszym `d` postać stoi przed stołem i widać jej nogi (huescar: rada, archiwum, kuchnia).
- **Ludzie bardzo daleko (d > 50) w widoku z góry giną między dachami.** Lepiej narysować ich w chmurce: w `over` `person(G(),wygląd,{…})` po `translate`/`scale`, wtedy zawsze są widoczni (huescar: dyplomaci w 1814).
- **Suchy krajobraz (Andaluzja):** `gory_las(..., iglaste=.8, kol='#8a7a52')` daje sosnową sierrę zamiast zielonych Appalachów; mgiełka `mgla('#d9d6cc',…)` w ciepłym kolorze.
