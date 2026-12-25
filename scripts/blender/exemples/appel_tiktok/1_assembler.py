"""Bande voix de la scène en plus « messages jamais envoyés » (TikTok, plus de 60 s). python 1_assembler.py sortie [voix.m4a dossier_prep]"""
import sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path.insert(0, str(ICI.parents[1]))
from voix_main import assembler_script
assembler_script(ICI.parents[3] / 'data/shorts-blender/appel_tiktok.json', sys.argv[1], ICI, sys.argv[2:4] or None, attente={0: .2, 1: .35, 2: .3, 3: .3, 4: .75}, garde=(1, 2, 3, 4), fin=.45)
if sys.argv[2:4]:   # deux pauses « Jour douze. | Tu manges » et « onze. | Tu me manques » mal rattachées aux mots : recalées sur les silences entendus
    import json
    from voix_main import pauses
    S = pauses(sys.argv[1] + '/voix.wav', -36, .1); fm, fc = ICI / 'minutage.json', Path(sys.argv[1]) / 'captions.json'; M, C = json.load(open(fm)), json.load(open(fc))
    for i in (2, 4):
        l = M['lines'][i]; W = l['words']; j = next(k for k, x in enumerate(W) if x['word'].startswith('Tu')); t = min((s for s in S if W[j]['start'] + .2 < s < l['end'] - .4), key=lambda s: abs(s - W[j]['start'])); vieux = W[j]['start']; fin = l['end']
        g = lambda x, a=l['start'], v=vieux, n=t, b=fin: a + (x - a) * (n - .33 - a) / (v - a) if x < v - .01 else n + (x - v) * (b - n) / (b - v)
        for c in C:
            if l['start'] - .01 <= c['s'] < l['end']: c['s'], c['e'] = round(g(c['s']), 3), round(g(c['e'] - .02), 3)
        for x in W: x['start'], x['end'] = round(g(x['start']), 3), round(g(x['end'] - .02), 3)
        print(i, [(x['word'], x['start']) for x in W])
    json.dump(M, open(fm, 'w'), ensure_ascii=False, indent=1); json.dump(C, open(fc, 'w'), ensure_ascii=False)
