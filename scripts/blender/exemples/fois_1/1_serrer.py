"""Resserre les silences de la voix (règle Shorts : jamais plus de 0,18 s) et recale minutage + sous-titres dessus.

  python 1_serrer.py voix.m4a dossier_prep sortie     (dossier_prep = sortie de prep_short.py)
→ sortie/voix.wav, sortie/captions.json et minutage.json à côté de temps.py (lu par tous les autres scripts)
"""
import json, os, re, subprocess, sys
import numpy as np
from pathlib import Path
SR, RESTE, FIN = 48000, .15, .55   # silence laissé entre deux mots ; petite tenue finale (la vidéo boucle)
src, prep, out = sys.argv[1:4]; os.makedirs(out, exist_ok=True)
log = subprocess.run(['ffmpeg', '-hide_banner', '-i', src, '-af', 'silencedetect=-40dB:d=0.18', '-f', 'null', '-'], capture_output=True, text=True).stderr
a = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', log)]; b = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', log)]
v = np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', src, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32); d = len(v) / SR
coupes = [(x + RESTE * .6, y - RESTE * .4) for x, y in zip(a, b) if y < d - .3]   # on garde la fin naturelle du mot
def r(t):   # ancien temps → nouveau temps
    return round(t - sum(max(0, min(t, y) - x) for x, y in coupes if t > x), 3)
m, p, f = [], 0, int(.008 * SR)
for x, y in coupes + [(d, d)]:
    s = v[int(p * SR):int(x * SR)].copy(); s[:f] *= np.linspace(0, 1, f); s[-f:] *= np.linspace(1, 0, f); m.append(s); p = y
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', out + '/voix.wav'], input=np.concatenate(m).astype(np.float32).tobytes(), check=True)
M = json.load(open(prep + '/minutage.json')); C = json.load(open(prep + '/captions.json'))
# Mots recalés sur le son : le CI répartit les mots au prorata des lettres ; chaque pause entendue est rattachée à la ponctuation
# la plus proche (dans l'ordre), et les mots entre deux pauses suivent. Les mots sont redistribués par réplique d'après le texte.
nu = lambda x: re.sub(r'\W', '', x)
W = []
for c in C:   # sous-titres du CI → mots ; un signe seul (« ? ») reste collé au mot d'avant, les guillemets disparaissent
    toks = c['w'].split(); tot = sum(map(len, toks)); t = c['s']; c['ws'] = []
    for tk in toks:
        e = t + (c['e'] - c['s']) * len(tk) / tot
        if nu(tk): c['ws'].append({'word': tk, 'start': t, 'end': e}); W.append(c['ws'][-1])
        elif W: W[-1]['word'] += (' ' if tk in '!?:;' else '') + tk
        t = e
C = [c for c in C if c['ws']]; k = 0
for l in M['lines']:
    att = [nu(x) for x in l['text'].split() if nu(x)]; l['words'] = W[k:k + len(att)]; k += len(att)
    assert [nu(w['word']) for w in l['words']] == att, (l['text'], l['words'])
assert k == len(W)
log2 = subprocess.run(['ffmpeg', '-hide_banner', '-i', src, '-af', 'silencedetect=-38dB:d=0.12', '-f', 'null', '-'], capture_output=True, text=True).stderr
SIL = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', log2)]
def recale(l):
    ws = l['words']; J = [j for j in range(1, len(ws)) if re.search(r'[.!?…,:;»]$', ws[j - 1]['word']) and re.search(r'\w', ws[j]['word'])]; S = [s for s in SIL if l['start'] + .15 < s < l['end'] - .05]
    best = {(0, 0): (0, [])}
    for i in range(len(J) + 1):
        for q in range(len(S) + 1):
            c = [best[(i, q)]] if (i, q) in best and i + q == 0 else []
            if i: c.append((best[(i - 1, q)][0] + .30, best[(i - 1, q)][1]))      # ponctuation dite sans pause
            if q: c.append((best[(i, q - 1)][0] + .45, best[(i, q - 1)][1]))      # pause hors ponctuation
            if i and q: e = abs(ws[J[i - 1]]['start'] - S[q - 1]); c.append((best[(i - 1, q - 1)][0] + (e if e < .7 else 9), best[(i - 1, q - 1)][1] + [(J[i - 1], S[q - 1])]))
            best[(i, q)] = min(c, key=lambda z: z[0])
    A = [(ws[0]['start'], l['start'])] + [(ws[j]['start'], s) for j, s in best[(len(J), len(S))][1]] + [(ws[-1]['end'], l['end'])]
    X, Y = zip(*A); g = lambda t: float(np.interp(t, X, Y))
    for w in ws: w['start'], w['end'] = g(w['start']), g(w['end'])
for l in M['lines']: recale(l)
# sous-titres : mêmes groupes de mots que le CI, avec les nouveaux temps
C = [{'w': ' '.join(w['word'] for w in c['ws']), 's': c['ws'][0]['start'], 'e': c['ws'][-1]['end']} for c in C]
for l in M['lines']:
    l['start'], l['end'] = r(l['start']), r(l['end'])
    for w in l['words']: w['start'], w['end'] = r(w['start']), r(w['end'])
for c in C: c['s'], c['e'] = r(c['s']), r(c['e'])
M['duration'] = M['lines'][-1]['end'] + FIN
json.dump(M, open(Path(__file__).resolve().parent / 'minutage.json', 'w'), ensure_ascii=False, indent=1); json.dump(C, open(out + '/captions.json', 'w'), ensure_ascii=False)
print(f"{d:.1f} s → {M['duration']:.1f} s, {len(coupes)} silences resserrés")
