# Persos (cartes 2D façon TOI) : /tmp/ouv/p_M.json
import json, os
from temps import CLIC, D, DEB as R, E, FIN, T, parle, w
os.makedirs('/tmp/ouv', exist_ok=True)
W = {'white': True, 'hairOnWhite': True}
def P(nom, jacket, hair, x, **k):
    d = {'nom': nom, 'o': dict({'jacket': jacket, 'pants': k.pop('pants', '#3a5088')}, **hair), 'x': x, 'opts': W, 'graine': k.pop('graine', len(nom) * 7 % 31 + 1), 'tient': [None, None]}; d.update(k); return d
hero = lambda nom='hero', **k: P(nom, '#2f9e4a', {'hair': '#3a2416'}, {'strings': '#eafff0'}, graine=1, **k)
papa = lambda nom='papa', c='#d9963a', st='puffer', **k: P(nom, c, {'hair': '#4a3626'}, {'topStyle': st, 'mustache': '#4a3626'}, graine=6, pants='#4a4468', **k)   # manteau camel ; sur l'écran : la photo, en chemise
def ecrire(n, persos): json.dump({'fps': 24, 'duree': D, 'echelle': 2, 'marge': 330, 'persos': persos}, open(f'/tmp/ouv/p_{n}.json', 'w'))
VIDE, BAS = [None, None], ['repos', 'repos']; TEL = [None, 'phone']
OR = ['repos', [.58, -.10, .10, -.62]]; OR2 = [[.24, .46, .10, .30], [.58, -.10, .10, -.62]]; LIT = ['repos', [.20, .50, .08, .30]]; VITRE = [[.44, .06, .40, -.40], [.44, .06, .40, -.40]]; SAC = [[.34, .34, .34, .02], 'salut']; ENTRE = [[.42, .22, .74, .02], [.42, .22, .74, .02]]
if __name__ == '__main__':
    ecrire('M', [
      papa(parle=parle(2, 6, 8, 11, 15), tient_t=[[0, VIDE], [R['c1'], ['courses', None]], [R['e1'], VIDE]],
        geste=[[0, 'coucou'], [R['a2'], BAS], [R['c1'], SAC], [R['d1'], SAC], [R['e1'], 'coucou'], [R['f1'], BAS], [R['g1'], 'visiere'], [R['g2'], VITRE], [R['i1'], ['paume', 'paume']], [R['i2'], ['repos', 'gratte']], [R['j1'], BAS], [R['k2'], ['repos', 'menton']], [R['l1'], 'victoire'], [R['m2'], BAS], [R['p1'], VITRE], [R['p3'], VITRE], [R['q2'], 'coucou'], [R['v1'], VITRE], [R['z'], 'coucou']],
        expr=[[0, 'grin'], [R['a2'], 'smile'], [R['c1'], 'grin'], [R['d1'], 'smile'], [R['f1'], 'smile'], [R['g1'], 'think'], [R['g2'], 'nervous'], [R['i1'], 'scared'], [R['i2'], 'nervous'], [R['j1'], 'triste'], [R['k2'], 'think'], [R['l1'], 'laugh'], [R['m2'], 'smile'], [R['n1'], 'smile'], [R['p1'], 'scared'], [R['q2'], 'smile'], [R['v1'], 'nervous'], [R['z'], 'smile']]),
      hero(parle=parle(4, 7, 10), tient_t=[[0, TEL]],
        geste=[[0, OR], [R['e1'], OR2], [R['f1'], OR], [R['g2'], OR2], [R['h1'], OR2], [R['i1'], LIT], [R['j1'], LIT], [R['k1'], ['paume', [.42, .10, .72, -.06]]], [R['m2'], LIT], [R['p3'], ENTRE], [R['q1'], LIT], [R['z'], ENTRE]],
        expr=[[0, 'scared'], [R['e1'], 'nervous'], [R['f1'], 'scared'], [R['f3'], 'shock'], [R['g2'], 'shock'], [R['h1'], 'nervous'], [R['i1'], 'scared'], [R['j1'], 'nervous'], [R['j2'], 'think'], [R['k1'], 'nervous'], [R['m2'], 'shock'], [R['p3'], 'scared'], [R['q1'], 'triste'], [R['z'], 'nervous']]),
    ])
