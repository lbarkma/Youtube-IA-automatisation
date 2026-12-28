"""Voix de robot légère, sans crédit : on traite les répliques des robots dans la bande déjà payée, le héros et le narrateur ne changent pas.

    python voix_robot.py voix.m4a dossier_prep sortie.wav maman:1.0 puce:1.0 klaxon:1.3 inspecteur:1.5     (perso:dose)

Recette (on doit tout comprendre) : 65 % de voix d'origine, un peigne court (résonance de boîte en métal), une modulation en anneau à
55 Hz et un tout petit écho. Dose 1 = robot gentil ; 1,5 = robot officiel, plus froid.
"""
import json, subprocess, sys
import numpy as np
from voix_main import SR, lire


def robot(v, dose=1.0):
    n = len(v); t = np.arange(n) / SR; k = int(SR / 210); p = v.copy(); g = .55
    for i in range(k, n, k): m = min(k, n - i); p[i:i + m] += g * p[i - k:i - k + m]          # peigne : résonance métallique à 210 Hz
    a = v * np.sin(2 * np.pi * 55 * t); e = np.zeros(n); d = int(.017 * SR); e[d:] = v[:-d]
    r = .65 * v + dose * (.24 * p + .42 * a + .20 * e); return r * np.sqrt((v ** 2).mean() / ((r ** 2).mean() + 1e-12))


def traiter(voix, prep, sortie, doses):
    x = lire(voix); f = int(.012 * SR)
    for l in json.load(open(prep + '/minutage.json'))['lines']:
        if l['who'] not in doses: continue
        a, b = int(max(0, l['start'] - .03) * SR), int((l['end'] + .06) * SR); s = x[a:b]; r = robot(s, doses[l['who']]); w = np.ones(len(s)); w[:f] = np.linspace(0, 1, f); w[-f:] = np.linspace(1, 0, f); x[a:b] = s * (1 - w) + r * w
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', sortie], input=x.astype(np.float32).tobytes(), check=True)


if __name__ == '__main__': traiter(sys.argv[1], sys.argv[2], sys.argv[3], {k: float(v or 1) for k, _, v in (a.partition(':') for a in sys.argv[4:])})
