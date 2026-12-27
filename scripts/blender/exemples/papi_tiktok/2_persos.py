# Quand le perso n'est pas dans le plan d'avant, son geste part 0,3 s avant la coupe : il est déjà en place à la 1re image.
# Persos (cartes 2D façon TOI) et le chat : /tmp/papt/p_{S,P,G}.json, /tmp/papt/a_{S,P}.json
import json, os
from temps import D, DEB as R, E, T, parle, w
os.makedirs('/tmp/papt', exist_ok=True)
W = {'white': True, 'hairOnWhite': True}
def P(nom, jacket, hair, x, **k):
    d = {'nom': nom, 'o': dict({'jacket': jacket, 'pants': k.pop('pants', '#3a5088')}, **hair), 'x': x, 'opts': W, 'graine': k.pop('graine', 1), 'tient': [None, None]}; d.update(k); return d
hero = lambda nom='hero', **k: P(nom, '#2f9e4a', {'hair': '#3a2416'}, {'strings': '#eafff0'}, graine=1, **k)
papi = lambda **k: P('papi', '#5a7ac8', {'hair': '#d8d8e0'}, {'mustache': '#d8d8e0', 'glasses': True, 'wrinkles': True, 'cardigan': True, 'hairStyle': 'papi'}, pants='#6a5a4a', graine=8, **k)
def ecrire(n, persos): json.dump({'fps': 24, 'duree': D, 'echelle': 2, 'marge': 330, 'persos': persos}, open(f'/tmp/papt/p_{n}.json', 'w'))
def betes(n, **k): json.dump({'fps': 24, 'duree': D, 'animaux': [dict(nom='chat', espece='chat', **k)]}, open(f'/tmp/papt/a_{n}.json', 'w'))
VIDE, ALBUM, STYLO = [None, None], [None, 'album'], ['pen', 'album']
BAS = ['repos', 'repos']; LIT = ['lit', 'gobelet']; ECRIT = ['croise_a', 'lit']; MONTRE = ['bras_haut', 'tend']   # l'album ouvert devant lui ; il écrit ; il le brandit
ecrire('S', [
  papi(mode='sit', parle=parle(3, 7, 21), tient_t=[[0, VIDE], [R['b1'], ALBUM], [R['e1'], STYLO], [R['e3'], ALBUM], [R['o1'], VIDE], [R['p1'], STYLO], [R['p2'], VIDE]],
    geste=[[0, ['repos', 'menton']], [R['a3'], ['repos', 'gratte']], [R['b1'], ['victoire', 'gobelet']], [R['c1'], LIT], [R['c2'], ['bras_haut', 'gobelet']], [R['e1'], ECRIT], [R['e3'], ['coeur', 'gobelet']],
           [R['f1'], ['bras_haut', 'gobelet']], [R['f3'], ['victoire', 'gobelet']], [R['f4'], ['salut', 'gobelet']], [R['f5'], ['gratte', 'gobelet']], [R['g3'], ['bras_haut', 'gobelet']], [R['g3'] + .5, ['victoire', 'gobelet']], [R['h1'], ['paume', 'tend']], [R['h4'], ['paume', 'tend']], [R['h5'] + .25, LIT],
           [R['j1'], LIT], [R['j2'], ['coeur', 'gobelet']], [R['j3'], LIT], [R['o1'], BAS], [R['p1'] - .3, ECRIT], [R['p2'], BAS], [R['q3'], ['menton', 'repos']], [R['r1'], BAS], [R['r2'], ['menton', 'repos']], [R['s1'], ['victoire', 'coeur']], [R['s2'], ['salut', 'repos']], [R['s3'], ['paume', 'repos']], [R['t3'], BAS], [R['u1'], ['repos', 'coeur']]],
    expr=[[0, 'triste'], [R['b1'], 'laugh'], [R['c1'], 'smile'], [R['c2'], 'laugh'], [R['e1'], 'content'], [R['e3'], 'smug'], [R['f1'], 'laugh'], [R['f3'], 'smile'], [R['f4'], 'smile'], [R['f5'], 'nervous'], [R['g3'], 'laugh'], [R['g4'] + .3, 'triste'], [R['h1'], 'smile'], [R['h4'], 'shock'], [R['h5'] + .25, 'triste'],
          [R['j1'], 'smile'], [R['j2'], 'content'], [R['j3'], 'triste'], [R['p1'], 'triste'], [R['p1'] + 1.0, 'content'], [R['q3'], 'smile'], [R['r1'], 'neutral'], [R['r2'], 'think'], [R['r4'], 'smile'], [R['s1'], 'laugh'], [R['s2'], 'grin'], [R['s3'], 'smile'], [R['u1'], 'content']]),
  hero(parle=parle(8), tient_t=[[0, VIDE], [R['o1'], ALBUM]], geste=[[0, 'joues'], [R['g1'] - .3, ['repos', 'menton']], [R['g2'], 'joues'], [R['h2'], ['poing', 'poing']], [R['h3'], ['hausse', 'hausse']], [R['h4'], ['efface', 'poing']], [R['o1'] - .3, LIT], [R['p2'], ['coeur', 'gobelet']]],
    expr=[[0, 'shock'], [R['g1'], 'think'], [R['g2'], 'shock'], [R['h2'], 'angry'], [R['o1'], 'triste'], [R['p2'], 'larme'], [R['q5'], 'larme']]),
  hero('assis', mode='sit', parle=parle(20, 22), geste=[[0, BAS], [R['c1'], ['repos', 'gobelet']], [R['e1'], ['repos', 'menton']], [R['e3'], ['paume', 'repos']], [R['f1'], ['coeur', 'repos']], [R['r1'], ['repos', 'paume']], [R['r4'] - .3, ['bras_haut', 'victoire']], [R['s2'], ['repos', 'gratte']], [R['t1'] - .3, ['coeur', 'repos']], [R['t3'], BAS], [R['u1'], ['repos', 'coeur']]],
    expr=[[0, 'smile'], [R['e1'], 'think'], [R['e3'], 'nervous'], [R['f1'], 'laugh'], [R['f2'], 'nervous'], [R['r1'], 'smile'], [R['r4'], 'laugh'], [R['s2'], 'smile'], [R['t1'], 'larme'], [R['t2'], 'content'], [R['t3'], 'content'], [R['u1'], 'smile']]),
])
ecrire('P', [
  papi(mode='sit', parle=parle(12, 14), tient_t=[[0, ALBUM], [R['n4'] + .75, VIDE]], geste=[[0, LIT], [R['l1'], ['salut', 'gobelet']], [R['l2'], ['paume', 'gobelet']], [R['l3'], LIT], [R['n1'], ['coeur', 'gobelet']], [R['n3'], LIT], [R['n4'], ['repos', 'tend']]],
    expr=[[0, 'content'], [R['k4'], 'smile'], [R['n1'], 'content'], [R['n3'], 'triste'], [R['n4'], 'smile']]),
  hero(parle=parle(13), tient_t=[[0, VIDE], [R['n4'] + .75, ALBUM]], geste=[[0, ['poing', 'repos']], [R['i4'], ['coeur', 'repos']], [R['k1'], BAS], [R['k2'], ['repos', 'coeur']], [R['l2'], BAS], [R['l3'], ['repos', 'coeur']], [R['m1'], ['paume', 'repos']], [R['m2'], ['coeur', 'repos']], [R['n4'], ['tend', 'repos']], [R['n4'] + .75, LIT]],
    expr=[[0, 'angry'], [R['i4'], 'larme'], [R['k1'], 'nervous'], [R['k2'], 'triste'], [R['l2'], 'shock'], [R['l3'], 'shock'], [R['m1'], 'triste'], [R['m2'], 'larme']]),
])
ecrire('G', [
  papi(geste=[[0, ['victoire', 'tend']], [R['d4'], ['repos', 'salut']]], expr=[[0, 'laugh']]),
  hero('petit', geste=[[0, ['repos', 'salut']], [R['d3'], ['tend', 'tend']], [R['d4'], ['victoire', 'victoire']], [R['d5'], ['hausse', 'hausse']], [R['r3'], ['tend', 'tend']], [R['r5'], ['victoire', 'victoire']]], expr=[[0, 'laugh'], [R['d5'], 'nervous'], [R['r3'], 'laugh']], marche=3.2, marche_t=[[R['d3'], R['d5']], [R['r3'], R['r4']]]),
])
betes('S', expr=[[0, 'juge'], [R['b3'] + .30, 'content'], [R['c1'], 'juge'], [R['h4'], 'rond'], [R['j1'], 'rond'], [R['s1'], 'juge'], [R['t3'], 'content']], regard=[[0, 0], [R['b1'], .8], [R['b2'], 0], [R['c1'], -.8], [R['j1'], .9], [R['j3'], .7], [R['s1'], -.8]], queue=[[0, .5]])
betes('P', expr=[[0, 'rond']], regard=[[0, .9]], queue=[[0, .6]])
