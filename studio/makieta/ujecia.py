"""Granice ujęć z final.json do /tmp/swiat3d/<projekt>/uj.json (bez Blendera). usage: ujecia.py <projekt>"""
import json, os, sys
p = sys.argv[1]; S = json.load(open(f'{os.path.dirname(os.path.dirname(os.path.abspath(__file__)))}/projects/{p}/final.json'))['shots']
u, a = {}, 0
for s in S['shots']: u[s['id']] = [a, a + s['frames']]; a += s['frames']
json.dump({'fps': S['fps'], 'N': a, 'uj': u}, open(f'/tmp/swiat3d/{p}/uj.json', 'w'))
