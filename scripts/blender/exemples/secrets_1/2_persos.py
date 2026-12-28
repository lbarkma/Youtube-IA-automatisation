# Persos (cartes 2D façon TOI) : /tmp/secrets/p_{A,C,M,N}.json
import json, os
from temps import D, DEB as R, E, T, parle, w
os.makedirs('/tmp/secrets', exist_ok=True)
W = {'white': True, 'hairOnWhite': True}; HAUT, FACE = [.46, .22, .44, -.16], [.30, .36, .10, .06]   # objet montré à côté du visage ; objet tenu devant soi
def P(nom, jacket, hair, x, **k):
    d = {'nom': nom, 'o': dict({'jacket': jacket, 'pants': k.pop('pants', '#3a5088')}, **hair), 'x': x, 'opts': W, 'graine': k.pop('graine', len(nom) * 7 % 31 + 1), 'tient': [None, None]}; d.update(k); return d
hero = lambda **k: P('hero', '#2f9a5a', {'hair': '#3a2416'}, {'strings': '#eafff0'}, graine=1, **k)
def ecrire(n, persos): json.dump({'fps': 24, 'duree': D, 'echelle': 2, 'marge': 330, 'persos': persos}, open(f'/tmp/secrets/p_{n}.json', 'w'))
ecrire('A', [
  P('prof', '#4a6ab8', {'hair': '#8a8a96'}, {'topStyle': 'shirt', 'glasses': True, 'mustache': '#8a8a96'}, pants='#3a3a52', graine=4, parle=parle(3),
    geste=[[0, 'index_haut'], [R['a0b'], 'mains_hanches'], [T[2], 'index_haut'], [T[3], 'gratte'], [w(3, 'chapitre') - .1, 'frotte'], [R['b4'], 'pointe']],
    expr=[[0, 'smile'], [T[2], 'shock'], [T[3], 'nervous'], [R['b4'], 'nervous']]),
  hero(parle=parle(2), geste=[[0, 'menton'], [R['a4'], 'joues'], [T[2], 'bras_croises'], [R['b2'], 'index_haut'], [T[3], 'hausse']], expr=[[0, 'think'], [R['a4'], 'shock'], [T[2], 'think'], [R['b2'], 'grin'], [T[3], 'laugh']], sourcils=[[R['b2'], T[3]]]),
  P('e1', '#ff8a3a', {'hair': '#1f1a2a'}, {'topStyle': 'zip', 'glasses': True}, graine=9, geste=[[0, 'menton'], [R['a2'], 'frotte'], [T[2], 'repos']], expr=[[0, 'neutral'], [R['a2'], 'nervous'], [T[2], 'grin']]),
  P('e2', '#e84a8a', {'hair': '#c8783a'}, {'longHair': True, 'lashes': True, 'cardigan': True}, graine=12, geste=[[0, 'joue'], [R['a3'], 'coucou'], [T[2], 'mains_bouche']], expr=[[0, 'smile'], [R['a3'], 'content'], [T[2], 'laugh']]),
  P('e3', '#3f8cff', {'hair': '#5a2f1a'}, {'curls': True, 'topStyle': 'sweater'}, graine=6, geste=[[0, 'repos'], [T[2], 'reflechit']], expr=[[0, 'tired'], [T[2], 'smile']]),
  P('e4', '#8a5ad0', {'hair': '#2a1a14'}, {'ponytail': True, 'lashes': True}, graine=15, geste=[[0, 'coeur'], [T[2], 'mains_bouche']], expr=[[0, 'smile'], [T[2], 'shock']]),
  P('e5', '#ffc21e', {'hat': 'cap', 'cap': '#e8503a'}, {}, graine=20, geste=[[0, 'bras_croises']], expr=[[0, 'neutral'], [T[2], 'laugh']]),
  P('e6', '#38b0a8', {'hair': '#e0b050'}, {'longHair': True, 'lashes': True}, graine=23, geste=[[0, 'menton']], expr=[[0, 'smile']]),
])
ecrire('C', [
  hero(parle=parle(5), geste=[[0, 'mains_hanches'], [R['c2'], 'pointe'], [R['c3'], 'hausse'], [T[6], 'bras_croises']], expr=[[0, 'shock'], [R['c2'], 'angry'], [T[6], 'think']], sourcils=[[R['c2'], R['c2'] + .3]]),
  P('theo', '#ff8a3a', {'hat': 'cap', 'cap': '#3f7ac8'}, {'strings': '#ffffff'}, graine=17, pants='#4a4468', parle=parle(6), tient=[None, 'yaourt'], tient_t=[[0, [None, 'yaourt']]],
    geste=[[0, ['repos', HAUT]], [w(5, 'Théo') + .2, ['repos', FACE]], [T[6], ['hausse', HAUT]], [w(6, "Qui") - .05, ['coeur', HAUT]]], expr=[[0, 'content'], [w(5, 'Théo') + .2, 'shock'], [R['c3'], 'nervous'], [T[6], 'shock'], [w(6, 'Qui'), 'nervous']]),
])
ecrire('M', [
  P('mamie', '#a85aa0', {'hair': '#e2e2ea'}, {'bun': True, 'glasses': True, 'wrinkles': True, 'cardigan': True, 'lashes': True}, graine=5, pants='#4a4468', tient_t=[[0, [None, None]], [R['m2'] - .02, [None, 'loto']]],
    geste=[[0, 'coucou'], [R['m2'] - .02, ['chut', HAUT]]], expr=[[0, 'smile'], [R['m2'], 'grin']]),
])
ecrire('N', [
  hero(parle=parle(9), geste=[[0, 'coucou'], [T[9], 'menton'], [w(9, 'pourquoi'), 'pointe'], [R['n6'], 'repos'], [R['n7'], 'joues'], [R['n8'], 'coeur'], [R['p1'], 'gratte'], [R['p2'], 'coeur'], [R['q1'], 'frotte'], [R['q2'], ['coeur', 'tend']], [R['q3'], 'dos'], [R['r1'], 'coeur']],
    expr=[[0, 'smile'], [T[9], 'think'], [R['n5'], 'shock'], [R['n7'], 'shock'], [R['n9'], 'nervous'], [R['p1'], 'nervous'], [R['p2'], 'content'], [R['q1'], 'nervous'], [R['q2'], 'smile'], [R['q3'], 'triste'], [R['r1'], 'smile']]),
  P('sofia', '#e8405a', {'hair': '#241a2e'}, {'longHair': True, 'lashes': True, 'neckScarf': '#ffd23a'}, graine=3, pants='#3a3a62', parle=parle(10),
    geste=[[0, 'coucou'], [R['n3'], 'coeur'], [T[9], 'dos'], [T[10], 'coeur'], [w(10, 'aussi') - .1, ['repos', 'paume']], [R['n7'], 'hausse'], [R['n8'], 'coeur'], [R['n9'], 'chut'], [R['p1'], 'dos'], [R['q2'], 'joues'], [R['q3'], 'repos'], [R['r1'], 'coucou']],
    expr=[[0, 'smile'], [R['n3'], 'grin'], [T[9], 'smile'], [T[10], 'smile'], [R['n8'], 'content'], [w(10, 'tien') + .1, 'smile'], [R['p1'], 'smile'], [R['q2'], 'content'], [R['q3'], 'triste'], [R['r1'], 'grin']]),
])
