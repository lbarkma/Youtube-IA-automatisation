# Persos (cartes 2D façon TOI) : /tmp/app/p_{P,G,G2}.json — mêmes tenues que exemples/appel_1
import json, os
from temps import D, DEB as R, parle, w
os.makedirs('/tmp/app', exist_ok=True)
W = {'white': True, 'hairOnWhite': True}
def P(nom, jacket, hair, x, **k):
    d = {'nom': nom, 'o': dict({'jacket': jacket, 'pants': k.pop('pants', '#3a5088')}, **hair), 'x': x, 'opts': W, 'graine': k.pop('graine', len(nom) * 7 % 31 + 1), 'tient': [None, None]}; d.update(k); return d
hero = lambda **k: P('hero', '#2f9e4a', {'hair': '#3a2416'}, {'strings': '#eafff0'}, graine=1, **k)
pere = lambda **k: P('pere', '#c8643a', {'hair': '#7a7084'}, {'cardigan': True, 'mustache': '#7a7084', 'wrinkles': True}, graine=6, pants='#4a4468', **k)
def ecrire(n, persos, ech=2, marge=330): json.dump({'fps': 24, 'duree': D, 'echelle': ech, 'marge': marge, 'persos': persos}, open(f'/tmp/app/p_{n}.json', 'w'))
TEL, VIDE = [None, 'tel'], [None, None]
ecrire('P', [
  pere(mode='sit', parle=parle(2, 3, 4), tient_t=[[0, TEL], [R['m3'], [None, 'gateau']], [R['m5'], TEL]],
    geste=[[0, ['coeur', 'gobelet']], [R['k2'], ['joue', 'gobelet']], [R['k3'], ['menton', 'gobelet']], [R['m1'], ['repos', 'gobelet']], [R['m2'], ['paume', 'gobelet']], [R['m3'], ['repos', 'gobelet']], [R['m4'], ['coeur', 'gobelet']], [R['m5'], ['repos', 'gobelet']], [R['m6'], ['coeur', 'gobelet']]],
    expr=[[0, 'nervous'], [R['k2'], 'shock'], [R['k3'], 'triste'], [R['m1'], 'smile'], [R['m2'], 'nervous'], [R['m3'], 'smile'], [R['m4'], 'triste'], [R['m5'], 'triste'], [R['m6'], 'larme']]),
])
ecrire('G', [
  hero(parle=parle(5), tient_t=[[0, TEL]], geste=[[0, ['menton', 'telephone']], [R['k4'], ['menton', 'telephone']], [R['k5'], ['coeur', 'telephone']]], expr=[[0, 'think'], [R['k0'] + .45, 'shock'], [R['k4'], 'shock'], [R['k4'] + .5, 'triste'], [R['k5'], 'larme']]),
])
CAP = {'hat': 'cap', 'cap': '#1a3a8a'}
ecrire('G2', [
  P('x_agent', '#1f3f8a', CAP, {'topStyle': 'zip'}, geste=[[0, 'mains_hanches']], expr=[[0, 'smile']]),
  P('x_marche1', '#d0583a', {'hair': '#3a2416'}, {'topStyle': 'puffer'}, marche=1.6, tient=[None, 'valise'], bras_d=[[0, 'porte']], expr=[[0, 'neutral']]),
  P('x_couple1', '#e0b040', {'hair': '#a0522d'}, {}, tient=['valise', None], bras_g=[[0, 'porte']], bras_d=[[0, 'salut']], expr=[[0, 'grin']]),
  P('x_couple2', '#7a4ad0', {'hair': '#1a1410'}, {'hairStyle': 'bob', 'lashes': True}, geste=[[0, 'coeur']], expr=[[0, 'content']]),
], 1, 250)
