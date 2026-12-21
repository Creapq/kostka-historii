"""Nagrywa próbki głosów ElevenLabs (do wyboru lektora) do folderu probki-glosow/."""
import json
import os
import subprocess
import sys
from pathlib import Path

from .plan import eleven_voices, tts_eleven

TEXTS = {"pl": ("W moim mieście, gdy kończysz dwanaście lat, zapominasz wszystko. "
        "Ja obudziłem się w dniu urodzin… i pamiętałem każdy szczegół."),
         # Filmy na przemian EN/PL od 21.12.2026: próbka angielska do wyboru angielskiego lektora.
         "en": ("In my town, the day you turn twelve, you forget everything. "
                "I woke up on my birthday… and I remembered every single detail.")}
LANG = (os.environ.get("PROBKI_JEZYK") or "pl").strip().lower()
if LANG not in TEXTS:
    LANG = "pl"
SUFFIX = "" if LANG == "pl" else f"_{LANG}"


def main(names):
    out = Path("probki-glosow"); out.mkdir(exist_ok=True)
    voices = eleven_voices()
    if not names:
        names = [v["name"] for v in voices if v.get("category") == "premade"][:12]
    listing = []
    for n in names:
        wav = out / f"{n.split()[0].lower()}{SUFFIX}.wav"
        try:
            tts_eleven(TEXTS[LANG], wav, {"voice": n, "language": LANG})
        except Exception as e:
            print(f"{n}: błąd {e}", file=sys.stderr); continue
        mp3 = wav.with_suffix(".mp3")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav), "-b:a", "96k", str(mp3)], check=True)
        wav.unlink()
        meta = next((v for v in voices if v["name"] == n or v["voice_id"] == n), {})
        listing.append(f"- [{n}]({mp3.name}) {json.dumps(meta.get('labels', {}), ensure_ascii=False)}")
    if not listing:
        sys.exit("Żadna próbka się nie nagrała (zobacz błędy wyżej).")
    (out / f"README{SUFFIX}.md").write_text(f"# Próbki głosów ({LANG})\n\n" + "\n".join(listing) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main([a for a in sys.argv[1:] if a])
