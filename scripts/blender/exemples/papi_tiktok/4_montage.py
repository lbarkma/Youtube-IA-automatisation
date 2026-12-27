# Écrit montage.json à partir de temps.py : les plans rendus seulement, bout à bout. Les pages d'album (décor I) sont ajoutées à leur place par 5_final.py.
import json
from temps import D, FIN, ICI, PLANS
SEC = {'f5': 14, 'h2': 16, 'i2': 22, 'k4': 14}   # dix ; « Non ! » ; la porte qui claque ; plus qu'un
plans = []
for t, s, n in PLANS:
    if s == 'I': continue
    p = {'src': 'rendus/' + s, 'de': t, 'duree': round(FIN[n] - t, 5)}
    if n in SEC: p['secousse'] = [0, .28, SEC[n]]
    plans.append(p)
json.dump({'fps': 24, 'taille': [1080, 1920], 'finition': {'halo': .05, 'sat': 1.05, 'contraste': .05, 'net': .4}, 'plans': plans}, open(ICI + '/montage.json', 'w'), indent=1)
print(len(plans), 'plans', round(sum(p['duree'] for p in plans), 2), 's sur', D)
