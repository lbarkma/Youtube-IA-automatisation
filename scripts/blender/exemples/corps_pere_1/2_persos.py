# Persos (cartes 2D façon TOI) : /tmp/cpere/p_{M,E,S}.json. « pere » = TOI dans le corps de ton père ; « toi » = ton double, celui de ce soir-là.
import json, os
from temps import D, DEB as R, E, FIN, T, parle, w
os.makedirs('/tmp/cpere', exist_ok=True)
W = {'white': True, 'hairOnWhite': True}
def P(nom, jacket, hair, x, **k):
    d = {'nom': nom, 'o': dict({'jacket': jacket, 'pants': k.pop('pants', '#3a5088')}, **hair), 'x': x, 'opts': W, 'graine': k.pop('graine', len(nom) * 7 % 31 + 1), 'tient': [None, None]}; d.update(k); return d
toi = lambda nom='toi', **k: P(nom, '#2f9e4a', {'hair': '#3a2416'}, {'strings': '#eafff0'}, graine=1, **k)
pere = lambda nom='pere', **k: P(nom, '#3f7ac8', {'hair': '#4a2e1c'}, {'topStyle': 'shirt', 'mustache': '#4a2e1c', 'wrinkles': True}, graine=6, pants='#4a4a62', **k)
def ecrire(n, persos): json.dump({'fps': 24, 'duree': D, 'echelle': 2, 'marge': 330, 'persos': persos}, open(f'/tmp/cpere/p_{n}.json', 'w'))
VIDE, BAS, JOUES = [None, None], ['repos', 'repos'], ['joue', 'joue']; ENV = [None, 'enveloppe_voyage']; TENV = ['repos', [.24, .48, -.04, .30]]; CACHE = ['repos', 'dos']; CART = [[.24, .48, -.30, .34], [.24, .48, -.36, .34]]; POINGS = ['poing_bas', 'poing_bas']
ecrire('M', [
  toi(geste=[[0, JOUES]], expr=[[0, 'shock']]), pere('refl', geste=[[0, JOUES]], expr=[[0, 'shock']]),
  pere(parle=parle(2), tient_t=[[0, VIDE], [R['d1'], [None, 'liste_papa']]],
       geste=[[0, JOUES], [R['b2'], ['repos', [.46, .20, .62, -.10]]], [R['c1'], ['repos', 'dos']], [R['c2'], ['repos', [.22, .42, -.24, .02]]], [R['d1'], ['repos', [.24, .46, .06, .20]]], [R['d4'], ['repos', [.24, .46, -.10, .26]]]],
       expr=[[0, 'shock'], [R['b2'], 'sleepy'], [R['c1'], 'nervous'], [R['c2'], 'shock'], [R['d1'], 'neutral'], [R['d4'], 'triste']])])
ecrire('E', [
  pere(parle=parle(9), tient_t=[[0, VIDE], [R['j1'], [None, 'carton']], [R['k1'], VIDE], [R['k3'], ['sac', None]]],
       geste=[[0, ['repos', 'dos']], [R['f2'], BAS], [R['f3'], ['repos', 'coeur']], [R['g1'], POINGS], [R['i1'], BAS], [R['j1'], CART], [R['k1'], ['repos', 'salut']], [R['k2'], BAS], [R['k3'], [[.24, .46, .10, .40], 'repos']]],
       expr=[[0, 'nervous'], [R['f3'], 'shock'], [R['g1'], 'angry'], [R['h2'], 'angry'], [R['i1'], 'triste'], [R['j1'], 'sad'], [R['k1'], 'smile'], [R['k2'], 'triste'], [R['k3'], 'neutral']]),
  P('chef', '#e8303a', {'hair': '#1c1c22'}, {'topStyle': 'zip', 'inner': '#ffffff', 'stubble': True}, graine=12, pants='#2f3a5a', parle=parle(5, 7), tient=['liste', None],
    geste=[[0, [[.24, .46, .10, .30], 'hausse']], [R['f2'], [[.24, .46, .10, .30], 'tend']], [R['h1'], [[.24, .46, .10, .30], 'hanche']], [R['h2'], [[.24, .46, .10, .30], [.50, .02, 1.0, -.04]]], [R['j1'], [[.24, .46, .10, .30], 'hanche']]],
    expr=[[0, 'angry'], [R['h1'], 'smirk'], [R['h2'], 'angry'], [R['j1'], 'smirk']]),
  P('c1', '#ffb21e', {'hair': '#2a1a14'}, {'topStyle': 'zip'}, graine=9, geste=[[0, ['salut', 'repos']]], expr=[[0, 'laugh']]),
  P('c2', '#8fd040', {'hair': '#c8502a'}, {'longHair': True, 'lashes': True, 'topStyle': 'sweater'}, graine=15, geste=[[0, ['repos', 'hausse']]], expr=[[0, 'grin']])])
ecrire('S', [
  pere(parle=parle(16), tient_t=[[0, VIDE], [R['s1'], ENV], [R['t2'], VIDE], [R['t3'], ENV]],
       geste=[[0, BAS], [R['a3'], ['repos', 'coeur']], [R['l1'], ['repos', 'dos']], [R['l3'], ['repos', 'gratte']], [R['l5'], JOUES], [R['n1'], ['repos', 'coeur']], [R['n2'], BAS], [R['o2'], BAS], [R['o3'], ['repos', 'coeur']], [R['p1'], CACHE], [R['s1'], TENV], [R['t2'], ['repos', 'coeur']], [R['t3'], TENV], [R['v1'], ['paume', TENV[1]]], [R['v2'], [[.36, .34, .56, .18], TENV[1]]]],
       expr=[[0, 'triste'], [R['a3'], 'larme'], [R['l1'], 'tired'], [R['l3'], 'nervous'], [R['l5'], 'shock'], [R['n1'], 'nervous'], [R['o2'], 'triste'], [R['o3'], 'larme'], [R['p1'], 'triste'], [R['q1'], 'brave'], [R['q2'], 'triste'], [R['s1'], 'nervous'], [R['s2'], 'triste'], [R['t2'], 'larme'], [R['v1'], 'brave'], [R['v2'], 'smile'], [R['z'], 'brave']]),
  toi(parle=[[R['a2'], R['a3'] - .1]] + parle(14), geste=[[0, ['repos', 'tend']], [R['n2'], ['hanche', 'repos']], [R['o1'], ['repos', 'coeur']], [R['o2'], ['repos', 'tend']], [R['p1'], BAS], [R['r1'], ['repos', [.30, .30, .70, .10]]], [R['s1'], 'bras_croises'], [R['v1'], BAS]], expr=[[0, 'angry'], [R['q2'], 'neutral'], [R['r1'], 'angry'], [R['s1'], 'angry'], [R['v1'], 'neutral'], [R['z'], 'triste']]),
  toi('assis', mode='sit', parle=parle(12), tient_t=[[0, [None, 'phone']]], geste=[[0, ['repos', 'telephone']], [R['m2'], ['hausse', 'telephone']]], expr=[[0, 'neutral'], [R['m2'], 'angry']])])
