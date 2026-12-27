# Persos (cartes 2D façon TOI) : /tmp/app/p_{P,U,S,G,G2}.json
import json, os
from temps import D, DEB as R, E, T, parle, w
os.makedirs('/tmp/app', exist_ok=True)
W = {'white': True, 'hairOnWhite': True}
def P(nom, jacket, hair, x, **k):
    d = {'nom': nom, 'o': dict({'jacket': jacket, 'pants': k.pop('pants', '#3a5088')}, **hair), 'x': x, 'opts': W, 'graine': k.pop('graine', len(nom) * 7 % 31 + 1), 'tient': [None, None]}; d.update(k); return d
hero = lambda **k: P('hero', '#2f9e4a', {'hair': '#3a2416'}, {'strings': '#eafff0'}, graine=1, **k)
theo = lambda **k: P('theo', '#ff8a3a', {'hat': 'cap', 'cap': '#3f7ac8'}, {'strings': '#ffffff'}, graine=17, pants='#4a4468', **k)
lea = lambda **k: P('lea', '#ff5a9a', {'hair': '#7a3c1c'}, {'longHair': True, 'lashes': True, 'barrette': '#ffd23a', 'pearls': True}, graine=3, pants='#3a3a62', **k)
pere = lambda **k: P('pere', '#c8643a', {'hair': '#7a7084'}, {'cardigan': True, 'mustache': '#7a7084', 'wrinkles': True}, graine=6, pants='#4a4468', **k)
def ecrire(n, persos, ech=2, marge=330): json.dump({'fps': 24, 'duree': D, 'echelle': ech, 'marge': marge, 'persos': persos}, open(f'/tmp/app/p_{n}.json', 'w'))
TEL, VIDE = [None, 'tel'], [None, None]
ecrire('P', [
  pere(mode='sit', parle=parle(8, 10, 14), tient_t=[[0, TEL], [R['p4'], [None, 'argent']], [R['p5'], VIDE], [R['s1'], TEL], [R['d1'], VIDE], [R['v3'], TEL]],
    geste=[[0, ['repos', 'gobelet']], [R['a1'], ['coeur', 'gobelet']], [R['p1'], ['repos', 'gobelet']], [R['p2'], ['joue', 'gobelet']], [R['p3'], ['paume', 'gobelet']], [R['p4'], ['paume', 'gobelet']], [R['p5'], 'hausse'], [R['p6'], ['repos', 'gratte']],
           [R['s1'], ['repos', 'gobelet']], [R['s2'], ['menton', 'gobelet']], [R['s3'], ['coeur', 'gobelet']], [w(11, 'reposé'), ['repos', 'lit']], [R['d1'], ['repos', 'coeur']], [R['p7'], ['paume', 'gratte']], [R['p8'], 'frotte'], [R['p9'], ['repos', 'coeur']], [R['v1'], 'victoire'], [R['v3'], ['repos', 'gobelet']], [R['q2'], ['coeur', 'gobelet']]],
    expr=[[0, 'triste'], [R['p1'], 'triste'], [R['p2'], 'shock'], [R['p2'] + .45, 'laugh'], [R['p3'], 'nervous'], [R['p4'], 'think'], [R['p5'], 'smile'], [R['p6'], 'triste'], [R['s1'], 'smile'], [R['s2'], 'nervous'], [R['s3'], 'triste'], [R['p7'], 'nervous'], [R['p8'], 'smile'], [R['p9'], 'triste'], [R['v1'], 'laugh'], [R['v3'], 'triste']]),
])
ecrire('U', [
  hero(parle=parle(5), tient_t=[[0, VIDE], [R['l3'], TEL]],
    geste=[[0, 'joues'], [T[1], ['repos', 'salut']], [T[2], 'joues'], [R['t5'], 'mains_bouche'], [R['l3'], ['repos', 'telephone']], [R['h1'], ['victoire', 'poing']]], expr=[[0, 'shock'], [T[1], 'smile'], [T[2], 'shock'], [R['t5'], 'laugh'], [R['l3'], 'nervous'], [R['h1'], 'laugh']]),
  theo(parle=parle(2), tient_t=[[0, VIDE], [T[2] - .05, [None, 'pigeon']]], geste=[[0, 'coucou'], [T[2], ['hanche', [.42, .22, .34, -.16]]], [R['t4'], ['victoire', [.40, .20, .30, -.22]]], [R['t5'], ['pointe', [.42, .22, .34, -.16]]]], expr=[[0, 'grin'], [T[2], 'laugh'], [R['t5'], 'grin']]),
])
ecrire('S', [
  lea(parle=parle(4), tient_t=[[0, TEL]], geste=[[0, ['repos', 'gobelet']], [R['l2'], ['menton', 'gobelet']], [R['i_lea'], ['salut', 'gobelet']], [R['l5'], ['victoire', 'gobelet']], [R['l6'], ['coeur', 'gobelet']]], expr=[[0, 'triste'], [R['l1'], 'sad'], [R['i_lea'], 'grin'], [R['l5'], 'laugh'], [R['l6'], 'content'], [R['l7'], 'smile']]),
  P('ami1', '#3f8cff', {'hair': '#e8a53a'}, {'strings': '#ffffff'}, graine=9, geste=[[0, 'danse']], expr=[[0, 'laugh']], rythme=112),
  P('ami2', '#8a5ad8', {'hair': '#2a1812'}, {'pigtails': True, 'lashes': True}, graine=21, geste=[[0, 'danse']], expr=[[0, 'grin']], rythme=112),
])
ecrire('G', [
  hero(parle=parle(7, 9, 13), marche=3.0, marche_t=[[R['g0'], R['i_liste']]], tient_t=[[0, TEL], [R['g1'], VIDE]],
    geste=[[0, ['repos', 'telephone']], [R['h2'], ['menton', 'telephone']], [R['h3'], ['joue', 'telephone']], [R['h4'], ['paume', 'telephone']], [R['h5'], ['hausse', 'telephone']], [R['h6'], ['coeur', 'telephone']], [R['h7'], ['bouche', 'telephone']], [R['h8'], ['coeur', 'telephone']], [R['g1'], 'repos'], [R['g3'], 'joues'], [R['g4'], 'gratte'], [R['v0'], ['repos', 'victoire']], [R['v2'], ['repos', 'salut']]],
    expr=[[0, 'smile'], [R['h2'], 'nervous'], [R['h3'], 'scared'], [R['h4'], 'smile'], [R['h5'], 'think'], [R['h6'], 'triste'], [R['h7'], 'shock'], [R['h7'] + .6, 'triste'], [R['g1'], 'shock'], [R['g3'], 'scared'], [R['g4'], 'nervous'], [R['v0'], 'smile'], [R['v2'], 'smile']]),
  lea(geste=[[0, 'coucou'], [R['g5'], ['coeur', 'salut']], [R['v2'], ['tend', 'coeur']]], expr=[[0, 'smile'], [R['g5'], 'grin'], [R['v2'], 'content']]),
])
CAP = {'hat': 'cap', 'cap': '#1a3a8a'}
ecrire('G2', [
  P('x_agent', '#1f3f8a', CAP, {'topStyle': 'zip'}, geste=[[0, 'mains_hanches'], [R['g1'], 'pointe']], expr=[[0, 'smile']]),
  P('x_marche1', '#d0583a', {'hair': '#3a2416'}, {'topStyle': 'puffer'}, marche=1.6, tient=[None, 'valise'], bras_d=[[0, 'porte']], expr=[[0, 'neutral']]),
  P('x_marche2', '#3a7ad0', {'hair': '#e0b050'}, {'bun': True, 'lashes': True}, marche=1.7, tient=['sac', None], bras_g=[[0, 'porte']], expr=[[0, 'smile']]),
  P('x_couple1', '#e0b040', {'hair': '#a0522d'}, {}, tient=['valise', None], bras_g=[[0, 'porte']], bras_d=[[0, 'salut']], expr=[[0, 'grin']]),
  P('x_couple2', '#7a4ad0', {'hair': '#1a1410'}, {'hairStyle': 'bob', 'lashes': True}, geste=[[0, 'coeur']], expr=[[0, 'content']]),
], 1, 250)
