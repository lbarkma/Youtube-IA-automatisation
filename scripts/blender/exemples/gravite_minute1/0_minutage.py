# Minutage ESTIMÉ des répliques de la 1re minute (pas encore de voix : 3,4 mots/s + respiration).
# Quand la voix sera faite (après le 26/12), on remplace ce fichier par le minutage réel : les plans de 3_scene.py sont
# écrits par rapport au début de chaque réplique (T[i] + décalage), donc tout se recale tout seul.
import json, os, re
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))
s = json.load(open(os.path.join(REPO, 'data/longues/gravite_minuit_v1.json')))
FORCE = {"Trois. Deux. Un.": 2.4}
lignes, t = [], 0.4
for k, sc in enumerate(s['scenes'][:3]):
    for l in sc['lines']:
        n = len(re.findall(r"\w+", l['text']))
        d = FORCE.get(l['text'], max(0.9, n / 3.4))
        lignes.append({'scene': k, 'qui': l['who'], 'texte': l['text'], 't0': round(t, 2), 't1': round(t + d, 2)})
        t += d + (0.35 if l['who'] == 'narr' else 0.3)
    t += 0.3
json.dump({'duree': round(t, 2), 'lignes': lignes}, open('minutage.json', 'w'), ensure_ascii=False, indent=1)
for i, l in enumerate(lignes):
    print(i, l['t0'], l['t1'], l['qui'], l['texte'][:60])
print('durée', round(t, 2))
