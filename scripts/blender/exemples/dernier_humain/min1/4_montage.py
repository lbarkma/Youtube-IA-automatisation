# Écrit montage.json et ../../../../../.github/blender_scene.json (images à rendre par décor) à partir de temps.py.
import json
from temps import D, FIN, ICI, PLANS, T
SECOUSSE = {'i1': [0, .35, 16], 'f2': [.15, .45, 6], 't1': [.26, .3, 10]}
plans, rendus = [], {}
for t, s, n in PLANS:
    p = {'src': 'rendus/' + s, 'de': round(t, 5), 'duree': round(FIN[n] - t, 5)}
    if n in SECOUSSE: p['secousse'] = SECOUSSE[n]
    plans.append(p)
    a, b = int(t * 24 + 1e-6) + 1, int((FIN[n] - 1e-4) * 24) + 1   # mêmes arrondis que montage_toi
    v = rendus.setdefault(s, [])
    if v and a <= v[-1][1] + 1: v[-1][1] = max(b, v[-1][1])
    else: v.append([a, b])
hab = [{'type': 'cartouche', 't0': round(T[9] + .05, 2), 't1': round(T[9] + 1.75, 2), 'texte': '4 jours plus tôt'}]
json.dump({'fps': 24, 'taille': [1920, 1080], 'finition': {'halo': .05, 'sat': 1.08, 'contraste': .12, 'net': .4}, 'plans': plans, 'habillage': hab},
          open(ICI + '/montage.json', 'w'), ensure_ascii=False, indent=1)
print(json.dumps({'name': 'dernier_humain_min1_images', 'dossier': 'scripts/blender/exemples/dernier_humain/min1', 'prep': ['python 2_persos.py'], 'rendus': rendus, 'chunks': 20, 'montage': 'montage.json'}))
