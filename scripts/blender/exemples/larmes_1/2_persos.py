# Persos (cartes 2D façon TOI) : /tmp/lar/p_S.json (canapé), p_C.json (cuisine), p_M.json (salon de coiffure), p_F.json (chez Mamie)
import json, os
from temps import D, DEB as R, E, FIN, T, parle, w
os.makedirs('/tmp/lar', exist_ok=True)
W = {'white': True, 'hairOnWhite': True}
def P(nom, jacket, hair, x, **k):
    d = {'nom': nom, 'o': dict({'jacket': jacket, 'pants': k.pop('pants', '#3a5088')}, **hair), 'x': x, 'opts': W, 'graine': k.pop('graine', len(nom) * 7 % 31 + 1), 'tient': [None, None]}; d.update(k); return d
hero = lambda nom='hero', **k: P(nom, '#2f9e4a', {'hair': '#3a2416'}, {'strings': '#eafff0'}, graine=1, **k)
theo = lambda **k: P('theo', '#7a3fb8', {'hair': '#d8a03a'}, {'strings': '#efe0ff'}, graine=17, pants='#2f3a5a', **k)
lea = lambda **k: P('lea', '#ff5a9a', {'hair': '#7a3c1c'}, {'longHair': True, 'lashes': True, 'barrette': '#ffd23a', 'strings': '#ffe6f0'}, graine=3, pants='#3a3a62', **k)
maman = lambda **k: P('maman', '#e08a3a', {'hair': '#5a3a26'}, {'longHair': True, 'lashes': True, 'cardigan': True}, graine=4, pants='#3a4a6a', **k)
mamie = lambda **k: P('mamie', '#a85aa0', {'hair': '#e2e2ea'}, {'glasses': True, 'wrinkles': True, 'cardigan': True, 'lashes': True, 'bun': True, 'chapeauFete': '#e8407a'}, graine=5, pants='#4a4468', **k)
def ecrire(n, persos): json.dump({'fps': 24, 'duree': D, 'echelle': 2, 'marge': 330, 'persos': persos}, open(f'/tmp/lar/p_{n}.json', 'w'))
VIDE, BAS = [None, None], ['repos', 'repos']; TEL = [.34, .44, .10, .02]
ecrire('S', [
  lea(mode='sit', parle=parle(4), tient_t=[[0, [None, 'mouchoir']], [R['d1'], [None, 'phone']], [R['e1'], VIDE], [R['f1'], ['mouchoir', 'mouchoir']]], geste=[[0, ['repos', [.30, .34, .16, -.02]]], [R['a2'], ['repos', 'repos']], [R['a3'], ['joue', [.30, .34, .16, -.02]]], [R['d1'], ['repos', TEL]], [R['e1'], 'joues'], [R['e2'], 'hausse'], [R['f1'], [[.30, .34, .16, -.02], [.30, .34, .16, -.02]]]],
      expr=[[0, 'larme'], [R['a3'], 'cry'], [R['d1'], 'grin'], [R['e1'], 'shock'], [R['e1'] + .45, 'cry'], [R['f1'], 'cry']]),
  hero(mode='sit', parle=parle(3), geste=[[0, ['repos', 'joue']], [R['a1'], 'joues'], [R['a3'], 'victoire'], [R['d1'], ['repos', 'paume']], [R['d2'], ['chut', 'repos']], [R['e2'], ['repos', 'bouche']], [R['f1'], 'joues'], [R['f2'], 'victoire'], [R['f3'], 'joues']],
      expr=[[0, 'laugh'], [R['a1'], 'grin'], [R['a3'], 'laugh'], [R['d1'], 'malin'], [R['e1'], 'grin'], [R['f1'], 'shock'], [R['f2'], 'laugh'], [R['f3'], 'grin']])])
ecrire('C', [
  theo(parle=parle(1), tient_t=[[0, ['oignon', None]]], geste=[[0, ['paume', 'joue']], [R['c1'], ['paume', 'frotte']]], expr=[[0, 'cry'], [R['c1'], 'larme']]),
  hero(geste=[[0, ['tend', 'tend']], [R['c1'], ['repos', 'index_haut']], [R['c2'], ['croise_a', 'croise_b']]], expr=[[0, 'grin'], [R['c1'], 'shock'], [R['c2'], 'annoyed']])])
ecrire('M', [
  maman(parle=parle(7), tient_t=[[0, [None, 'ciseaux']], [R['h1'], VIDE], [R['v4'], [None, 'ciseaux']]], geste=[[0, ['repos', [.34, .26, .34, -.26]]], [R['g3'], ['repos', [.30, .36, .22, .10]]], [R['h1'], ['repos', 'coeur']], [R['h2'], ['paume', 'joue']], [R['i1'], ['repos', 'joue']], [R['v4'], ['coeur', [.30, .36, .22, .10]]]],
        expr=[[0, 'triste'], [R['h1'], 'triste'], [R['h2'], 'larme'], [R['v4'], 'larme']]),
  hero(tient_t=[[0, VIDE], [R['j1'], [None, 'phone']]], geste=[[0, ['salut', 'repos']], [R['g3'], BAS], [R['i2'], ['repos', 'coeur']], [R['j1'], ['repos', TEL]], [R['j2'], ['repos', TEL]]], expr=[[0, 'smile'], [R['g3'], 'nervous'], [R['i1'], 'triste'], [R['j1'], 'nervous'], [R['j2'], 'shock']])])
ecrire('F', [
  mamie(parle=parle(10, 12), tient_t=[[0, [None, 'combine']], [R['l1'], VIDE]], geste=[[0, ['paume', [.52, .02, .16, -.52]]], [R['k2'], ['tend', [.52, .02, .16, -.52]]], [R['k3'], ['coeur', [.52, .02, .16, -.52]]], [R['l1'], BAS], [R['m1'], ['repos', 'menton']], [R['m2'], ['tend', 'tend']], [R['n1'], ['repos', 'joue']], [R['n2'], ['repos', 'joue']], [R['o2'], ['repos', 'coeur']], [R['v1'], ['joue', 'joue']], [R['v3'], ['repos', 'coeur']]],
        expr=[[0, 'laugh'], [R['k3'], 'content'], [R['l1'], 'smile'], [R['m1'], 'nervous'], [R['m2'], 'triste'], [R['n1'], 'larme'], [R['v1'], 'laugh'], [R['v3'], 'triste'], [R['z'], 'larme']]),
  hero(geste=[[0, BAS], [R['l2'], ['repos', 'frotte']], [R['n2'], BAS], [R['o1'], ['repos', 'coeur']], [R['o2'], BAS], [R['v1'], BAS], [R['v3'], ['croise_a', 'croise_b']], [R['z'], BAS]], expr=[[0, 'nervous'], [R['n2'], 'triste'], [R['o1'], 'larme'], [R['v1'], 'smile'], [R['v3'], 'triste'], [R['z'], 'larme']])])
