# Persos (cartes 2D façon TOI) : /tmp/min/p_S.json (salon), p_G.json (perron), p_K.json (cuisine)
import json, os
from temps import D, DEB as R, E, FIN, T, parle, w
os.makedirs('/tmp/min', exist_ok=True)
W = {'white': True, 'hairOnWhite': True}
def P(nom, jacket, hair, x, **k):
    d = {'nom': nom, 'o': dict({'jacket': jacket, 'pants': k.pop('pants', '#3a5088')}, **hair), 'x': x, 'opts': W, 'graine': k.pop('graine', len(nom) * 7 % 31 + 1), 'tient': [None, None]}; d.update(k); return d
hero = lambda nom='hero', **k: P(nom, '#2f9e4a', {'hair': '#3a2416'}, {'strings': '#eafff0'}, graine=1, **k)
theo = lambda nom='theo', **k: P(nom, '#7a3fb8', {'hair': '#d8a03a'}, {'strings': '#efe0ff'}, graine=17, pants='#2f3a5a', **k)
lea = lambda **k: P('lea', '#ff5a9a', {'hair': '#7a3c1c'}, {'longHair': True, 'lashes': True, 'barrette': '#ffd23a', 'strings': '#ffe6f0'}, graine=3, pants='#3a3a62', **k)
maman = lambda **k: P('maman', '#e08a3a', {'hair': '#5a3a26'}, {'longHair': True, 'lashes': True, 'cardigan': True}, graine=4, pants='#3a4a6a', **k)
def ecrire(n, persos): json.dump({'fps': 24, 'duree': D, 'echelle': 2, 'marge': 330, 'persos': persos}, open(f'/tmp/min/p_{n}.json', 'w'))
VIDE, BAS = [None, None], ['repos', 'repos']; PHOTO = [[.26, .50, -.06, .44], [.26, .50, -.06, .44]]; ECRIT = ['repos', [.44, .10, .52, -.30]]
ecrire('S', [
  hero(geste=[[0, ['repos', 'repos']], [R['a1'], 'joues'], [R['a2'], BAS]], expr=[[0, 'shock']]),
  hero('hassis', mode='sit', geste=[[0, BAS], [R['c3'], ['repos', 'paume']]], expr=[[0, 'smile'], [R['c3'], 'triste']]),
  theo(geste=[[0, ['repos', 'index_haut']]], expr=[[0, 'nervous']]),
  theo('tassis', mode='sit', parle=parle(2), tient_t=[[0, VIDE], [R['c3'], [None, 'mouchoir']]], geste=[[0, ['repos', 'hausse']], [R['c2'], ['coeur', 'hausse']], [R['c3'], ['repos', [.28, .36, -.30, -.20]]]], expr=[[0, 'laugh'], [R['c3'], 'larme']]),
  lea(geste=[[0, ['repos', 'coeur']]], expr=[[0, 'triste']]), maman(geste=[[0, ['repos', 'repos']]], expr=[[0, 'smile']])])
ecrire('G', [
  lea(parle=parle(4), geste=[[0, PHOTO], [R['e3'], ['frotte', PHOTO[1]]], [R['v3'], PHOTO]], expr=[[0, 'smile'], [R['e1'], 'smile'], [R['e2'], 'laugh'], [R['e3'], 'larme'], [R['v3'], 'larme']]),
  hero(geste=[[0, ['repos', 'gratte']], [R['e1'], BAS]], expr=[[0, 'nervous'], [R['d2'], 'triste']])])
ecrire('K', [
  maman(parle=parle(8, 10), tient_t=[[0, [None, 'feutre']], [R['i1'], VIDE], [R['l1'], [None, 'feutre']], [R['v1'], [None, 'assiettes']], [R['z'], [None, 'feutre']]], geste=[[0, ECRIT], [R['i1'], ['repos', 'coeur']], [R['i2'], ['coeur', 'repos']], [R['k1'], ['repos', 'hausse']], [R['l1'], ECRIT], [R['v1'], ['tend', 'tend']], [R['z'], ECRIT]],
        expr=[[0, 'neutral'], [R['i1'], 'smile'], [R['i2'], 'content'], [R['k1'], 'smile'], [R['l1'], 'nervous'], [R['m1'], 'larme'], [R['v1'], 'smile'], [R['z'], 'larme']]),
  hero(parle=parle(7, 9), geste=[[0, BAS], [R['h1'], ['repos', 'paume']], [R['j1'], ['repos', 'coeur']], [R['n1'], BAS]], expr=[[0, 'triste'], [R['j1'], 'larme'], [R['n1'], 'larme'], [R['z'], 'triste']])])
