# Écrit montage.json et inserts/*.json (ton téléphone) à partir de temps.py. À relancer si minutage.json change.
import json, os
from temps import D, DEB as R, FIN, ICI, PLANS, T
os.makedirs(ICI + '/inserts', exist_ok=True); REL = 'scripts/blender/exemples/ouvrir_1/ecran_papa'
PETIT, GRAND = [300, 1010, 780, 1864], [215, 230, 865, 1386]   # petit : la porte reste nette au-dessus
TEL = {'i_a': (PETIT, 0, {'etat': 'Appel…'}), 'i_b': (GRAND, 22, {'chrono': 4}), 'i_d': (GRAND, 22, {'chrono': 9}), 'i_c': (GRAND, 22, {'chrono': 21}), 'i_m': (GRAND, 22, {'chrono': 31})}
plans = []
for t, s, n in PLANS:
    p = {'src': 'rendus/' + s, 'de': t, 'duree': round(FIN[n] - t, 5)}
    if n in TEL:
        ec, fl, k = TEL[n]; json.dump({'type': 'telephone', 'fps': 24, 'duree': p['duree'], 'manche': '#2f9e4a', 'largeur': 1080, 'hauteur': 1920, 'ecran': ec, 'appel': ' ', **k}, open(f'{ICI}/inserts/{n}.json', 'w'), ensure_ascii=False)
        p.update(insert='rendus/inserts/' + n, flou=fl, ecran_rect=[ec[0] / 1080, ec[1] / 1920, ec[2] / 1080, ec[3] / 1920], ecran=REL, ecran_de=0)
    if n in ('i_a', 'a3', 'c1', 'f3', 'p1', 'p2'): p['secousse'] = [0, .3 if n == 'i_a' else .25, 12]
    plans.append(p)
json.dump({'fps': 24, 'taille': [1080, 1920], 'finition': {'halo': .05, 'sat': 1.05, 'contraste': .05, 'net': .4}, 'plans': plans}, open(ICI + '/montage.json', 'w'), indent=1)
print(len(plans), 'plans', D)
