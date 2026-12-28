"""Bande voix du Short « Et si tu connaissais la DERNIÈRE phrase que chacun te dira ? » (8 janvier). python 1_assembler.py sortie [voix.m4a dossier_prep]
La phrase de Théo (réplique 1) résonne : il ne la dit pas pour de vrai, c'est la phrase écrite en rouge qu'on entend."""
import json, subprocess, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path.insert(0, str(ICI.parents[1]))
import numpy as np
from voix_main import SR, assembler_script, lire
assembler_script(ICI.parents[3] / 'data/shorts-blender/derniere_1.json', sys.argv[1], ICI, sys.argv[2:4] or None, attente={0: .1, 1: .55, 2: .1, 3: .1, 4: .15, 5: .1, 6: .25, 7: 0, 8: .5, 9: .15, 10: .25, 11: .25, 12: .2, 13: .35, 14: .3, 15: .35, 16: .25}, garde=(6, 11, 13, 14, 15, 16), fin=.8, gains=json.loads(sys.argv[4]) if len(sys.argv) > 4 else {})
p = sys.argv[1] + '/voix.wav'; x = lire(p).copy(); l = json.load(open(ICI / 'minutage.json'))['lines'][1]; a, b = int((l['start'] - .02) * SR), int((l['end'] + .42) * SR); s = x[a:b].copy(); y = s * .92
for k, g in ((.085, .42), (.17, .30), (.265, .20), (.37, .12)): n = int(k * SR); y[n:] += g * s[:-n]
m = np.abs(s).max() / max(1e-6, np.abs(y).max()); x[a:b] = y * min(1.0, m * 1.05)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', p], input=x.astype(np.float32).tobytes(), check=True)
