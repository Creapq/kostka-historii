"""Miks filmu „sylwester78”: lektor + utwór sylwester78_a (ElevenLabs Music, audio/muzyka) od klatki 0, 13 dB pod głosem, + dźwięki z sounds.json.
usage: python3 projects/sylwester78/dzwiek.py  (z folderu studio, po build-video.ts)  -> public/audio/sylwester78.wav"""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ST = os.path.join(HERE, "..", "..")
subprocess.run([sys.executable, os.path.join(ST, "scripts", "mix_audio.py"), os.path.join(HERE, "audio", "narration.wav"), os.path.join(HERE, "words.json"),
                os.path.join(ST, "public", "audio", "sylwester78.wav"), "--music", os.path.join(HERE, "audio", "muzyka", "sylwester78_a.mp3"),
                "--sounds", os.path.join(HERE, "sounds.json"), "--sfx-dir", os.path.join(ST, "sfx")], check=True)
