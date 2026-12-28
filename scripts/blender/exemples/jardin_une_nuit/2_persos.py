# Persos (cartes dessinées) de « tout ce que tu plantes pousse en une nuit ». python 2_persos.py → /tmp/jardin/p.json
import json, os
from temps import T, D
os.makedirs('/tmp/jardin', exist_ok=True)
W = {'white': True, 'hairOnWhite': True}
def P(nom, jacket, hair, x, **k):
    d = {'nom': nom, 'o': dict({'jacket': jacket, 'pants': k.pop('pants', '#3a5088')}, **hair), 'x': x, 'opts': W, 'graine': k.pop('graine', 1)}; d.update(k); return d
hero = lambda nom, **k: P(nom, '#2f9a4a', {'hair': '#3a2416'}, {'strings': '#e8f4e8'}, **k)
garn = lambda nom, **k: P(nom, '#a85aa0', {'hair': '#d8d8de'}, {'bun': True, 'glasses': True, 'wrinkles': True, 'cardigan': True, 'lashes': True}, graine=5, **k)
pers = [
    hero('marche', marche=2.4, marche_t=[[0, T[1]]], tient=[None, 'arrosoir'], bras_d=[[0, 'gobelet']], expr=[[0, 'smile']]),
    hero('arrose', tient=[None, 'arrosoir_verse'], bras_d=[[0, 'gobelet'], [T[2] + 0.08, 'tend']], bras_g=[[0, 'repos'], [T[2] + 0.45, 'hanche']], expr=[[0, 'content'], [T[2] + 0.6, 'smile']]),
    hero('matin', tient=[None, 'cafe'], bras_d=[[0, 'gobelet'], [T[4] + 0.34, 'tend']], bras_g=[[0, 'repos'], [T[4] + 0.5, 'paume']], expr=[[0, 'tired'], [T[4] + 0.32, 'shock']], sourcils=[[T[4] + 0.3, T[5]]]),
    hero('dos', dos=True, bras_g=[[0, 'repos'], [T[5] + 0.45, 'gratte']], bras_d=[[0, 'repos']], expr=[[0, 'shock']]),
    garn('garnier', geste=[[0, 'repos'], [T[6] + 0.3, 'joues']], expr=[[0, 'content'], [T[6] + 0.25, 'shock']], sourcils=[[T[6] + 0.25, T[7]]]),
    hero('idee', tient=[None, 'argent'], bras_d=[[0, 'gobelet'], [T[7] + 0.15, 'poing']], bras_g=[[0, 'repos'], [T[7] + 0.5, 'index_haut']], expr=[[0, 'think'], [T[7] + 0.5, 'grin']], sourcils=[[T[7] + 0.45, T[7] + 0.7]]),
    hero('gagne', geste=[[0, 'repos'], [T[9] + 0.25, 'victoire'], [T[9] + 0.9, 'danse'], [T[10] + 0.3, 'victoire']], rythme=120, expr=[[0, 'shock'], [T[9] + 0.25, 'laugh']]),
]
json.dump({'fps': 24, 'duree': D, 'echelle': 2, 'marge': 330, 'persos': pers}, open('/tmp/jardin/p.json', 'w'))
