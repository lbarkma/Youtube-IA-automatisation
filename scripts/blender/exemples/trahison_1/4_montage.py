# Écrit montage.json à partir de temps.py. À relancer si minutage.json change.
import json
from temps import D, FIN, ICI, PLANS
SECOUSSE = {'a1': [0, .3, 14], 'b3': [0, .25, 12], 'c3': [0, .3, 14], 'd2': [0, .3, 12], 'f2': [.1, .45, 14], 'k3': [0, .35, 12]}
plans = []
for t, s, n in PLANS:
    p = {'src': 'rendus/' + s, 'de': t, 'duree': round(FIN[n] - t, 5)}
    if n in SECOUSSE: p['secousse'] = SECOUSSE[n]
    plans.append(p)
json.dump({'fps': 24, 'taille': [1080, 1920], 'finition': {'halo': .05, 'sat': 1.05, 'contraste': .05, 'net': .4}, 'plans': plans}, open(ICI + '/montage.json', 'w'), indent=1)
print(len(plans), 'plans', D)
