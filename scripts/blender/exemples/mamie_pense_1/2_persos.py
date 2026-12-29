# Persos (cartes 2D façon TOI) : /tmp/mpe/p_{J,A,K,H}.json. Mamie PENSE la bouche fermée (jamais de « parle » sur ses pensées) et elle sourit toujours.
import json, os
from temps import D, DEB as R, E, FIN, T, parle, w
os.makedirs('/tmp/mpe', exist_ok=True)
W = {'white': True, 'hairOnWhite': True}
def P(nom, jacket, hair, x, **k):
    d = {'nom': nom, 'o': dict({'jacket': jacket, 'pants': k.pop('pants', '#3a5088')}, **hair), 'x': x, 'opts': W, 'graine': k.pop('graine', len(nom) * 7 % 31 + 1), 'tient': [None, None]}; d.update(k); return d
hero = lambda nom='hero', **k: P(nom, '#2f9e4a', {'hair': '#3a2416'}, {'strings': '#eafff0'}, graine=1, **k)
manteau = lambda nom='hm', **k: P(nom, '#f2a81e', {'hair': '#3a2416'}, {'topStyle': 'manteau', 'inner': '#2f9e4a', 'fermes': 4}, graine=1, **k)
mamie = lambda nom='mamie', **k: P(nom, '#a85aa0', {'hair': '#e2e2ea'}, {'bun': True, 'glasses': True, 'wrinkles': True, 'cardigan': True, 'lashes': True}, graine=5, pants='#4a4468', **k)
josiane = lambda **k: P('josiane', '#2f8fa8', {'hair': '#f0a048'}, {'curls': True, 'lashes': True, 'wrinkles': True, 'cardigan': True, 'top': '#ffe08a'}, graine=9, pants='#5a3a62', **k)
def ecrire(n, persos): json.dump({'fps': 24, 'duree': D, 'echelle': 2, 'marge': 330, 'persos': persos}, open(f'/tmp/mpe/p_{n}.json', 'w'))
VIDE, BAS = [None, None], ['repos', 'repos']; GAT = [[.24, .50, .06, .40], [.24, .50, .06, .40]]; VERRES = ['gobelet', 'gobelet']; JOINT = [[.20, .46, -.16, .50], [.20, .46, -.40, .46]]
ecrire('J', [
  mamie(parle=parle(19), tient_t=[[0, [None, 'gateau']], [R['j1'], ['sirop', 'sirop']], [R['j7'], VIDE]], geste=[[0, ['repos', [.22, .46, -.26, .28]]], [R['j1'], VERRES], [R['j7'], JOINT]],
        expr=[[0, 'grin'], [R['j1'], 'content'], [R['j4'], 'brave'], [R['j7'], 'triste']], marche=1.6, marche_t=[[R['j1'], R['j2']]]),
  hero(parle=parle(20), tient=[None, 'tel'], geste=[[0, ['repos', 'telephone']], [R['j5'], ['repos', 'telephone']]], expr=[[0, 'smile'], [R['j4'], 'neutral'], [R['j5'], 'smile']])])
ecrire('A', [
  mamie(parle=parle(2), tient_t=[[0, ['courses', None]]], geste=[[0, ['porte', 'salut']], [R['c1'], ['porte', 'hausse']], [R['c3'], ['porte', 'repos']]], expr=[[0, 'content'], [R['c1'], 'laugh'], [R['c3'], 'content']]),
  josiane(geste=[[0, ['repos', 'salut']], [R['c2'], [[.40, -.10, .30, -.66], 'hanche']], [R['c4'], [[.40, -.10, .30, -.66], 'hanche']]], expr=[[0, 'content'], [R['c2'], 'grin']]),
  hero(geste=[[0, 'cache_tete'], [R['b3'], BAS], [R['c4'], ['repos', [.24, .40, -.30, -.22]]]], expr=[[0, 'laugh'], [R['b3'], 'smile'], [R['c4'], 'laugh']]),
  P('f1', '#3f8cff', {'hair': '#2a1a14'}, {'topStyle': 'zip'}, graine=6, tient=['pain', None], geste=[[0, ['porte', 'repos']]], expr=[[0, 'content']]),
  P('f2', '#ff7a4a', {'hair': '#7a3c1c'}, {'longHair': True, 'lashes': True, 'topStyle': 'sweater'}, graine=11, tient=[None, 'courses'], geste=[[0, ['repos', 'porte']]], expr=[[0, 'neutral']]),
  P('f3', '#4ab07a', {'hair': '#c8c8d4'}, {'mustache': '#c8c8d4', 'glasses': True, 'wrinkles': True, 'topStyle': 'shirt'}, graine=14, geste=[[0, ['dos', 'dos']]], expr=[[0, 'neutral']]),
  P('f4', '#ffd23a', {'hair': '#1f1a2a'}, {'curls': True, 'topStyle': 'sweater'}, graine=18, geste=[[0, ['repos', 'gratte']]], expr=[[0, 'nervous']])])
