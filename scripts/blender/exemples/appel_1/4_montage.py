# Écrit montage.json et inserts/*.json (téléphones) à partir de temps.py. À relancer si minutage.json change.
import json, os
from temps import D, FIN, ICI, PLANS
os.makedirs(ICI + '/inserts', exist_ok=True)
REL = 'scripts/blender/exemples/appel_1'; EC = [215, 300, 865, 1456]; RECT = [EC[0] / 1080, EC[1] / 1920, EC[2] / 1080, EC[3] / 1920]
TEL = {'i_lea': {'appel': 'Léa', 'chrono': 0}, 'i_liste': {}, 'i_papa': {}, 'i_sonne': {'appel': 'Papa', 'etat': 'Ça sonne…'}, 'i_grand': {'manche': '#c8643a'}}
plans = []
for t, s, n in PLANS:
    p = {'src': 'rendus/' + s, 'de': t, 'duree': round(FIN[n] - t, 5)}
    if n in TEL:
        json.dump({'type': 'telephone', 'fps': 24, 'duree': p['duree'], 'manche': '#2f9e4a', 'largeur': 1080, 'hauteur': 1920, 'ecran': EC, **TEL[n]}, open(f'{ICI}/inserts/{n}.json', 'w'), ensure_ascii=False)
        p.update(insert='rendus/inserts/' + n, flou=22, ecran_rect=RECT); p.update(ecran='rendus/S', ecran_de=t) if n == 'i_lea' else p.update(ecran=f'{REL}/ecran_{n[2:]}', ecran_de=0)
    if n in ('a1', 'i_papa'): p['secousse'] = [0, .3, 14]
    plans.append(p)
json.dump({'fps': 24, 'taille': [1080, 1920], 'finition': {'halo': .05, 'sat': 1.05, 'contraste': .05, 'net': .4}, 'plans': plans}, open(ICI + '/montage.json', 'w'), indent=1)
print(len(plans), 'plans', D)
