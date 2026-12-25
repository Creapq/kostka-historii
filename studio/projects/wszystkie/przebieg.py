# przebieg muzyki filmu „wszystkie” (czyta go scripts/aury_dzwiek.py)
B0 = onset(TR["walka_b"], 0, 4); BB = 240 / 145; K0 = onset(TR["koniec"], 0, 4)
pz = sh("pauza"); stepT = first_hit(sh("krok")); up = first_hit(sh("wstalem")); crack = kiedy("trzask", "krysztal"); one = first_hit(sh("cyfry")); wave_ = first_hit(sh("nieMialaKogo")); eyes = first_hit(sh("goraOczy")); rise_ = first_hit(sh("wszystkieGory"))
byk, bite, pull = first_hit(sh("zByka")), kiedy("trzask", "naCzole"), first_hit(sh("kostka")); again = sh("zPowrotem"); see = kiedy("oko", "wWodzie"); done = first_hit(sh("kamienial")); hit_ = first_hit(sh("uderzyl")); moon_ = sh("niemruga")
CISZA = [(stepT - 0.3, stepT), (up - 0.45, up), (crack - 0.25, crack), (eyes - 0.35, eyes), (byk - 0.2, byk), (bite - 0.2, bite), (sh("zrozumialem"), sh("zrozumialem") + 0.3), (at(27) - 0.05, at(27, 3)), (see - 0.35, see), (hit_ - 0.42, hit_), (sh("raz") - 0.5, sh("raz")), (sh("niktSie") - 0.6, sh("niktSie"))]
GASNIE = [(sh("raz") - 0.45, sh("raz"))]
WZOR = (byk, at(22)); WOJNA = [(0, at(1, 4)), (stepT, at(4)), (up, at(11)), (one, at(13)), (wave_, at(14)), (eyes, pz), (rise_, at(18)), (sh("wszyscy"), sh("licznik")), (at(30), moon_)]
seg("walka_b", B0, 0, at(1, 4), 1.0, fo=0.15)                    # od pierwszej klatki ten sam potwór i ta sama siła, co na końcu części czwartej
seg("tlo", 0, at(1, 4) - 0.1, stepT, 1.0, fi=0.1, fo=0.03); rise(at(3), stepT - 0.3, 0.4)
drop(stepT, 1.0); seg("walka_b", B0 + 2 * BB, stepT, at(4), 1.05, fo=0.3)
seg("tlo", 12, at(4) - 0.2, at(9), 1.05, fi=0.25, fo=0.3); beats(at(7), at(8), 0.85, 0.35)      # rozpacz: klęczy pod stopą olbrzyma
seg("tlo", 34, at(9) - 0.2, up, 0.9, fi=0.3, fo=0.03); rise(at(10) - 1.2, up - 0.45, 0.4)
drop(up, 0.9); seg("walka_b", B0 + 4 * BB, up, at(11), 1.05, fo=0.2)
seg("tlo", 44, at(11) - 0.15, one, 1.0, fi=0.15); rise(at(11, 6), one, 0.35)
drop(one); seg("walka_b", B0 + 8 * BB, one, at(14), 1.05, fo=0.3)
seg("tlo", 52, at(14) - 0.2, eyes, 0.9, fi=0.25, fo=0.03); rise(at(15) - 0.6, eyes - 0.35, 0.35)
drop(eyes); seg("walka_b", B0 + 12 * BB, eyes, pz + 0.4, 1.1)
seg("tlo", 58, pz + 0.4, sh("graj"), 0.8, fi=0.2, cut=700); rise(sh("graj"), rise_, 0.35)        # pauza: phonk zza ściany
drop(rise_, 1.0); seg("walka_b", B0 + 16 * BB, rise_, at(18), 1.15, fo=0.2)
seg("tlo", 62, at(18) - 0.1, sh("wszyscy"), 0.9, fi=0.1); rise(at(18), byk - 0.2, 0.45)
seg("walka_b", B0 + 21 * BB, sh("wszyscy"), byk, 0.9, cut=900)
drop(byk, 1.0); seg("walka_b", B0 + 24 * BB, byk, sh("licznik"), 1.15, fo=0.1)                   # wielka bitwa jednym ciągiem
drop(pull, 0.7); drop(again, 0.8)
seg("walka_b", B0 + 40 * BB, sh("licznik") - 0.05, at(24), 0.85, cut=1800, fo=0.3); rise(at(23), at(24), 0.3)
seg("tlo", 40, at(24) - 0.2, at(27), 1.0, fi=0.3, fo=0.05); beats(at(25), at(26), 0.75, 0.4)
seg("tlo", 50, at(27, 3), see, 0.7, fi=0.2, cut=1200); beats(at(28), see, 0.6, 0.4)
drop(see, 0.9); seg("tlo", 60, see, done, 1.1, fo=0.05); rise(at(29), done, 0.35)
seg("walka_b", B0 + 30 * BB, done, at(30), 0.9, cut=600, fo=0.1)
seg("walka_b", B0 + 32 * BB, at(30), hit_, 1.1, fi=0.1, fo=0.03); rise(at(30), hit_ - 0.42, 0.5)
drop(hit_, 1.1); put(boom(), hit_, 0.8, 0, 0.5); put(crash(), hit_, 0.12, 0, 0.6); seg("walka_b", B0 + 48 * BB, hit_, sh("raz") - 0.4, 1.2, fo=0.3)
put(boom(), sh("raz"), 0.5, 0, 0.5); seg("koniec", K0, sh("raz"), at(34), 1.0, fo=0.3)
seg("koniec", K0 + 8 * 240 / 95, sh("niktSie"), at(36), 0.8, fi=0.05, fo=0.4, cut=2500)
seg("koniec", 54.5 - (total + 1.0 - at(36)), at(36) - 0.4, total + 0.6, 1.25, fi=0.6)      # wyjście z miasta: ostatni akord utworu kończy film
