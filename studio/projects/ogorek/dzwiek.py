"""Miks filmu „ogorek”: lektor + muzyka z generatora studia (nastroje ze story.music, bez ElevenLabs Music) + dźwięki z sounds.json.
usage: python3 projects/ogorek/dzwiek.py  (z folderu studio, po build-video.ts)  -> public/audio/ogorek.wav"""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ST = os.path.join(HERE, "..", "..")
subprocess.run([sys.executable, os.path.join(ST, "scripts", "mix_audio.py"), os.path.join(HERE, "audio", "narration.wav"), os.path.join(HERE, "words.json"),
                os.path.join(ST, "public", "audio", "ogorek.wav"), "--sounds", os.path.join(HERE, "sounds.json"), "--sfx-dir", os.path.join(ST, "sfx")], check=True)
