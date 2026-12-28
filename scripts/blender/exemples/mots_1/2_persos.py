# Persos (cartes 2D façon TOI) : /tmp/mot/p_{C,F,G,Q,H}.json
import json, os
from temps import D, DEB as R, E, FIN, T, parle, w
os.makedirs('/tmp/mot', exist_ok=True)
W = {'white': True, 'hairOnWhite': True}
def P(nom, jacket, hair, x, **k):
    d = {'nom': nom, 'o': dict({'jacket': jacket, 'pants': k.pop('pants', '#3a5088')}, **hair), 'x': x, 'opts': W, 'graine': k.pop('graine', len(nom) * 7 % 31 + 1), 'tient': [None, None]}; d.update(k); return d
hero = lambda **k: P('hero', '#2f9e4a', {'hair': '#3a2416'}, {'strings': '#eafff0'}, graine=1, **k)
theo = lambda **k: P('theo', '#7a3fb8', {'hair': '#d8a03a'}, {'topStyle': 'shirt'}, graine=17, pants='#2f3a5a', **k)
lea = lambda **k: P('lea', '#ff5a9a', {'hair': '#7a3c1c'}, {'longHair': True, 'lashes': True, 'barrette': '#ffd23a', 'strings': '#ffe6f0'}, graine=3, pants='#3a3a62', **k)
dame = lambda **k: P('dame', '#4a8a7a', {'hair': '#e2e2ea'}, {'bun': True, 'glasses': True, 'wrinkles': True, 'topStyle': 'puffer', 'lashes': True}, graine=5, pants='#3a3a4a', **k)
papa = lambda **k: P('papa', '#a8d8ee', {'hair': '#4a3626'}, {'topStyle': 'pull', 'mustache': '#4a3626'}, graine=6, pants='#a8d8ee', **k)   # blouse d'hôpital
soin = lambda **k: P('soin', '#35b8a6', {'hair': '#2a2030'}, {'longHair': True, 'lashes': True, 'topStyle': 'shirt'}, graine=9, pants='#35b8a6', **k)
def ecrire(n, persos): json.dump({'fps': 24, 'duree': D, 'echelle': 2, 'marge': 330, 'persos': persos}, open(f'/tmp/mot/p_{n}.json', 'w'))
VIDE, BAS = [None, None], ['repos', 'repos']; OR = ['repos', [.58, -.10, .10, -.62]]; LIT = ['repos', [.20, .50, .08, .30]]; TIRE = [[.30, .40, .62, .24], [.30, .40, .62, .24]]
ecrire('C', [hero(parle=parle(1), geste=[[0, 'mains_bouche'], [R['b1'], ['repos', 'salut']], [R['b2'], ['paume', 'repos']], [R['c1'], 'mains_bouche'], [R['c2'], ['coeur', 'repos']]], expr=[[0, 'shock'], [R['b1'], 'grin'], [R['c1'], 'shock'], [R['c2'], 'scared']]),
  theo(geste=[[0, BAS], [R['a2'], ['repos', 'gratte']], [R['b1'], 'coucou'], [R['b3'], 'victoire'], [R['c1'], BAS]], expr=[[0, 'smile'], [R['a2'], 'think'], [R['b1'], 'grin'], [R['b3'], 'laugh']])])
ecrire('F', [hero(parle=[[R['d1'], w(3, 'trente')], [R['e1'], R['e3']], [R['e3'], R['f1']]], geste=[[0, ['paume', 'salut']], [R['d2'], 'hausse'], [R['e1'], TIRE], [R['e3'], TIRE]], expr=[[0, 'laugh'], [R['d2'], 'nervous'], [R['e1'], 'angry'], [R['e3'], 'angry']]),
  theo(parle=[[w(4, 'pour'), R['e3']]], geste=[[0, ['repos', 'joue']], [R['d2'], 'facepalm'], [R['e1'], TIRE]], expr=[[0, 'bored'], [R['d2'], 'bored'], [R['e1'], 'angry'], [R['e3'], 'malin']])])
ecrire('G', [hero(parle=parle(6, 8), geste=[[0, BAS], [R['g1'], ['repos', 'coeur']], [R['h1'], BAS], [R['i1'], ['repos', 'menton']], [w(8, 'droit') - .1, ['montre', 'repos']], [R['i2'], ['montre', 'repos']], [R['i3'], [[.40, .02, .62, -.36], 'repos']], [R['i4'], 'mains_bouche']],
    expr=[[0, 'smile'], [R['g1'], 'content'], [R['h1'], 'nervous'], [R['i1'], 'nervous'], [R['i2'], 'smile'], [R['i4'], 'shock']]),
  lea(parle=parle(5), geste=[[0, ['repos', 'paume']], [R['f2'], ['coeur', 'repos']]], expr=[[0, 'sad'], [R['f2'], 'triste']]),
  dame(parle=parle(7), tient=['bouquet', 'plan'], geste=[[0, [[.24, .44, .22, .20], [.26, .42, .30, .06]]]], expr=[[0, 'nervous'], [R['h2'], 'think'], [R['i1'], 'smile'], [R['i3'], 'content'], [R['i4'], 'content']])])
ecrire('Q', [hero(tient_t=[[0, VIDE], [R['l1'], [None, 'phone']]], geste=[[0, BAS], [R['j1'], 'joues'], [R['k2'], BAS], [R['k3'], ['repos', 'coeur']], [R['l1'], LIT], [R['n1'], OR], [R['o1'], OR], [R['z'], OR]], expr=[[0, 'shock'], [R['k2'], 'triste'], [R['k3'], 'nervous'], [R['l1'], 'shock'], [R['n1'], 'scared'], [R['o1'], 'larme'], [R['z'], 'triste']]),
  lea(parle=parle(10), geste=[[0, BAS], [R['k1'], ['repos', 'coeur']], [R['k2'], ['paume', 'repos']], [R['n1'], ['repos', 'salut']], [R['o2'], ['coeur', 'repos']], [R['v3'], [[.36, .26, .62, .06], 'coeur']], [R['z'], ['repos', 'paume']]], expr=[[0, 'sad'], [R['k2'], 'triste'], [R['o2'], 'larme'], [R['v3'], 'larme'], [R['z'], 'triste']])])
ecrire('H', [papa(parle=parle(12), tient_t=[[0, [None, 'phone']]], geste=[[0, OR], [R['m2'], [[.24, .44, -.24, .24], OR[1]]], [R['n2'], OR]], expr=[[0, 'nervous'], [R['m2'], 'smile'], [R['m3'], 'triste'], [R['n2'], 'nervous'], [R['n3'], 'triste'], [R['o3'], 'smile'], [R['v1'], 'content']]),
  soin(geste=[[0, BAS], [R['n2'], [[.36, .26, .74, .10], 'repos']]], expr=[[0, 'smile'], [R['n2'], 'sad']])])
