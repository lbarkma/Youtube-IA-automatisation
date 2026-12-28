# Persos (cartes 2D façon TOI) : /tmp/jet/p_{E,P,G,C,H}.json
import json, os
from temps import D, DEB as R, E, FIN, T, parle, w
os.makedirs('/tmp/jet', exist_ok=True)
W = {'white': True, 'hairOnWhite': True}
def P(nom, jacket, hair, x, **k):
    d = {'nom': nom, 'o': dict({'jacket': jacket, 'pants': k.pop('pants', '#3a5088')}, **hair), 'x': x, 'opts': W, 'graine': k.pop('graine', len(nom) * 7 % 31 + 1), 'tient': [None, None]}; d.update(k); return d
hero = lambda nom='hero', **k: P(nom, '#2f9e4a', {'hair': '#3a2416'}, {'strings': '#eafff0'}, graine=1, **k)
theo = lambda nom='theo', x={}, **k: P(nom, '#7a3fb8', {'hair': '#d8a03a'}, {'strings': '#efe0ff', **x}, graine=17, pants='#2f3a5a', **k)
lea = lambda **k: P('lea', '#ff5a9a', {'hair': '#7a3c1c'}, {'longHair': True, 'lashes': True, 'barrette': '#ffd23a', 'strings': '#ffe6f0'}, graine=3, pants='#3a3a62', **k)
maman = lambda nom, hair='#5a3a26', x={}, **k: P(nom, '#e08a3a', {'hair': hair}, {'longHair': True, 'lashes': True, 'cardigan': True, **x}, graine=4, pants='#3a4a6a', **k)
grise = lambda **k: maman('mv', '#d4d2dc', {'wrinkles': True}, **k)   # 45 ans, elle en paraît 75
papa = lambda **k: P('papa', '#3f7ac8', {'hair': '#4a2e1c'}, {'mustache': '#4a2e1c'}, graine=6, pants='#4a4a62', **k)
def ecrire(n, persos): json.dump({'fps': 24, 'duree': D, 'echelle': 2, 'marge': 330, 'persos': persos}, open(f'/tmp/jet/p_{n}.json', 'w'))
VIDE, BAS = [None, None], ['repos', 'repos']; DEVANT = [[.20, .46, -.16, .56], [.20, .46, -.40, .50]]; CARNET = [.20, .44, -.36, .34]; VISAGE = ['repos', [.44, .06, .80, -.30]]; BOITE = [None, 'boite_repas']; LIT = [[.26, .44, -.06, .34], [.26, .44, -.06, .34]]
ecrire('E', [
  maman('mb', parle=[[.0, 1.02]], geste=[[0, ['coeur', [.40, .20, .72, -.10]]], [R['g5'], ['repos', 'coeur']]], expr=[[0, 'laugh'], [R['g5'], 'triste']]),
  maman('mm', x={'meche': '#ffffff'}, geste=[[0, ['coeur', 'joue']], [R['a3'], ['repos', 'joue']]], expr=[[0, 'shock'], [R['a3'], 'nervous']]),
  grise(parle=parle(12, 14), tient_t=[[0, BOITE], [R['k1'], VIDE]], geste=[[0, DEVANT], [R['k1'], ['coeur', 'repos']], [R['l1'], VISAGE], [R['v2'], ['repos', 'coeur']], [R['z'], VISAGE]],
        expr=[[0, 'smile'], [R['j2'], 'content'], [R['k1'], 'triste'], [R['l1'], 'smile'], [R['l2'], 'content'], [R['m1'], 'smile'], [R['m3'], 'larme'], [R['v1'], 'content'], [R['z'], 'smile']]),
  hero(parle=parle(13), tient_t=[[0, VIDE], [R['g1'], [None, 'carnet_rose']], [R['h2'], [None, 'carnet_rose']], [R['i1'], VIDE]],
       geste=[[0, 'joues'], [R['g1'], ['repos', CARNET]], [R['h2'], ['repos', CARNET]], [R['i1'], BAS], [R['k2'], ['repos', 'gratte']], [R['l1'], BAS], [R['m2'], ['repos', 'coeur']], [R['v2'], ['repos', [.40, .14, .70, -.26]]], [R['z'], ['repos', 'coeur']]],
       expr=[[0, 'shock'], [R['g1'], 'think'], [R['h2'], 'larme'], [R['i1'], 'nervous'], [R['k1'], 'smile'], [R['k2'], 'nervous'], [R['l1'], 'triste'], [R['m2'], 'larme'], [R['v2'], 'scared'], [R['z'], 'larme']]),
  hero('petit', geste=[[0, ['repos', 'coeur']]], expr=[[0, 'larme']]),
  papa(tient=['valise', None], geste=[[0, ['porte', 'repos']]], expr=[[0, 'triste']])])
ecrire('P', [
  theo(mode='sit', parle=parle(1), geste=[[0, ['coeur', 'tend']], [R['b2'], ['supplie', 'supplie']]], expr=[[0, 'content'], [R['b2'], 'laugh']]),
  theo('theo2', {'wrinkles': True, 'meche': '#ffffff'}, mode='sit', geste=[[0, ['joue', 'hausse']], [R['b4'], ['joue', 'joue']]], expr=[[0, 'shock'], [R['b4'], 'nervous']]),
  hero(mode='sit', geste=[[0, ['repos', 'joue']], [R['b3'], ['repos', 'facepalm']]], expr=[[0, 'nervous'], [R['b3'], 'triste']])])
ecrire('G', [
  hero(tient_t=[[0, VIDE], [R['f3'], [None, 'boite_repas']]], parle=parle(7), geste=[[0, ['repos', 'coeur']], [R['c3'], BAS], [R['e1'], ['repos', 'gratte']], [R['e3'], ['repos', 'gratte']], [R['f1'], BAS], [R['f3'], DEVANT]],
       expr=[[0, 'content'], [R['c3'], 'triste'], [R['e1'], 'nervous'], [R['f1'], 'nervous'], [R['f2'], 'sad'], [R['f3'], 'triste']]),
  lea(parle=parle(3, 6), tient_t=[[0, [None, 'tel']], [R['e1'], VIDE]], geste=[[0, ['frotte', 'lit']], [R['c2'], ['gratte', 'lit']], [R['e1'], ['repos', [.30, .10, .10, -.36]]]], expr=[[0, 'nervous'], [R['c2'], 'smile'], [R['e1'], 'think']]),
  grise(parle=parle(8), tient_t=[[0, BOITE], [R['f3'], VIDE]], geste=[[0, DEVANT], [R['f1'], ['repos', [.40, .22, .70, .16]]], [R['f3'], ['joue', 'repos']]], expr=[[0, 'smile'], [R['e2'], 'triste'], [R['f1'], 'smile'], [R['f2'], 'smile']], marche=2.2, marche_t=[[R['d1'], R['d2']], [R['f3'], R['g1']]])])
ecrire('C', [maman('mb', geste=[[0, ['coeur', [.40, .22, .70, .06]]]], expr=[[0, 'content']]), hero('petit', geste=[[0, 'cache_tete']], expr=[[0, 'scared']])])
ecrire('H', [maman('mb', geste=[[0, ['coeur', [.40, .22, .70, .06]]]], expr=[[0, 'content']]), hero('petit', geste=[[0, ['repos', 'coeur']]], expr=[[0, 'larme']])])
