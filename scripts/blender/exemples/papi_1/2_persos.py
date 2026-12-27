# Persos (cartes 2D façon TOI) : /tmp/pap/p_{S,P,G}.json
import json, os
from temps import D, DEB as R, E, FIN, T, parle, w
os.makedirs('/tmp/pap', exist_ok=True)
W = {'white': True, 'hairOnWhite': True}
def P(nom, jacket, hair, x, **k):
    d = {'nom': nom, 'o': dict({'jacket': jacket, 'pants': k.pop('pants', '#3a5088')}, **hair), 'x': x, 'opts': W, 'graine': k.pop('graine', len(nom) * 7 % 31 + 1), 'tient': [None, None]}; d.update(k); return d
hero = lambda nom='hero', **k: P(nom, '#2f9e4a', {'hair': '#3a2416'}, {'strings': '#eafff0'}, graine=1, **k)
papi = lambda **k: P('papi', '#5a7ac8', {'hair': '#d8d8e0'}, {'mustache': '#d8d8e0', 'glasses': True, 'wrinkles': True, 'cardigan': True, 'hairStyle': 'papi'}, pants='#6a5a4a', graine=8, **k)
lea = lambda **k: P('lea', '#ff5a9a', {'hair': '#7a3c1c'}, {'longHair': True, 'lashes': True, 'barrette': '#ffd23a', 'strings': '#ffe6f0'}, graine=3, pants='#3a3a62', **k)
def ecrire(n, persos): json.dump({'fps': 24, 'duree': D, 'echelle': 2, 'marge': 330, 'persos': persos}, open(f'/tmp/pap/p_{n}.json', 'w'))
TEL, VIDE, ALBUM, PLACE = [None, 'tel'], [None, None], [None, 'album'], [None, 'place']
BAS = ['repos', 'repos']; LIT = ['lit', 'gobelet']   # l'album ouvert devant lui
MONTRE = ['bras_haut', 'tend']                        # il brandit l'album
ecrire('S', [
  papi(mode='sit', parle=parle(2, 5, 9, 12), tient_t=[[0, VIDE], [R['b1'], ALBUM], [R['d1'], VIDE], [R['h1'], ALBUM], [R['z'], VIDE]],
    geste=[[0, ['repos', 'menton']], [R['a3'], ['repos', 'gratte']], [R['b1'], ['victoire', 'gobelet']], [R['c1'], MONTRE], [R['c2'], ['coeur', 'gobelet']], [R['c4'], LIT], [R['d1'], ['repos', 'gratte']], [R['e1'], ['salut', 'repos']], [R['e2'], ['paume', 'repos']], [R['f1'], ['repos', 'gratte']],
           [R['h1'], LIT], [R['i1'], ['victoire', 'gobelet']], [R['j1'], ['bras_haut', 'gobelet']], [R['j3'], ['victoire', 'gobelet']], [R['k2'], LIT], [R['l1'], ['coeur', 'gobelet']], [R['l2'], ['tend', 'gobelet']], [R['v1'], ['victoire', 'gobelet']], [R['z'], ['repos', 'menton']]],
    expr=[[0, 'triste'], [R['b1'], 'laugh'], [R['c1'], 'grin'], [R['c4'], 'triste'], [R['d1'], 'triste'], [R['e1'], 'smile'], [R['f1'], 'triste'], [R['h1'], 'smile'], [R['h2'], 'content'], [R['i1'], 'laugh'], [R['j3'], 'grin'], [R['k3'], 'triste'], [R['k4'], 'content'], [R['l1'], 'smile'], [R['v1'], 'laugh'], [R['z'], 'triste']]),
  hero(parle=parle(3, 7), tient_t=[[0, VIDE], [R['b1'], TEL], [R['d1'], VIDE]], geste=[[0, 'joues'], [R['b1'], ['repos', 'lit']], [R['c3'], ['paume', 'lit']], [R['e1'], ['salut', 'repos']], [R['e2'], BAS], [R['e3'], 'joues'], [R['g1'], ['coeur', 'repos']]],
    expr=[[0, 'shock'], [R['b1'], 'neutral'], [R['c3'], 'dry'], [R['e1'], 'smile'], [R['e2'], 'nervous'], [R['e3'], 'shock'], [R['g1'], 'triste']]),
  hero('assis', mode='sit', geste=[[0, ['repos', 'gobelet']], [R['h2'], ['coeur', 'gobelet']], [R['j1'], ['victoire', 'poing']], [R['k1'], ['coeur', 'repos']], [R['k4'], ['repos', 'coeur']], [R['v1'], ['victoire', 'poing']]],
    expr=[[0, 'nervous'], [R['h2'], 'smile'], [R['j1'], 'laugh'], [R['k1'], 'triste'], [R['k4'], 'content'], [R['v1'], 'laugh']]),
])
ecrire('P', [
  papi(mode='sit', parle=parle(15), tient_t=[[0, ALBUM]], geste=[[0, LIT], [R['o1'], ['salut', 'gobelet']], [R['o2'], ['coeur', 'gobelet']], [R['o3'], LIT]],
    expr=[[0, 'smile'], [R['m3'], 'nervous'], [R['n2'], 'triste'], [R['o1'], 'smile'], [R['o2'], 'smile'], [R['o3'], 'triste']]),
  hero(geste=[[0, BAS], [R['m2'], ['repos', 'gratte']], [R['n1'], ['repos', 'menton']], [R['p1'], ['hausse', 'hausse']]], expr=[[0, 'shock'], [R['m2'], 'nervous'], [R['n1'], 'nervous'], [R['p1'], 'nervous'], [R['p1'] + .7, 'triste']]),
  lea(parle=parle(13), tient_t=[[0, PLACE]], geste=[[0, ['repos', 'poing']], [R['m2'], ['repos', 'bras_haut']], [R['p1'], ['hanche', 'tend']], [R['v2'], ['repos', 'bras_haut']]], expr=[[0, 'laugh'], [R['m2'], 'grin'], [R['p1'], 'smile'], [R['v2'], 'laugh']]),
])
ecrire('G', [
  papi(geste=[[0, ['victoire', 'tend']], [R['h4'], ['repos', 'salut']], [R['p2'], ['repos', 'tend']]], expr=[[0, 'laugh'], [R['p2'], 'content']]),
  hero('petit', geste=[[0, ['tend', 'tend']], [R['h4'], ['victoire', 'victoire']], [R['i2'], ['hausse', 'hausse']], [R['p2'], ['repos', 'coeur']]], expr=[[0, 'laugh'], [R['i2'], 'nervous'], [R['p2'], 'laugh']], marche=3.2, marche_t=[[R['h4'], R['h5']]]),
])