ecrire('K', [
  mamie(parle=parle(6, 10), tient_t=[[0, VIDE]], geste=[[0, ['repos', 'tend']], [R['d3'], ['repos', 'hausse']], [R['d4'], JOINT], [R['e3'], BAS], [R['f1'], ['repos', 'salut']], [R['f2'], JOINT], [R['h3'], ['repos', 'tend']]],
        expr=[[0, 'content'], [R['f2'], 'brave'], [R['h3'], 'content']]),
  hero(parle=parle(5, 9), geste=[[0, BAS], [R['d2'], [[.30, .40, .42, .10], [.30, .40, .42, .10]]], [R['d6'], ['joue', 'joue']], [R['e1'], ['repos', 'coeur']], [R['e3'], ['repos', 'gratte']], [R['e4'], ['repos', 'salut']]],
       expr=[[0, 'smile'], [R['d2'], 'nervous'], [R['d6'], 'shock'], [R['e1'], 'laugh'], [R['e3'], 'nervous'], [R['e4'], 'smile']])])
CT = [[.20, .46, -.70, .36], [.24, .46, .60, .40]]   # ses deux mains sur le manteau
ecrire('H', [
  mamie(parle=parle(16, 24), geste=[[0, JOINT], [R['h2'], [[.30, .30, .10, -.36], 'repos']], [R['h4'], ['repos', 'salut']], [R['i1'], JOINT], [R['i2'], ['repos', 'hausse']], [R['i3'], JOINT], [R['k1'], CT], [R['k3'], JOINT], [R['l1'], ['repos', [.30, .26, .66, .02]]], [R['m1'], JOINT]],
        tient_t=[[0, VIDE], [R['h2'], ['combine', None]], [R['h4'], VIDE]],
        expr=[[0, 'content'], [R['g4'], 'brave'], [R['h2'], 'content'], [R['i1'], 'brave'], [R['i2'], 'content'], [R['i3'], 'brave'], [R['k1'], 'content'], [R['k3'], 'brave'], [R['k6'], 'triste'], [R['l1'], 'brave'], [R['v1'], 'content'], [R['z'], 'brave']]),
  hero(parle=parle(15), geste=[[0, ['repos', [.36, .30, .66, .34]]], [R['g2'], BAS], [R['g5'], ['repos', 'coeur']], [R['h1'], ['repos', 'joue']], [R['i1'], ['repos', [.30, .40, .42, .14]]]],
       expr=[[0, 'smile'], [R['g2'], 'shock'], [R['g5'], 'shock'], [R['h1'], 'nervous'], [R['i1'], 'nervous']]),
  manteau(x_t=[[0, {'fermes': 1}], [R['k1'] + .75, {'fermes': 2}], [R['k2'] + .30, {'fermes': 3}], [R['k3'] + .5, {'fermes': 4}]], geste=[[0, BAS], [R['l2'], ['repos', 'coeur']], [R['v1'], ['repos', [.40, .10, .56, -.42]]], [R['v2'], ['repos', 'salut']], [R['z'], ['repos', 'coeur']]],
          expr=[[0, 'content'], [R['k3'], 'triste'], [R['l2'], 'larme'], [R['m2'], 'triste'], [R['v1'], 'brave'], [R['v2'], 'grin'], [R['z'], 'larme']])])
