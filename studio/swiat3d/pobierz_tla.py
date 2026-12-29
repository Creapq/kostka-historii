"""Pobiera tła policzone na GitHubie (swiat3d-render.yml, etap=tla) do /tmp/swiat3d/<projekt>/pl.
usage: pobierz_tla.py <projekt>"""
import json
import os
import subprocess
import sys
import tarfile

REPO = "repos/creapq/kostka-historii"
proj = sys.argv[1]


def gh(*a):
    return subprocess.run(["gh", "api", *a], capture_output=True, check=True).stdout


wydania = [r for r in json.loads(gh(f"{REPO}/releases?per_page=100")) if r["draft"] and r["name"] == f"Tła: {proj}"]
if not wydania:
    sys.exit(f"nie ma teł dla {proj}: uruchom swiat3d-render.yml z etap=tla i poczekaj na koniec")
plik = next(a for a in wydania[0]["assets"] if a["name"] == "tla.tar")
cel = f"/tmp/swiat3d/{proj}/pl"
os.makedirs(cel, exist_ok=True)
tar = f"/tmp/swiat3d/{proj}/tla.tar"
with open(tar, "wb") as f:
    subprocess.run(["gh", "api", "-H", "Accept: application/octet-stream", f"{REPO}/releases/assets/{plik['id']}"], stdout=f, check=True)
with tarfile.open(tar) as t:
    t.extractall(cel, filter="data")
os.remove(tar)
print("tła:", " ".join(sorted(n[:-2] for n in os.listdir(cel) if n.endswith(".z"))))
