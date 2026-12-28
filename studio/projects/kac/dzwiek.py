"""Miks filmu „kac”: lektor + muzyka z silnika (nastroje z story.music, bo ElevenLabs Music nie miał kredytów 28.12.2026), ściszona pod głosem, + dźwięki z sounds.json.
usage: python3 projects/kac/dzwiek.py  (z folderu studio, po build-video.ts)  -> public/audio/kac.wav"""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ST = os.path.join(HERE, "..", "..")
subprocess.run([sys.executable, os.path.join(ST, "scripts", "mix_audio.py"), os.path.join(HERE, "audio", "narration.wav"), os.path.join(HERE, "words.json"),
                os.path.join(ST, "public", "audio", "kac.wav"), "--sounds", os.path.join(HERE, "sounds.json"), "--sfx-dir", os.path.join(ST, "sfx")], check=True)
