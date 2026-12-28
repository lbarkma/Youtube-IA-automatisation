# Écrit montage.json à partir de temps.py. À relancer si minutage.json change.
import json
from temps import D, FIN, ICI, PLANS
SECOUSSE = {'a0': [0, .3, 14], 't2': [0, .25, 12], 'b3': [0, .3, 14], 'c3': [.3, .55, 12], 'g3': [.2, .45, 14], 'i1': [.1, .4, 16], 'v1': [0, .25, 12]}
plans = []
for t, s, n in PLANS:
    p = {'src': 'rendus/' + s, 'de': t, 'duree': round(FIN[n] - t, 5)}
    if n in SECOUSSE: p['secousse'] = SECOUSSE[n]
    plans.append(p)
json.dump({'fps': 24, 'taille': [1080, 1920], 'finition': {'halo': .05, 'sat': 1.05, 'contraste': .05, 'net': .4}, 'plans': plans}, open(ICI + '/montage.json', 'w'), indent=1)
print(len(plans), 'plans', D)
