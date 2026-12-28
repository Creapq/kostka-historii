"""Który polski lektor nagrywa teraz (lektor.yml, voice=auto).
Kolejka (Michał 22.12.2026): Hubert, Jakub, Mateusz, Vincent (Karolina wypadła 28.12.2026: autor usunął głos z ElevenLabs); każdy nowy film bierze następny głos.
Ponowne nagranie tego samego filmu zostaje przy głosie, który już go czyta.
usage: git log -n 300 --format=%s | python kolejka_glosow.py <projekt>   (commity od najnowszego)
Nowy głos w kolejce: dopisz nazwę tutaj i jej ID w PREMADE (eleven_narration.py)."""
import re, sys

KOLEJKA = ["Hubert", "Jakub", "Mateusz", "Vincent"]
COMMIT = re.compile(r"^Lektor (\S+)(?: \((jednorazowo )?głos (\S+)\))?: (\S+)")


def nastepny(commity, projekt):
    nagrania = []
    for c in commity:
        m = COMMIT.match(c)
        if not m or "[en]" in c:
            continue
        zamowiony, jednorazowo, uzyty, film = m.groups()
        # głos jednorazowy nie przesuwa kolejki: liczy się ten, który był zamówiony
        glos = uzyty if uzyty and not jednorazowo else zamowiony
        if glos in KOLEJKA:
            nagrania.append((film, glos))
    for film, glos in nagrania:
        if film == projekt:
            return glos
    return KOLEJKA[(KOLEJKA.index(nagrania[0][1]) + 1) % len(KOLEJKA)] if nagrania else KOLEJKA[0]


if __name__ == "__main__":
    print(nastepny(sys.stdin.read().splitlines(), sys.argv[1]))
