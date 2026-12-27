# Persos (cartes 2D façon TOI) : /tmp/fre/p_{A,J,H,G,L}.json
import json, os
from temps import D, DEB as R, E, FIN, T, parle, w
os.makedirs('/tmp/fre', exist_ok=True)
W = {'white': True, 'hairOnWhite': True}
def P(nom, jacket, hair, x, **k):
    d = {'nom': nom, 'o': dict({'jacket': jacket, 'pants': k.pop('pants', '#3a5088')}, **hair), 'x': x, 'opts': W, 'graine': k.pop('graine', len(nom) * 7 % 31 + 1), 'tient': [None, None]}; d.update(k); return d
hero = lambda nom='hero', **k: P(nom, '#2f9e4a', {'hair': '#3a2416'}, {'strings': '#eafff0'}, graine=1, **k)
frere = lambda nom='frere', **k: P(nom, '#7a4ac8', {'hair': '#3a2416'}, {'hairStyle': 'curly', 'topStyle': 'zip'}, graine=11, pants='#33305a', **k)
pere = lambda nom='pere', **k: P(nom, '#c8643a', {'hair': '#7a7084'}, {'cardigan': True, 'mustache': '#7a7084', 'wrinkles': True}, graine=6, pants='#4a4468', **k)
lea = lambda **k: P('lea', '#ff5a9a', {'hair': '#7a3c1c'}, {'longHair': True, 'lashes': True, 'barrette': '#ffd23a', 'strings': '#ffe6f0'}, graine=3, pants='#3a3a62', **k)
def ecrire(n, persos): json.dump({'fps': 24, 'duree': D, 'echelle': 2, 'marge': 330, 'persos': persos}, open(f'/tmp/fre/p_{n}.json', 'w'))
VIDE, BAS = [None, None], ['repos', 'repos']; T_ = lambda n: [None, n]
GRONDE = ['hanche', 'montre']; PORTE = ['repos', 'gobelet']
ecrire('A', [
  pere(geste=[[0, GRONDE], [R['a4'], ['poing', 'pointe']], [R['z'], GRONDE]], expr=[[0, 'angry']], parle=[[0, R['a1']], [R['a4'], R['a5']], [R['z'], D]]),
  frere(geste=[[0, ['gratte', 'repos']], [R['a3'], ['coeur', 'repos']], [R['z'], ['gratte', 'repos']]], expr=[[0, 'triste']]),
  hero(geste=[[0, 'joues'], [R['a5'], 'joues']], expr=[[0, 'shock']]),
])
ecrire('J', [
  hero('petit', tient_t=[[0, VIDE], [R['b1'], T_('basket')], [R['c1'], VIDE], [R['d1'], T_('frites')], [R['e1'], VIDE]],
    geste=[[0, ['joue', 'gobelet']], [R['c1'], 'supplie'], [R['d1'], ['victoire', 'gobelet']], [R['e1'], 'mains_bouche'], [R['n2'], 'cache_tete'], [R['n3'], ['coeur', 'repos']]],
    expr=[[0, 'shock'], [R['c2'], 'scared'], [R['d1'], 'laugh'], [R['e1'], 'nervous'], [R['n2'], 'scared'], [R['n3'], 'content']]),
  frere('grand', parle=parle(3, 5), geste=[[0, ['repos', 'poing']], [R['c2'], ['coeur', 'index_haut']], [R['d1'], BAS], [R['e1'], 'hausse'], [R['e2'], ['repos', 'index_haut']], [R['n2'], ['bras_haut', 'bras_haut']], [R['n3'], ['paume', 'coeur']]],
    expr=[[0, 'nervous'], [R['c2'], 'nervous'], [R['d1'], 'tired'], [R['e1'], 'tired'], [R['n2'], 'fier'], [R['n3'], 'smile']]),
  pere(parle=parle(2), geste=[[0, 'mains_hanches'], [R['c1'], GRONDE], [R['d1'], 'cache_tete']], expr=[[0, 'angry']]),
])
ecrire('H', [
  frere(parle=parle(8), tient_t=[[0, T_('valise')], [R['g1'], VIDE], [R['h1'], VIDE]], geste=[[0, PORTE], [R['f2'], PORTE], [R['g1'], BAS], [R['h1'], ['repos', 'gratte']], [R['h2'], ['coeur', 'repos']]], expr=[[0, 'triste'], [R['g3'], 'pained'], [R['h1'], 'nervous'], [R['h2'], 'triste']]),
  hero(parle=parle(7), geste=[[0, 'mains_hanches'], [R['g2'], ['hanche', 'montre']], [R['g3'], ['hanche', 'pointe']]], expr=[[0, 'grin'], [R['g2'], 'laugh'], [R['g3'], 'laugh']]),
])
ecrire('G', [
  pere(parle=parle(9), geste=[[0, 'cache_tete'], [R['i2'], GRONDE], [R['i3'], ['hanche', 'index_haut']], [R['p3'], 'bras_croises'], [R['v1'], 'bras_croises'], [R['v2'], ['hausse', 'joue']]], expr=[[0, 'shock'], [R['i2'], 'angry'], [R['p3'], 'angry'], [R['v2'], 'shock']]),
  frere(parle=parle(13), tient_t=[[0, T_('valise')], [R['j1'], VIDE], [R['p1'], T_('billet_londres')], [R['p2'], T_('valise')], [R['q1'], VIDE], [R['v1'], T_('valise')]],
    geste=[[0, PORTE], [R['j1'], ['repos', 'coeur']], [R['l2'], ['gratte', 'repos']], [R['m1'], ['repos', 'coeur']], [R['m2'], ['repos', 'tend']], [R['n1'], ['coeur', 'repos']], [R['p1'], ['repos', [.28, .30, .40, .02]]], [R['p2'], PORTE], [R['q1'], ['repos', 'coeur']], [R['q2'], ['repos', 'salut']], [R['v1'], PORTE], [R['v2'], ['victoire', 'gobelet']]],
    expr=[[0, 'triste'], [R['i3'], 'shock'], [R['j1'], 'triste'], [R['l2'], 'nervous'], [R['m1'], 'smile'], [R['m2'], 'content'], [R['n1'], 'smile'], [R['p1'], 'triste'], [R['q1'], 'triste'], [R['q2'], 'smile'], [R['v1'], 'nervous'], [R['v2'], 'laugh']]),
  hero(parle=parle(12), tient_t=[[0, VIDE], [R['o2'], [None, 'tel']], [R['p3'], VIDE]],
    geste=[[0, ['repos', 'menton']], [R['l1'], 'joues'], [R['l2'], ['hausse', 'hausse']], [R['m2'], ['coeur', 'repos']], [R['o2'], ['joue', 'gobelet']], [R['p3'], ['repos', 'index_haut']], [R['p4'], 'mains_bouche'], [R['v1'], ['repos', 'coeur']], [R['v2'], ['paume', 'coeur']]],
    expr=[[0, 'shock'], [R['l1'], 'shock'], [R['l2'], 'pained'], [R['m2'], 'triste'], [R['o2'], 'nervous'], [R['p3'], 'nervous'], [R['p4'], 'scared'], [R['v1'], 'nervous'], [R['v2'], 'triste']]),
])
ecrire('L', [
  lea(parle=parle(15), tient_t=[[0, T_('gateau')]], geste=[[0, [[.30, .40, .10, .30], [.26, .40, .10, .26]]]], expr=[[0, 'laugh'], [R['v4'], 'content']]),
  hero(geste=[[0, 'chut'], [R['v4'], ['victoire', 'poing']]], expr=[[0, 'nervous'], [R['v4'], 'laugh']]),
])
