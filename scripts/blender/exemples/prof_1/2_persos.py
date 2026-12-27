# Persos (cartes 2D façon TOI) : /tmp/prof/p_{A,B,C}.json
import json, os
from temps import D, DEB as R, E, FIN, T, parle, w
os.makedirs('/tmp/prof', exist_ok=True)
W = {'white': True, 'hairOnWhite': True}
def P(nom, jacket, hair, x, **k):
    d = {'nom': nom, 'o': dict({'jacket': jacket, 'pants': k.pop('pants', '#3a5088')}, **hair), 'x': x, 'opts': W, 'graine': k.pop('graine', len(nom) * 7 % 31 + 1), 'tient': [None, None]}; d.update(k); return d
hero = lambda nom='hero', **k: P(nom, '#2f9e4a', {'hair': '#3a2416'}, {'strings': '#eafff0'}, graine=1, **k)
prof = lambda nom='prof', **k: P(nom, '#4a6ab8', {'hair': '#bcbcc8'}, {'topStyle': 'shirt', 'glasses': True, 'mustache': '#bcbcc8', 'wrinkles': True}, graine=4, pants='#3a3a52', **k)
lea = lambda **k: P('lea', '#ff5a9a', {'hair': '#7a3c1c'}, {'longHair': True, 'lashes': True, 'barrette': '#ffd23a', 'strings': '#ffe6f0'}, graine=3, pants='#3a3a62', **k)
def ecrire(n, persos): json.dump({'fps': 24, 'duree': D, 'echelle': 2, 'marge': 330, 'persos': persos}, open(f'/tmp/prof/p_{n}.json', 'w'))
VIDE, BAS = [None, None], ['repos', 'repos']; T_ = lambda n: [None, n]; VERRE = ['repos', 'gobelet']
ecrire('A', [
  prof(parle=parle(6, 10, 13), tient_t=[[0, T_('gobelet_rouge')], [R['b3'], VIDE], [R['f3'], T_('gobelet_rouge')], [R['g2'], VIDE], [R['g3'], T_('dossier')], [R['h3'], VIDE], [R['n1'], VIDE], [R['n2'], T_('gobelet_rouge')], [R['v1'], T_('gobelet_rouge')]],
    geste=[[0, VERRE], [R['b3'], ['repos', 'coeur']], [R['f3'], VERRE], [R['g2'], ['repos', 'gratte']], [R['g3'], VERRE], [R['h3'], BAS], [R['i3'], ['repos', 'coeur']], [R['j1'], BAS], [R['k1'], 'hausse'], [R['l1'], BAS], [R['m1'], 'mains_bouche'], [R['n1'], ['repos', 'coeur']], [R['n2'], ['repos', 'gobelet']], [R['p1'], VERRE], [R['p2'], VERRE], [R['v1'], VERRE], [R['v2'], ['salut', 'gobelet']], [R['z'], VERRE]],
    expr=[[0, 'triste'], [R['a3'], 'triste'], [R['b3'], 'sad'], [R['f3'], 'triste'], [R['g1'], 'nervous'], [R['i3'], 'smile'], [R['k1'], 'laugh'], [R['m1'], 'shock'], [w(12, 'Deux') + .25, 'content'], [R['n1'], 'smile'], [R['p1'], 'triste'], [R['p2'], 'smile'], [R['v1'], 'content'], [R['z'], 'triste']]),
  hero(parle=parle(9, 11), tient_t=[[0, VIDE], [R['o3'], T_('tel')], [R['p1'], VIDE], [R['v1'], T_('gobelet_rouge')], [R['z'], VIDE]],
    geste=[[0, 'joues'], [R['f1'], ['repos', 'gratte']], [R['g2'], BAS], [R['h3'], 'cache_tete'], [R['i1'], ['repos', 'menton']], [R['j1'], ['hausse', 'hausse']], [R['j2'], ['repos', 'coeur']], [R['l1'], ['repos', 'coeur']], [R['n2'], BAS], [R['o3'], ['joue', 'gobelet']], [R['v1'], VERRE], [R['v2'], ['victoire', 'gobelet']]],
    expr=[[0, 'shock'], [R['f1'], 'nervous'], [R['g2'], 'nervous'], [R['h3'], 'shock'], [R['i1'], 'shock'], [R['j1'], 'pained'], [R['l1'], 'triste'], [R['l2'], 'smile'], [R['n2'], 'smile'], [R['o3'], 'scared'], [R['v1'], 'laugh']]),
])
figu = lambda nom, c, h, x, g: P(nom, c, {'hair': h}, x, graine=g, geste=[[0, ['repos', 'menton']], [R['d2'], 'mains_bouche']], expr=[[0, 'nervous'], [R['d2'], 'laugh']])
ecrire('B', [
  prof(parle=parle(2), geste=[[0, ['hanche', 'index_haut']], [R['c2'], ['hanche', 'poing']], [R['c3'], 'mains_hanches'], [R['e1'], 'mains_hanches'], [R['e2'], 'facepalm']], expr=[[0, 'angry'], [R['e2'], 'tired']]),
  hero(parle=parle(3), geste=[[0, ['repos', 'menton']], [R['d2'], ['repos', 'salut']]], expr=[[0, 'grin'], [R['d2'], 'laugh']]),
  figu('voisin', '#ffc21e', '#1f1a24', {'hairStyle': 'curly'}, 8), figu('voisine', '#8a5ad0', '#f0c050', {'longHair': True, 'lashes': True}, 12),
])
ecrire('C', [
  lea(parle=parle(14), tient_t=[[0, ['tel', 'fiches']], [R['v3'], T_('fiches')], [R['v4'], T_('fiches')]], geste=[[0, ['gobelet', 'gobelet']], [R['o2'], ['bras_haut', 'gobelet']], [R['v3'], VERRE], [R['v4'], ['victoire', 'gobelet']]], expr=[[0, 'scared'], [R['v3'], 'content'], [R['v4'], 'laugh']]),
  hero(geste=[[0, ['repos', 'index_haut']], [R['v4'], ['repos', 'pouce']]], expr=[[0, 'smile'], [R['v4'], 'laugh']]),
])
