# Écrit montage.json et inserts/*.json (ton téléphone) à partir de temps.py. À relancer si minutage.json change.
import json, os
from temps import D, DEB as R, FIN, ICI, PLANS, T
ICI = str(ICI); os.makedirs(ICI + '/inserts', exist_ok=True); REL = 'scripts/blender/exemples/mots_1/ecran_'; EC = [215, 230, 865, 1386]
TEL = {'i_m': ('msg', {}), 'i_p': ('papa', {'appel': ' ', 'etat': 'Appel…'})}
plans = []
for t, s, n in PLANS:
    p = {'src': 'rendus/' + s, 'de': t, 'duree': round(FIN[n] - t, 5)}
    if n in TEL:
        ec, k = TEL[n]; json.dump({'type': 'telephone', 'fps': 24, 'duree': p['duree'], 'manche': '#2f9e4a', 'largeur': 1080, 'hauteur': 1920, 'ecran': EC, **k}, open(f'{ICI}/inserts/{n}.json', 'w'), ensure_ascii=False)
        p.update(insert='rendus/inserts/' + n, flou=22, ecran_rect=[EC[0] / 1080, EC[1] / 1920, EC[2] / 1080, EC[3] / 1920], ecran=REL + ec, ecran_de=0)
    if n in ('e3', 'j1', 'i_p'): p['secousse'] = [0, .25, 12]
    plans.append(p)
json.dump({'fps': 24, 'taille': [1080, 1920], 'finition': {'halo': .05, 'sat': 1.05, 'contraste': .05, 'net': .4}, 'plans': plans}, open(ICI + '/montage.json', 'w'), indent=1)
print(len(plans), 'plans', D)
