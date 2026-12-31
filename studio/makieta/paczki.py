"""Podział klatek filmu na paczki dla maszyn GitHuba.
paczki.py plan      wypisuje numery paczek i nazwę projektu
paczki.py licz <n>  liczy paczkę n (klatki do /tmp/klatki)
Czyta render.txt: "projekt procent próbki [ujęcia...]"; bez ujęć liczy cały film."""
import json, os, re, subprocess, sys
TU = os.path.dirname(os.path.abspath(__file__)); ST = os.path.dirname(TU)
z = open(TU + '/render.txt').read().split(); proj, pct, spp, uj = z[0], z[1], z[2], z[3:]
assert all(re.fullmatch(r'[a-z0-9_-]+', q) for q in z)
N = 40 if not uj else min(20, 4 * len(uj))
if sys.argv[1] == 'plan':
    print('paczki=' + json.dumps(list(range(N)))); print('projekt=' + proj); sys.exit()
F = f'{ST}/projects/{proj}/film.py'
subprocess.run([sys.executable, F, 'info'], check=True)
U = json.load(open(f'/tmp/swiat3d/{proj}/uj.json')); U = U.get('uj', U) if isinstance(U, dict) else U
U = list(U.items()) if isinstance(U, dict) else [(q[0], q[1:]) for q in U]
kl = [(n, f) for n, (a, b) in U if not uj or n in uj for f in range(a, b)]
nr = int(sys.argv[2]); moje = kl[len(kl) * nr // N:len(kl) * (nr + 1) // N]
for n in dict.fromkeys(q[0] for q in moje):
    subprocess.run([sys.executable, F, n, '/tmp/klatki/%05d.jpg', pct, spp, 'f=' + ','.join(str(f) for m, f in moje if m == n)], check=True)
assert len([q for q in os.listdir('/tmp/klatki') if q.endswith('.jpg')]) == len(moje)
