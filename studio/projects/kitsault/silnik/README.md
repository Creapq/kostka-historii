# Styl „rysunek w świecie 3D”

Tła liczy Blender Cycles (`tla/plates.py`, obraz i głębia), postacie rysuje Canvas 2D (`puppet.js`), a three.js składa je w ruchomy kadr 2,5D (`engine.js`).

1. Folder roboczy `/tmp/f`: skopiuj `tla/*` do `/tmp/f/`, pozostałe pliki do `/tmp/f/film/`, zainstaluj `npm i` i `pip install bpy` (Python 3.13).
2. Tekstury: `node tex.mjs`, potem `node png.mjs map s_bank …` (nazwy plików z `svg/`).
3. Tła: `P=100 S=18 bash runp.sh street_night front_night …`. Każde liczy się od 1 do 8 minut, najlepiej dwa ciągi naraz.
4. Pauzy i głośność lektora: `python film/pauzy.py narration_surowe.wav words_surowe.json script.txt film/nar.wav film/words.json`.
5. Kadry próbne: `node film/render.mjs kadry <folder> 1 <ujęcie>:<0..1>`; cały film: `node film/render.mjs film <folder> 4`.
6. Dźwięk: `node film/render.mjs info`, potem `python film/dzwiek.py film/nar.wav film/info.json <folder muzyki> film/mix.wav`.

Ujęcia, efekty i dźwięki jednego filmu są w `shots.js`. Czasy biorą się ze słów lektora przez `at(linia, słowo)`.
