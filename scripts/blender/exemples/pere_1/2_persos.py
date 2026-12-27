# Persos (cartes 2D façon TOI) : /tmp/pere/p_{A,B,N,K,E}.json
import json, os
from temps import D, DEB as R, E, FIN, T, parle, w
os.makedirs('/tmp/pere', exist_ok=True)
W = {'white': True, 'hairOnWhite': True}
def P(nom, jacket, hair, x, **k):
    d = {'nom': nom, 'o': dict({'jacket': jacket, 'pants': k.pop('pants', '#3a5088')}, **hair), 'x': x, 'opts': W, 'graine': k.pop('graine', len(nom) * 7 % 31 + 1), 'tient': [None, None]}; d.update(k); return d
hero = lambda nom='hero', **k: P(nom, '#2f9e4a', {'hair': '#3a2416'}, {'strings': '#eafff0'}, graine=1, **k)
pere = lambda nom='pere', **k: P(nom, '#3f7ac8', {'hair': '#4a2e1c', 'hat': 'cap', 'cap': '#e8303a'}, {'topStyle': 'shirt', 'mustache': '#4a2e1c'}, graine=6, pants='#4a4a62', **k)
theo = lambda **k: P('theo', '#e8406a', {'hair': '#c86a2a'}, {'hairStyle': 'magicien', 'topStyle': 'shirt'}, graine=17, pants='#3a2f78', **k)
def ecrire(n, persos): json.dump({'fps': 24, 'duree': D, 'echelle': 2, 'marge': 330, 'persos': persos}, open(f'/tmp/pere/p_{n}.json', 'w'))
VIDE, BAS = [None, None], ['repos', 'repos']; T_ = lambda n: [None, n]; TIENT = ['repos', 'gobelet']; VOLANT = [[.30, .46, .02, .62], [.30, .46, .02, .62]]; BERCE = [[.14, .46, -.30, .44], [.20, .46, -.20, .30]]
ecrire('A', [
  pere(parle=parle(5, 7), tient_t=[[0, VIDE], [R['e1'], ['valise', None]], [R['e2'], VIDE], [R['g2'], ['valise', None]], [R['h1'], VIDE]],
    geste=[[0, ['repos', 'facepalm']], [R['e1'], ['porte', 'coeur']], [R['e2'], ['repos', 'paume']], [R['g1'], ['repos', 'coeur']], [R['g2'], ['porte', 'salut']]],
    expr=[[0, 'larme'], [R['e1'], 'nervous'], [R['e2'], 'triste'], [R['g1'], 'triste'], [R['g2'], 'smile']]),
  hero(parle=parle(6), tient_t=[[0, T_('tel')], [R['e1'], VIDE], [R['i2'], T_('gamelle')]],
    geste=[[0, TIENT], [R['e1'], BAS], [R['f1'], 'mains_hanches'], [R['f2'], ['hausse', 'hausse']], [R['g2'], 'bras_croises'], [R['h1'], 'bras_croises'], [R['i2'], ['joue', 'gobelet']]],
    expr=[[0, 'smile'], [R['e1'], 'sad'], [R['f1'], 'angry'], [R['g2'], 'angry'], [R['h1'], 'angry'], [w(8, 'porte') - .1, 'triste'], [R['i1'], 'shock']]),
])
ecrire('B', [
  pere(parle=parle(12), geste=[[0, ['repos', 'joue']], [R['a1'], VOLANT], [R['a3'], ['repos', 'joue']], [R['a4'], 'mains_bouche'], [R['h2'], ['repos', 'joue']], [R['i3'], 'mains_bouche'], [R['k2'], ['repos', 'gratte']], [R['l1'], 'bras_croises'], [R['l2'], ['repos', 'joue']], [R['l3'], ['repos', 'index_haut']], [R['l5'], ['repos', 'coeur']], [R['n1'], VOLANT], [R['n2'], ['repos', 'index_haut']], [R['p1'], VOLANT], [R['p2'], ['repos', 'joue']], [R['v1'], VOLANT], [R['v2'], ['repos', 'pouce']], [R['z'], VOLANT]],
    expr=[[0, 'larme'], [R['k2'], 'shock'], [R['l1'], 'stern'], [R['l2'], 'larme'], [R['l3'], 'smile'], [R['l5'], 'content'], [R['n1'], 'triste'], [R['n2'], 'nervous'], [R['p1'], 'triste'], [R['p2'], 'larme'], [R['v1'], 'laugh'], [R['v2'], 'grin'], [R['z'], 'larme']]),
  hero(parle=parle(11), marche=3.0, marche_t=[[R['i3'], R['j1']]], tient_t=[[0, T_('gamelle')], [R['l3'], VIDE], [R['m3'], T_('tel')], [R['n1'], VIDE]],
    geste=[[0, ['joue', 'gobelet']], [R['j1'], ['repos', 'gobelet']], [R['j6'], ['bouche', 'gobelet']], [R['k1'], ['paume', 'gobelet']], [R['l3'], ['repos', 'coeur']], [R['m3'], ['joue', 'gobelet']], [R['n1'], ['repos', 'menton']], [R['v1'], ['pouce', 'repos']], [R['v2'], ['salut', 'coeur']]],
    expr=[[0, 'shock'], [R['j1'], 'shock'], [R['j6'], 'larme'], [R['k1'], 'triste'], [R['l3'], 'content'], [R['m3'], 'scared'], [R['n1'], 'nervous'], [R['v1'], 'laugh']]),
  hero('petit', geste=[[0, ['repos', 'index_haut']]], expr=[[0, 'laugh']]),
])
ecrire('N', [pere(parle=parle(2), tient_t=[[0, [None, 'bebe']], [R['b2'], ['oignon', 'bebe']]], geste=[[0, BERCE], [R['b2'], ['index_haut', BERCE[1]]], [R['b3'], [[.44, .16, .56, -.30], BERCE[1]]]], expr=[[0, 'larme'], [R['b2'], 'nervous'], [R['b3'], 'grin']])])
ecrire('K', [pere(geste=[[0, ['repos', 'salut']], [R['c2'], ['coeur', 'joue']]], expr=[[0, 'smile'], [R['c2'], 'larme']]), hero(geste=[[0, ['repos', 'salut']]], expr=[[0, 'laugh']])])
ecrire('E', [
  theo(parle=parle(13), tient_t=[[0, T_('tel')], [R['m2'], T_('scie')], [R['v3'], T_('scie')]], geste=[[0, ['joue', 'gobelet']], [R['m2'], ['hausse', 'index_haut']], [R['m4'], ['hausse', 'index_haut']], [R['v3'], ['victoire', 'index_haut']], [R['v4'], ['salut', 'index_haut']]], expr=[[0, 'scared'], [R['m2'], 'nervous'], [R['m4'], 'shock'], [R['v3'], 'laugh']]),
  hero(geste=[[0, BAS]], expr=[[0, 'nervous'], [R['v4'], 'laugh']]),
])
