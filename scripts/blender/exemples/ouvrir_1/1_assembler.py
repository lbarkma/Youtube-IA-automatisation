"""Bande voix du Short « Et si ton PÈRE t'appelait pour te dire de ne PAS lui ouvrir ? » (9 janvier). python 1_assembler.py sortie [voix.m4a dossier_prep]
Les deux pères ont la même voix : celle du téléphone passe par un filtre (bande étroite, un peu saturée), l'autre est nue."""
import json, subprocess, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path.insert(0, str(ICI.parents[1]))
import numpy as np
from voix_main import SR, assembler_script, lire
assembler_script(ICI.parents[3] / 'data/shorts-blender/ouvrir_1.json', sys.argv[1], ICI, sys.argv[2:4] or None, attente={0: .12, 1: .62, 2: .1, 3: .2, 4: .12, 5: .95, 6: .2, 7: .25, 8: .4, 9: .12, 10: .25, 11: .15, 12: .5, 13: .3, 14: .12, 15: .7, 16: .25}, garde=(3, 9, 13, 16, 17), fin=.8, gains=json.loads(sys.argv[4]) if len(sys.argv) > 4 else {})
p = sys.argv[1] + '/voix.wav'; x = lire(p).copy(); M = json.load(open(ICI / 'minutage.json'))['lines']; haut = np.abs(x).max()
for i, l in enumerate(json.load(open(ICI.parents[3] / 'data/shorts-blender/ouvrir_1.json'))['scenes'][0]['lines']):
    if l['who'] != 'tel': continue
    a, b = max(0, int((M[i]['start'] - .04) * SR)), int((M[i]['end'] + .08) * SR); s = x[a:b]; r0 = np.sqrt((s ** 2).mean())
    F = np.fft.rfft(s, len(s) + SR); f = np.fft.rfftfreq(len(s) + SR, 1 / SR); F *= 1 / (1 + (330 / np.maximum(f, 1)) ** 6) ** .5 / (1 + (f / 3300) ** 8) ** .5; F *= 1 + 1.1 * np.exp(-((f - 1700) / 700) ** 2)
    y = np.fft.irfft(F)[:len(s)]; y = np.tanh(y / (np.abs(y).max() + 1e-9) * 2.2); y *= r0 / np.sqrt((y ** 2).mean()); y *= min(1, .95 * haut / np.abs(y).max()); n = int(.01 * SR); y[:n] *= np.linspace(0, 1, n); y[-n:] *= np.linspace(1, 0, n); x[a:b] = y
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', p], input=x.astype(np.float32).tobytes(), check=True)
