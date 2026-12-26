# przebieg muzyki filmu „ostatni” (czyta go scripts/aury_dzwiek.py)
A0 = onset(TR["walka_a"], 0, 3); BA = 240 / 155                  # początek i długość taktu utworu walki
pz = sh("pauza"); eye0, blink, eye1 = kiedy("oko", "ksiezyc"), kiedy("lup", "ksiezyc"), kiedy("oko", "ksiezyc", 1)
near = first_hit(sh("blizej") + 0.1); shot = first_hit(sh("strzelilismy")); stone = first_hit(sh("skamienial")); hall = first_hit(sh("ratusz")); jump = first_hit(sh("skok"))
left, right, head = first_hit(sh("lewy")), first_hit(sh("prawy")), first_hit(sh("zGlowki")); bite = kiedy("trzask", "gryzie"); under = kiedy("oko", "okoPodNimi"); fall = first_hit(sh("krolSpada")); block = first_hit(sh("stanal")); white = sh("czarnaGora")
CISZA = [(blink, eye1), (near - 0.35, near), (hall - 0.25, hall), (head - 0.3, head), (bite - 0.3, bite), (kiedy("bek", "polowa") - 0.1, at(17)), (under - 0.3, under), (block - 0.35, block), (white - 0.5, white + 0.25), (sh("ostatni") - 0.3, sh("ostatni"))]
GASNIE = [(blink + 0.1, eye1)]
WZOR = (jump, sh("zGlowki")); WOJNA = [(0, at(2)), (near, at(6)), (shot, at(9)), (hall, at(14)), (jump, sh("snieg")), (bite, sh("polowa")), (at(17), under), (fall, sh("zaslania")), (block, sh("czarnaGora") - 1), (sh("ostatni"), total)]
seg("walka_a", A0, 0, at(2), 1.05, fo=0.2)                       # phonk od pierwszej klatki
seg("tlo", 8, at(2) - 0.12, blink, 1.0, fi=0.2, fo=0.02); rise(at(2, 4), eye0, 0.25)
drop(eye1, 0.7); seg("tlo", 20, eye1, near, 1.05, fo=0.03); rise(at(5), near - 0.35, 0.3)
drop(near); seg("walka_a", A0 + 4 * BA, near, at(6), 1.05, fo=0.15)
seg("tlo", 30, at(6) - 0.1, shot, 0.95, fi=0.15); rise(at(7, 2), shot, 0.3)
seg("walka_a", A0 + 8 * BA, shot, at(9), 1.05, fo=0.2)
seg("tlo", 38, at(9) - 0.1, stone, 0.9, fi=0.2); beats(at(9, 2), at(10), 0.8, 0.3); rise(at(10), stone, 0.4)
drop(stone); seg("strata", 12, stone, at(12), 1.1, fo=0.2)        # Pierwszy zamienia się w kamień: walka milknie, zostaje żal
seg("tlo", 46, at(12) - 0.1, sh("naSlepo"), 1.0, fi=0.15)
seg("walka_a", A0 + 8 * BA, sh("naSlepo"), hall, 0.95, fo=0.03)
seg("walka_a", A0 + 12 * BA, hall, at(14), 1.05, fo=0.05); rise(at(14), jump, 0.25)
drop(jump); seg("walka_a", A0 + 16 * BA, jump, head, 1.15)       # skok i cała bitwa na księżycu jednym ciągiem
drop(head); seg("walka_a", A0 + 24 * BA, head, sh("snieg") + 0.2, 1.2, fo=0.4)
seg("tlo", 54, sh("snieg") - 0.1, at(16), 0.7, fi=0.3, cut=1200)
seg("tlo", 60, at(16) - 0.05, bite, 1.0); rise(at(16), bite - 0.3, 0.35)
drop(bite); seg("walka_a", A0 + 20 * BA, bite, sh("polowa"), 1.1, fo=0.2); seg("tlo", 66, sh("polowa") - 0.1, at(17), 0.8, fi=0.2, cut=1500)
seg("walka_a", A0 + 28 * BA, at(17), under, 1.1, fo=0.03); rise(at(18), under - 0.3, 0.3)
drop(under, 0.9); seg("tlo", 70, under, pz + 0.4, 1.1)
seg("tlo", 70 + pz + 0.4 - under, pz + 0.4, sh("graj"), 0.8, fi=0.2, cut=700); rise(sh("graj"), at(20), 0.28)     # pauza: phonk zza ściany
drop(at(20)); seg("walka_a", A0 + 4 * BA, at(20), sh("zaslania"), 1.0, fo=0.15); rise(at(21), fall, 0.3)
seg("strata", 14, sh("zaslania") - 0.1, at(25), 1.1, fi=0.15, fo=0.2)   # Król, Kasjan, burmistrz
seg("tlo", 76, at(25) - 0.1, block, 1.0, fi=0.1, fo=0.03); beats(at(25), at(25, 4), 0.7, 0.35); rise(at(25, 4), block - 0.35, 0.45)
drop(block, 0.95); seg("walka_a", A0 + 24 * BA, block, at(28), 1.15, fo=0.15)
seg("strata", 24, at(28) - 0.1, white, 1.25, fi=0.12); rise(at(28, 4), white - 0.5, 0.3)
seg("strata", 30, white + 0.2, sh("wstal"), 0.75, fi=0.8, cut=1600); beats(sh("dwaZera"), sh("wstal"), 0.9, 0.3)
seg("strata", 38, sh("wstal"), sh("ostatni"), 1.1); rise(sh("wstal") + 0.2, sh("ostatni") - 0.3, 0.45)
drop(sh("ostatni"), 1.0); put(boom(), sh("ostatni"), 0.6, 0, 0.4); seg("walka_a", A0 + 8 * BA, sh("ostatni"), total + 1.0, 1.2)
