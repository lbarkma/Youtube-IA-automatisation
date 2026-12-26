# Persos (cartes 2D façon TOI) : /tmp/soe/p_{H,C,E}.json
import json, os
from temps import D, DEB as R, E, FIN, T, parle, w
os.makedirs('/tmp/soe', exist_ok=True)
W = {'white': True, 'hairOnWhite': True}
def P(nom, jacket, hair, x, **k):
    d = {'nom': nom, 'o': dict({'jacket': jacket, 'pants': k.pop('pants', '#3a5088')}, **hair), 'x': x, 'opts': W, 'graine': k.pop('graine', len(nom) * 7 % 31 + 1), 'tient': [None, None]}; d.update(k); return d
hero = lambda **k: P('hero', '#2f9e4a', {'hair': '#3a2416'}, {'strings': '#eafff0'}, graine=1, **k)
theo = lambda **k: P('theo', '#ff8a3a', {'hat': 'cap', 'cap': '#3f7ac8'}, {'strings': '#ffffff'}, graine=17, pants='#4a4468', **k)
soeur = lambda **k: P('soeur', '#ffc21e', {'hair': '#3a2416'}, {'pigtails': True, 'lashes': True}, pants='#7a4ab0', graine=11, taille=.72, **k)
def ecrire(n, persos): json.dump({'fps': 24, 'duree': D, 'echelle': 2, 'marge': 330, 'persos': persos}, open(f'/tmp/soe/p_{n}.json', 'w'))
TEL, VIDE, DINO = [None, 'tel'], [None, None], [None, 'dino']
OFFRE = ['hanche', [.30, .20, .30, -.10]]   # elle tend son dinosaure devant elle, à hauteur d'épaule
BAS = ['repos', 'repos']
ecrire('H', [
  hero(mode='sit', parle=parle(3, 6), tient_t=[[0, TEL]], geste=[[0, ['repos', 'lit']], [R['c2'], ['repos', 'gobelet']], [R['c3'], ['repos', 'lit']], [R['d3'], ['paume', 'gobelet']], [R['e1'], ['repos', 'lit']], [R['e3'], ['gratte', 'gobelet']]],
    expr=[[0, 'neutral'], [R['c2'], 'think'], [R['d3'], 'angry'], [R['e1'], 'neutral'], [R['e3'], 'think'], [R['e3'] + .55, 'nervous']]),
  soeur(parle=parle(2, 5), tient_t=[[0, DINO]], geste=[[0, OFFRE], [R['b2'], ['victoire', 'bras_haut']], [R['c1'], OFFRE], [R['d1'], BAS], [R['d2'], ['coeur', OFFRE[1]]], [R['e1'], BAS]],
    expr=[[0, 'grin'], [R['b2'], 'laugh'], [R['c1'], 'grin'], [R['c3'], 'nervous'], [R['d1'], 'triste'], [R['d2'], 'smile'], [R['d3'] + .3, 'triste'], [R['e1'], 'triste']],
    marche=1.6, marche_t=[[R['e2'], R['e3']]]),
])
ecrire('C', [
  hero(parle=parle(11), geste=[[0, 'joues'], [R['f1'], ['coeur', 'visiere']], [R['h3'], 'joues'], [R['h4'], ['victoire', 'tend']], [R['k1'], ['repos', 'salut']], [R['v1'], ['victoire', 'poing']]],
    expr=[[0, 'shock'], [R['f1'], 'think'], [R['h3'], 'scared'], [R['h4'], 'nervous'], [R['k1'], 'shock'], [R['v1'], 'laugh']]),
  soeur(parle=parle(9), tient_t=[[0, DINO]], geste=[[0, OFFRE], [R['a3'], ['coeur', OFFRE[1]]], [R['f2'], ['tend', 'bras_haut']], [R['g1'], ['hanche', OFFRE[1]]], [R['g2'], ['tend', 'poing']], [R['h1'], ['tend', 'gobelet']], [R['h4'], ['hanche', 'gobelet']], [R['v1'], ['victoire', 'bras_haut']], [R['z'], OFFRE]],
    expr=[[0, 'smile'], [R['a3'], 'triste'], [R['f2'], 'laugh'], [R['g1'], 'smile'], [R['g2'], 'content'], [R['h1'], 'content'], [R['h2'], 'smile'], [R['h4'], 'shock'], [R['k1'], 'shock'], [R['v1'], 'laugh'], [R['z'], 'smile']]),
])
ecrire('E', [
  hero(geste=[[0, ['repos', 'coeur']], [R['k5'], 'joues'], [R['l3'], ['coeur', 'bouche']], [R['m1'], 'hausse'], [R['m2'], ['menton', 'repos']], [R['v3'], ['repos', 'salut']]], expr=[[0, 'shock'], [R['k5'], 'sad'], [R['l3'], 'shock'], [R['m1'], 'nervous'], [R['m2'], 'triste'], [R['v3'], 'nervous']]),
  theo(parle=parle(13), tient_t=[[0, ['valise', None]]], geste=[[0, ['porte', 'salut']], [R['k3'], ['porte', 'coeur']], [R['k4'], ['porte', 'gratte']], [R['k5'], ['porte', 'hausse']], [R['k6'], ['porte', 'paume']], [R['l1'], ['porte', 'coeur']], [R['v3'], ['porte', 'tend']]], expr=[[0, 'smile'], [R['k4'], 'sad'], [R['k5'], 'triste'], [R['k6'], 'nervous'], [R['v3'], 'smile']]),
  soeur(parle=parle(14), tient_t=[[0, DINO]], geste=[[0, BAS], [R['l1'], ['frotte', 'gobelet']], [R['l2'], ['salut', 'gobelet']], [R['m1'], BAS]], expr=[[0, 'triste'], [R['l1'], 'triste'], [R['l2'], 'smile'], [E[14] - .1, 'triste']]),
])
