# Persos (cartes 2D façon TOI) : /tmp/der/p_{M,R,P}.json
import json, os
from temps import D, DEB as R, E, FIN, T, parle, w
os.makedirs('/tmp/der', exist_ok=True)
W = {'white': True, 'hairOnWhite': True}
def P(nom, jacket, hair, x, **k):
    d = {'nom': nom, 'o': dict({'jacket': jacket, 'pants': k.pop('pants', '#3a5088')}, **hair), 'x': x, 'opts': W, 'graine': k.pop('graine', len(nom) * 7 % 31 + 1), 'tient': [None, None]}; d.update(k); return d
hero = lambda nom='hero', **k: P(nom, '#2f9e4a', {'hair': '#3a2416'}, {'strings': '#eafff0'}, graine=1, **k)
hero2 = lambda nom, coul, **k: P(nom, coul, {'hair': '#3a2416'}, {'topStyle': 'puffer'}, graine=1, **k)   # toi, avec un autre manteau
mamie = lambda **k: P('mamie', '#a85aa0', {'hair': '#e2e2ea'}, {'bun': True, 'glasses': True, 'wrinkles': True, 'cardigan': True, 'lashes': True}, graine=5, pants='#4a4468', **k)
theo = lambda **k: P('theo', '#7a3fb8', {'hair': '#d8a03a'}, {'topStyle': 'shirt'}, graine=17, pants='#2f3a5a', **k)
def ecrire(n, persos): json.dump({'fps': 24, 'duree': D, 'echelle': 2, 'marge': 330, 'persos': persos}, open(f'/tmp/der/p_{n}.json', 'w'))
VIDE, BAS = [None, None], ['repos', 'repos']; COL = [[.34, .16, .62, -.10], [.46, .04, .92, -.14]]; SUSPENS = [[.30, .40, .42, .22], [.46, .10, .86, -.10]]; STOP = ['repos', [.36, .20, .52, -.22]]; OFFRE = [[.24, .44, .30, .30], [.38, .20, .74, .0]]
ecrire('M', [
  mamie(parle=parle(4, 7, 11, 13, 15), tient_t=[[0, VIDE], [R['j1'], [None, 'manteau']], [R['j3'], VIDE]],
    geste=[[0, ['repos', 'salut']], [R['a3'], ['coeur', 'salut']], [R['d1'], ['repos', 'coeur']], [R['d2'], COL], [R['f1'], ['repos', 'coeur']], [R['f2'], ['repos', 'salut']], [R['g1'], COL], [R['h1'], SUSPENS], [R['h3'], SUSPENS], [R['i1'], 'mains_hanches'], [R['i2'], ['coeur', 'salut']], [R['i3'], 'coucou'],
           [R['j1'], OFFRE], [R['j3'], ['frotte', 'frotte']], [R['l1'], ['repos', 'coeur']], [R['n1'], ['coeur', 'paume']], [R['n2'], ['repos', 'index_haut']], [R['n3'], COL], [R['o1'], ['repos', 'coeur']], [R['v1'], COL], [R['v3'], SUSPENS], [R['v4'], ['repos', 'coeur']], [R['z'], COL]],
    expr=[[0, 'smile'], [R['a3'], 'content'], [R['d1'], 'smile'], [R['d2'], 'content'], [R['f2'], 'smile'], [R['g1'], 'content'], [R['h1'], 'shock'], [R['h3'], 'sad'], [R['i1'], 'grin'], [R['i3'], 'laugh'], [R['j1'], 'triste'], [R['l1'], 'triste'], [w(13, 'dors') - .02, 'nervous'], [R['n1'], 'smile'], [R['n3'], 'content'], [R['v3'], 'triste'], [R['v4'], 'triste'], [R['z'], 'content']]),
  hero(parle=parle(8), marche=3.0, marche_t=[[R['h2'], R['h3']], [R['i2'], R['i3']]],
    geste=[[0, 'cache_tete'], [R['a2'], 'joues'], [R['d1'], BAS], [R['e2'], BAS], [R['f1'], ['repos', 'menton']], [R['f3'], 'mains_hanches'], [R['g1'], BAS], [R['h1'], ['paume', 'salut']], [R['h2'], ['repos', 'salut']], [R['j1'], BAS], [R['j2'], ['hausse', 'repos']]],
    expr=[[0, 'shock'], [R['a2'], 'scared'], [R['d1'], 'nervous'], [R['e2'], 'triste'], [R['f1'], 'think'], [R['f3'], 'malin'], [R['g1'], 'nervous'], [R['h1'], 'scared'], [R['i2'], 'grin'], [R['j1'], 'nervous'], [R['j2'], 'shock']]),
  # le soir où elle ne dit rien : elle t'a rendu ton manteau, tu l'as remis
  hero2('jaune', '#ffc62e', parle=parle(12), marche=3.0, marche_t=[[R['v3'], R['v4']]],
    geste=[[0, BAS], [R['k2'], ['repos', 'paume']], [R['m1'], ['repos', 'joue']], [R['n1'], BAS], [R['n3'] + .45, STOP], [R['o2'], ['coeur', 'repos']], [R['v1'], BAS], [R['v3'], ['repos', 'salut']], [R['z'], STOP]],
    expr=[[0, 'smile'], [R['k2'], 'sad'], [R['m1'], 'larme'], [R['n1'], 'triste'], [R['n3'], 'larme'], [R['o2'], 'smile'], [R['v1'], 'content'], [R['v3'], 'scared'], [R['z'], 'nervous']]),
  hero2('bleu', '#3f8ce0', marche=3.0, marche_t=[[R['i3'], R['j1']]], geste=[[0, BAS], [R['i3'], ['repos', 'salut']]], expr=[[0, 'content'], [R['i3'], 'grin']]),
])
TIENT = [[.24, .40, .34, .40], [.24, .44, .30, .44]]
ecrire('R', [theo(geste=[[0, TIENT]], expr=[[0, 'grin'], [R['c1'], 'laugh']]), hero(geste=[[0, BAS], [R['b3'], 'cache_tete'], [R['c1'], ['repos', 'joue']]], expr=[[0, 'nervous'], [R['b3'], 'shock'], [R['c1'], 'scared']])])
ecrire('P', [hero(geste=[[0, ['hausse', 'hausse']], [R['c4'], 'frotte']], expr=[[0, 'nervous'], [R['c4'], 'grin']])])
