# Écrit montage.json et inserts/*.json à partir de temps.py. À relancer si minutage.json change.
import json, os
from temps import D, FIN, ICI, PLANS
os.makedirs(ICI + '/inserts', exist_ok=True)
INS = {'i_etiquette': {'type': 'etiquette'}, 'i_bague': {'type': 'bague', 'manche': '#f0803a'}, 'i_recu': {'type': 'recu', 'manche': '#c8323a'}}
SECOUSSE = {'a4': [0, .3, 14], 'd2': [.05, .35, 16], 'e1': [0, .3, 12], 'j3': [.1, .3, 10]}
plans = []
for t, s, n in PLANS:
    p = {'src': 'rendus/' + s, 'de': t, 'duree': round(FIN[n] - t, 5)}
    if n in INS:
        json.dump(dict(INS[n], fps=24, duree=p['duree'], largeur=1080, hauteur=1920), open(f'{ICI}/inserts/{n}.json', 'w'))
        p.update(insert='rendus/inserts/' + n, flou=22)
    if n in SECOUSSE: p['secousse'] = SECOUSSE[n]
    plans.append(p)
json.dump({'fps': 24, 'taille': [1080, 1920], 'finition': {'halo': .05, 'sat': 1.05, 'contraste': .05, 'net': .4}, 'plans': plans}, open(ICI + '/montage.json', 'w'), indent=1)
print(len(plans), 'plans', D)
