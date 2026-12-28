# Persos (cartes 2D façon TOI) : /tmp/vitesse/p_{B,A,G}.json
import json, os
from temps import D, DEB as R, E, T, parle, w
os.makedirs('/tmp/vitesse', exist_ok=True)
W = {'white': True, 'hairOnWhite': True}
ECRIT = [[.20, .42, -.02, .16], [.26, .40, -.16, .14]]     # penché sur sa copie, les mains au-dessus du pupitre
MONTRE = [[.26, .40, -.34, .02], [.20, .44, -.30, .16]]    # regarde sa montre
def P(nom, jacket, hair, x, **k):
    d = {'nom': nom, 'o': dict({'jacket': jacket, 'pants': k.pop('pants', '#3a5088')}, **hair), 'x': x, 'opts': W, 'graine': k.pop('graine', len(nom) * 7 % 31 + 1), 'tient': [None, None]}; d.update(k); return d
hero = lambda **k: P('hero', '#2f9a5a', {'hair': '#3a2416'}, {'strings': '#eafff0'}, graine=1, **k)
theo = lambda **k: P('theo', '#ff8a3a', {'hat': 'cap', 'cap': '#3f7ac8'}, {'strings': '#ffffff'}, graine=17, pants='#4a4468', **k)
sofia = lambda **k: P('sofia', '#e8405a', {'hair': '#241a2e'}, {'longHair': True, 'lashes': True, 'neckScarf': '#ffd23a'}, graine=3, pants='#3a3a62', **k)
def ecrire(n, persos): json.dump({'fps': 24, 'duree': D, 'echelle': 2, 'marge': 330, 'persos': persos}, open(f'/tmp/vitesse/p_{n}.json', 'w'))
ecrire('B', [
  hero(tient_t=[[0, [None, None]], [R['b2'], [None, 'pain']]], geste=[[0, ['hanche', 'salut']], [R['a1'], 'v'], [T[1], 'reflechit'], [R['h2'], 'index_haut'], [R['h3'], 'mains_hanches'], [T[2], 'pouce'], [R['t2'], 'victoire'], [T[3], ['repos', 'tend']], [R['b2'], ['repos', 'poing']]],
       expr=[[0, 'grin'], [T[1], 'think'], [R['h2'], 'grin'], [T[2], 'smile'], [R['t2'], 'laugh'], [T[3], 'smile'], [R['b2'], 'grin']], jambes=[[0, 'fier'], [T[2], 'effort'], [R['t2'], 'fier']]),
  theo(parle=parle(0), geste=[[0, 'joues'], [R['a1'], 'pointe'], [w(0, 'seconde'), 'hausse'], [T[1], 'gratte'], [T[2], 'joues'], [T[3], 'mains_bouche'], [R['b4'], 'hausse']], expr=[[0, 'shock'], [T[1], 'think'], [T[2], 'shock'], [R['b4'], 'shock']]),
  P('boul', '#fff6ea', {'hair': '#c8783a'}, {'topStyle': 'shirt', 'bun': True, 'lashes': True, 'neckScarf': '#e8503a'}, pants='#3a3a52', graine=7, parle=parle(3), tient_t=[[0, [None, None]], [T[3], [None, 'billet']], [R['b3'], [None, None]]],
    geste=[[0, 'coucou'], [T[3], ['repos', 'tend']], [R['b2'], ['tend', 'poing']], [R['b3'], 'joues'], [R['b4'], 'visiere'], [w(3, 'où') - .05, 'hausse']], expr=[[0, 'smile'], [T[3], 'smile'], [R['b2'], 'shock'], [R['b4'], 'think'], [w(3, 'où') - .05, 'shock']]),
])
ecrire('A', [
  hero(parle=parle(6), joue=[[R['c2'], R['c3'] + .35]], tient_t=[[0, [None, 'pen']], [R['c3'] + .35, [None, None]]], geste=[[0, ECRIT], [R['c3'] + .35, 'victoire'], [T[5], 'mains_hanches'], [T[6], ['repos', 'index_haut']], [R['e2'], 'v'], [T[7], 'mains_hanches'], [R['f2'], 'hausse']],
       expr=[[0, 'think'], [R['c2'], 'angry'], [R['c3'] + .35, 'laugh'], [T[5], 'grin'], [T[7], 'content'], [R['f2'], 'shock'], [R['f3'], 'grin']]),
  sofia(parle=parle(7), geste=[[0, ECRIT], [R['c3'], 'menton'], [T[5], 'mains_bouche'], [T[6], 'reflechit'], [T[7], 'pointe'], [R['f3'], 'hausse']], expr=[[0, 'think'], [R['c3'], 'shock'], [T[6], 'think'], [T[7], 'laugh'], [R['f3'], 'grin']]),
  P('prof', '#4a6ab8', {'hair': '#8a8a96'}, {'topStyle': 'shirt', 'glasses': True, 'mustache': '#8a8a96'}, pants='#3a3a52', graine=4, parle=parle(5), geste=[[0, 'bras_croises'], [T[5], 'joues'], [R['d2'], MONTRE], [w(5, 'deux') - .05, 'v']], expr=[[0, 'neutral'], [T[5], 'shock'], [R['d2'], 'think'], [w(5, 'deux') - .05, 'shock']]),
  P('e1', '#ffc21e', {'hair': '#1f1a2a'}, {'topStyle': 'zip', 'glasses': True}, graine=9, geste=[[0, ECRIT], [R['c3'], 'joues'], [T[6], 'mains_bouche']], expr=[[0, 'think'], [R['c3'], 'shock']]),
  P('e2', '#e84a8a', {'hair': '#e0b050'}, {'longHair': True, 'lashes': True}, graine=12, geste=[[0, 'menton'], [R['c3'], 'mains_bouche'], [T[6], 'facepalm']], expr=[[0, 'tired'], [R['c3'], 'shock'], [T[6], 'tired']]),
  P('e3', '#3f8cff', {'hair': '#5a2f1a'}, {'curls': True, 'topStyle': 'sweater'}, graine=6, geste=[[0, 'gratte'], [R['c3'], 'joues'], [T[6], 'supplie']], expr=[[0, 'nervous'], [R['c3'], 'shock'], [T[6], 'nervous']]),
])
ecrire('G', [
  hero(parle=parle(12), tient_t=[[0, [None, 'basket']], [R['i1'] + .15, [None, None]]], geste=[[0, ['hanche', [.30, .30, .10, .20]]], [R['g2'], ['repos', 'tend']], [R['g3'], ['danse_a', 'bras_haut']], [R['i2'], 'v'], [T[10], 'mains_hanches'], [R['j2'], 'gratte'], [T[11], ['danse_a', 'tend']], [R['l1'], ['danse_a', 'tend']], [R['l2'], 'supplie'], [R['v1'], 'victoire'], [R['v3'], 'gratte'], [R['v5'], 'supplie']],
       expr=[[0, 'grin'], [R['g3'], 'laugh'], [R['i2'], 'grin'], [R['j2'], 'think'], [T[11], 'shock'], [R['k3'], 'scared'], [T[12], 'pained'], [R['l2'], 'cry'], [R['v1'], 'laugh'], [R['v3'], 'nervous'], [R['v5'], 'nervous']], jambes=[[0, 'penche'], [R['g2'], 'effort'], [R['g3'], 'saute'], [R['i2'], 'fier'], [T[11], 'effort'], [R['v1'], 'fier'], [R['v3'], 'droit']]),
  theo(parle=parle(9), geste=[[0, 'mains_hanches'], [R['g2'], 'visiere'], [T[9], 'joues'], [R['i2'] + .1, 'hausse'], [T[10], 'mains_bouche'], [T[11], 'joues'], [R['l2'], 'mains_bouche'], [R['v1'], 'joues'], [R['v4'], ['danse_a', 'danse_b']], [R['v5'], 'hausse']], expr=[[0, 'smile'], [R['g2'], 'shock'], [T[10], 'shock'], [R['l2'], 'laugh'], [R['v1'], 'shock'], [R['v4'], 'scared'], [R['v5'], 'shock']]),
  sofia(parle=parle(10), geste=[[0, 'bras_croises'], [T[10], ['repos', 'pouce']], [R['j2'], ['hanche', 'coeur']], [R['j3'], ['hanche', 'pointe']], [T[12], 'bras_croises'], [R['l2'], 'mains_hanches'], [R['v1'], 'bras_croises'], [R['v3'], ['hanche', 'index_haut']], [R['v4'], ['hanche', 'pointe']], [R['v5'], 'coucou']],
        expr=[[0, 'neutral'], [T[10], 'grin'], [R['j2'], 'smile'], [R['j3'], 'grin'], [R['l2'], 'laugh'], [R['v1'], 'think'], [R['v3'], 'grin'], [R['v5'], 'laugh']]),
])
