# Persos (cartes 2D façon TOI) : /tmp/mam/p_{K,J,D,C}.json
import json, os
from temps import D, DEB as R, E, FIN, T, parle, w
os.makedirs('/tmp/mam', exist_ok=True)
W = {'white': True, 'hairOnWhite': True}
def P(nom, jacket, hair, x, **k):
    d = {'nom': nom, 'o': dict({'jacket': jacket, 'pants': k.pop('pants', '#3a5088')}, **hair), 'x': x, 'opts': W, 'graine': k.pop('graine', len(nom) * 7 % 31 + 1), 'tient': [None, None]}; d.update(k); return d
hero = lambda nom='hero', **k: P(nom, '#2f9e4a', {'hair': '#3a2416'}, {'strings': '#eafff0'}, graine=1, **k)
mere = lambda nom='mere', **k: P(nom, '#f0803a', {'hair': '#4a2c1a'}, {'longHair': True, 'lashes': True, 'cardigan': True}, graine=8, pants='#4a4468', **k)
lea = lambda **k: P('lea', '#ff5a9a', {'hair': '#7a3c1c'}, {'longHair': True, 'lashes': True, 'barrette': '#ffd23a', 'strings': '#ffe6f0'}, graine=3, pants='#3a3a62', **k)
def ecrire(n, persos): json.dump({'fps': 24, 'duree': D, 'echelle': 2, 'marge': 330, 'persos': persos}, open(f'/tmp/mam/p_{n}.json', 'w'))
VIDE, BAS = [None, None], ['repos', 'repos']; T_ = lambda n: [None, n]
JOUE = [[.36, .20, .50, -.09], [.30, .52, -.16, .52]]   # guitare en bandoulière : une main sur le manche, l'autre gratte la rosace
DONNE = [BAS[0], [.34, .30, .62, .16]]
BERCE = [[.14, .46, -.30, .44], [.20, .46, -.20, .30]]
ecrire('K', [
  mere(parle=parle(4, 6, 12, 14), tient_t=[[0, VIDE], [R['g1'], T_('liasse50')], [R['g2'] + .22, VIDE], [R['l2'], T_('guitare')], [R['z'], VIDE]],
    geste=[[0, ['repos', 'coeur']], [R['d1'], ['repos', 'menton']], [R['e1'], ['hausse', 'hausse']], [R['e2'], ['repos', 'salut']], [R['e3'], ['coeur', 'salut']], [R['f4'], BAS], [R['g1'], DONNE], [R['h2'], ['repos', 'coeur']], [R['i2'], ['frotte', 'frotte']], [R['i3'], ['gratte', 'repos']],
           [R['k3'], ['repos', 'coeur']], [R['k5'], ['coeur', 'tend']], [R['l1'], 'joues'], [R['l2'], JOUE], [R['z'], ['repos', 'coeur']]],
    expr=[[0, 'triste'], [R['a4'], 'smile'], [R['d1'], 'triste'], [R['e1'], 'laugh'], [R['e3'], 'smile'], [R['e4'], 'smile'], [R['f4'], 'smile'], [R['g1'], 'content'], [R['h2'], 'triste'], [R['i2'], 'nervous'], [R['k3'], 'smile'], [R['l1'], 'shock'], [R['l2'], 'grin'], [R['m1'], 'nervous'], [R['m2'], 'nervous'], [R['o1'], 'smile'], [R['o2'], 'triste'], [R['q1'], 'triste'], [R['q2'] + .5, 'smile'], [R['z'], 'triste']]),
  hero(parle=parle(5, 8, 11), tient_t=[[0, VIDE], [R['g2'] + .22, T_('liasse50')], [R['j1'], VIDE], [R['k1'], T_('affiche')], [R['l1'], T_('guitare')], [R['l2'], VIDE], [R['n3'], T_('tel')], [R['o1'], VIDE]],
    geste=[[0, 'joues'], [R['d1'], BAS], [R['e2'], ['menton', 'repos']], [R['f1'], ['repos', 'gratte']], [R['f4'], 'supplie'], [R['f5'], ['coeur', 'paume']], [R['g2'], ['repos', 'tend']], [R['g2'] + .26, ['victoire', 'gobelet']], [R['i1'], ['joue', 'gobelet']], [R['i2'], ['hausse', 'gobelet']], [R['j1'], ['repos', 'tend']], [R['k1'], ['coeur', 'lit']], [R['k5'], ['repos', 'gobelet']],
           [R['l1'], ['victoire', [.24, .50, .34, .78]]], [R['l2'], ['victoire', 'poing']], [R['m2'], 'cache_tete'], [R['n3'], ['joue', 'gobelet']], [R['o1'], ['repos', 'coeur']], [R['q1'], ['repos', 'gratte']]],
    expr=[[0, 'shock'], [R['e2'], 'think'], [R['f1'], 'nervous'], [R['f4'], 'nervous'], [R['f5'], 'grin'], [R['g2'], 'laugh'], [R['i1'], 'shock'], [R['j1'], 'nervous'], [R['k1'], 'triste'], [R['k5'], 'triste'], [R['l1'], 'laugh'], [R['m2'], 'shock'], [R['n3'], 'scared'], [R['o1'], 'triste'], [R['q1'], 'nervous']]),
])
ecrire('J', [
  mere('jeune', tient_t=[[0, T_('bebe')], [R['c1'], VIDE]], geste=[[0, BERCE], [R['c1'], ['repos', 'tend']], [R['c2'], ['coeur', 'repos']]], expr=[[0, 'content'], [R['b2'], 'triste'], [R['b4'], 'triste'], [R['b4'] + .30, 'content'], [R['c1'], 'laugh'], [R['c2'], 'triste']]),
  hero('petit', geste=[[0, ['tend', 'tend']]], expr=[[0, 'laugh']]),
])
DANSE = lambda a, b, pas=.46: [[a + i * pas, [('danse_a', 'danse_b'), ('danse_b', 'danse_a')][i % 2]] for i in range(int((b - a) / pas))]
L2 = lambda q: [[t, list(g)] for t, g in q]
ecrire('D', [
  lea(parle=parle(13), tient_t=[[0, VIDE], [R['n1'], T_('tel')], [R['v2'], VIDE]], geste=[[0, ['danse_a', 'danse_b']], *L2(DANSE(R['f2'], R['f4'])), [R['n1'], ['hausse', 'telephone']], [R['n2'], ['joue', 'gobelet']], *L2(DANSE(R['v2'], R['z']))], expr=[[0, 'laugh'], [R['n1'], 'scared'], [R['n2'], 'triste'], [R['v2'], 'laugh']]),
  hero(geste=[[0, ['danse_b', 'danse_a']], *L2(DANSE(R['f2'] + .23, R['f4'])), *L2(DANSE(R['v2'] + .23, R['z']))], expr=[[0, 'laugh'], [R['v2'], 'grin']]),
])
ecrire('C', [
  mere(tient_t=[[0, T_('guitare')]], parle=[[R['v1'] + .15, R['v2']]], geste=[[0, JOUE]], expr=[[0, 'content']]),
  hero(geste=[[0, ['victoire', 'poing']], [w(16, 'chanter') - .1, 'victoire']], expr=[[0, 'laugh']]),
])
