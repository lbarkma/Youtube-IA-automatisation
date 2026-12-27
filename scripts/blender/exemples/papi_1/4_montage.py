# Écrit montage.json à partir de temps.py. À relancer si minutage.json change.
import json
from temps import D, FIN, ICI, PLANS
plans = []
for t, s, n in PLANS:
    p = {'src': 'rendus/' + s, 'de': t, 'duree': round(FIN[n] - t, 5)}
    if n in ('d2', 'f1', 'j3'): p['secousse'] = [0, .25, 12]   # le chiffre tombe à trois, à deux ; il remonte à cent
    plans.append(p)
json.dump({'fps': 24, 'taille': [1080, 1920], 'finition': {'halo': .05, 'sat': 1.05, 'contraste': .05, 'net': .4}, 'plans': plans}, open(ICI + '/montage.json', 'w'), indent=1)
print(len(plans), 'plans', D)
