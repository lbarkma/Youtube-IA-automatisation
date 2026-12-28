# Persos (cartes 2D façon TOI) : /tmp/mil/p_B.json (square) et p_K.json (cuisine)
import json, os
from temps import D, DEB as R, E, FIN, T, parle, w
os.makedirs('/tmp/mil', exist_ok=True)
W = {'white': True, 'hairOnWhite': True}
def P(nom, jacket, hair, x, **k):
    d = {'nom': nom, 'o': dict({'jacket': jacket, 'pants': k.pop('pants', '#3a5088')}, **hair), 'x': x, 'opts': W, 'graine': k.pop('graine', len(nom) * 7 % 31 + 1), 'tient': [None, None]}; d.update(k); return d
hero = lambda nom='hero', **k: P(nom, '#2f9e4a', {'hair': '#3a2416'}, {'strings': '#eafff0'}, graine=1, **k)
theo = lambda nom='theo', **k: P(nom, '#7a3fb8', {'hair': '#d8a03a'}, {'strings': '#efe0ff'}, graine=17, pants='#2f3a5a', **k)
homme = lambda **k: P('homme', '#2a2a38', {'hair': '#1e1e24'}, {'topStyle': 'shirt', 'tie': '#e8203a'}, graine=11, pants='#1e1e28', **k)
maman = lambda **k: P('maman', '#e08a3a', {'hair': '#5a3a26'}, {'longHair': True, 'lashes': True, 'cardigan': True}, graine=4, pants='#3a4a6a', **k)
def ecrire(n, persos): json.dump({'fps': 24, 'duree': D, 'echelle': 2, 'marge': 330, 'persos': persos}, open(f'/tmp/mil/p_{n}.json', 'w'))
VIDE, BAS = [None, None], ['repos', 'repos']; TIENT = [[.30, .48, .30, .62], [.30, .48, .30, .62]]
ecrire('B', [
  hero(parle=parle(2, 7, 9), tient_t=[[0, VIDE], [R['v1'], [None, 'enveloppe_dino']], [R['v3'], VIDE]], geste=[[0, 'joues'], [R['b3'], 'mains_bouche'], [R['c1'], ['repos', 'paume']], [R['c2'], ['hanche', 'pouce']], [R['c3'], ['repos', 'montre']], [R['g1'], ['repos', 'bras_haut']], [R['g2'], ['hausse', 'hausse']], [R['h1'], ['poing', 'montre']], [R['h2'], BAS], [R['i1'], BAS], [R['j1'], ['croise_a', 'croise_b']], [R['m1'], BAS], [R['m2'], 'mains_bouche'], [R['o1'], ['repos', 'coeur']], [R['v1'], ['tend', 'tend']], [R['v3'], ['croise_a', 'croise_b']]],
    expr=[[0, 'shock'], [R['c1'], 'laugh'], [R['c2'], 'grin'], [R['g1'], 'smile'], [R['g2'], 'nervous'], [R['h1'], 'angry'], [R['i1'], 'shock'], [R['j1'], 'angry'], [R['m1'], 'nervous'], [R['m2'], 'shock'], [R['o1'], 'larme'], [R['v1'], 'larme'], [R['v3'], 'triste'], [R['v4'], 'larme']]),
  hero('hassis', mode='sit', parle=[[R['f1'], R['f2']]], geste=[[0, ['paume', 'salut']], [R['f2'], ['repos', 'paume']], [R['f3'], BAS], [R['g3'], ['repos', 'joue']]], expr=[[0, 'laugh'], [R['f2'], 'smile'], [R['f3'], 'nervous'], [R['g3'], 'triste']]),
  theo(geste=[[0, 'coucou'], [R['a2'], ['repos', 'bras_haut']], [R['b1'], ['repos', 'salut']], [R['c2'], ['repos', 'gratte']], [R['g1'], BAS], [R['h1'], ['hausse', 'repos']], [R['i1'], ['repos', 'frotte']], [R['j1'], BAS]], marche=1.3, marche_t=[[R['g1'], R['g3']]],
    expr=[[0, 'grin'], [R['a2'], 'laugh'], [R['c2'], 'nervous'], [R['g1'], 'triste'], [R['h1'], 'nervous'], [R['i1'], 'triste'], [R['i2'], 'larme'], [R['j1'], 'larme']]),
  theo('tassis', mode='sit', geste=[[0, ['repos', 'paume']], [R['f2'], 'joues'], [R['f3'], ['repos', 'coeur']], [R['n1'], BAS], [R['n2'], 'mains_bouche'], [R['o2'], ['repos', 'joue']], [R['v1'], ['repos', 'coeur']], [R['v3'], ['repos', 'frotte']]], expr=[[0, 'smile'], [R['f2'], 'shock'], [R['f3'], 'triste'], [R['n1'], 'triste'], [R['n2'], 'larme'], [R['o2'], 'triste'], [R['v1'], 'larme'], [R['v3'], 'larme']]),
  homme(parle=parle(1, 12), tient_t=[[0, VIDE], [R['m1'], [None, 'cle']]], geste=[[0, TIENT], [R['b1'], TIENT], [R['b2'], ['croise_a', 'croise_b']], [R['b3'], TIENT], [R['c3'], 'hausse'], [R['m1'], ['repos', 'gobelet']], [R['m2'], ['repos', 'salut']], [R['m3'], ['repos', 'salut']]], expr=[[0, 'malin'], [R['b2'], 'neutral'], [R['b3'], 'malin'], [R['c1'], 'neutral'], [R['c3'], 'nervous'], [R['m1'], 'neutral'], [R['m3'], 'malin']])])
ecrire('K', [
  maman(parle=parle(4, 10), tient_t=[[0, [None, 'assiettes']], [R['d2'], VIDE], [R['k1'], [None, 'enveloppe_dino']]], geste=[[0, ['tend', 'tend']], [R['d2'], ['repos', 'frotte']], [R['e1'], 'hausse'], [R['k1'], ['victoire', 'bras_haut']], [R['l1'], ['repos', [.34, .30, .10, .10]]]], expr=[[0, 'triste'], [R['e1'], 'grin'], [R['e2'], 'triste'], [R['k1'], 'laugh'], [R['l1'], 'content']]),
  hero(geste=[[0, BAS], [R['e2'], ['repos', 'coeur']], [R['k1'], 'joues'], [R['l3'], 'mains_bouche']], expr=[[0, 'nervous'], [R['e2'], 'triste'], [R['k1'], 'shock'], [R['l3'], 'larme']])])
