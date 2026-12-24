# Écrit montage.json à partir de temps.py. À relancer si minutage.json change.
import json, os
from temps import D, FIN, ICI, PLANS
SECOUSSE = {'h2': [0, .3, 14], 'k5': [0, .3, 12], 'u2': [.1, .4, 12], 'b3': [.05, .4, 12]}
EC = [215, 300, 865, 1456]; os.makedirs(ICI + '/inserts', exist_ok=True)
plans = []
for t, s, n in PLANS:
    p = {'src': 'rendus/' + s, 'de': t, 'duree': round(FIN[n] - t, 5)}
    if n in SECOUSSE: p['secousse'] = SECOUSSE[n]
    if n == 'i_msg':   # « désolé » : le téléphone de « toi »
        json.dump({'type': 'telephone', 'fps': 24, 'duree': p['duree'], 'manche': '#2f9a5a', 'largeur': 1080, 'hauteur': 1920, 'ecran': EC}, open(ICI + '/inserts/i_msg.json', 'w'))
        p.update(insert='rendus/inserts/i_msg', flou=22, ecran_rect=[EC[0] / 1080, EC[1] / 1920, EC[2] / 1080, EC[3] / 1920], ecran='scripts/blender/exemples/age_mental_1/ecran_msg', ecran_de=0)
    plans.append(p)
json.dump({'fps': 24, 'taille': [1080, 1920], 'finition': {'halo': .05, 'sat': 1.05, 'contraste': .05, 'net': .4}, 'plans': plans}, open(ICI + '/montage.json', 'w'), indent=1)
print(len(plans), 'plans', D)
