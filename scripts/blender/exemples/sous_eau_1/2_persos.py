# Persos (cartes 2D façon TOI) : /tmp/souseau/p_{P,A,Q}.json
import json, os
from temps import D, DEB as R, E, T, parle, w
os.makedirs('/tmp/souseau', exist_ok=True)
W = {'white': True, 'hairOnWhite': True}
LIT = [[.24, .42, -.10, .22], [.24, .42, -.10, .22]]      # tient le journal à deux mains devant le buste
MONTRE = [[.26, .40, -.34, .02], [.20, .44, -.30, .16]]   # poignet levé devant les yeux, l'autre main montre la montre
NUQUE = [[.62, -.14, .36, -.74], [.62, -.14, .36, -.74]]  # mains derrière la tête, à la plage
def P(nom, jacket, hair, x, **k):
    d = {'nom': nom, 'o': dict({'jacket': jacket, 'pants': k.pop('pants', '#3a5088')}, **hair), 'x': x, 'opts': W, 'graine': k.pop('graine', len(nom) * 7 % 31 + 1), 'tient': [None, None]}; d.update(k); return d
hero = lambda nom='hero', **k: P(nom, '#2f9a5a', {'hair': '#3a2416'}, {'strings': '#eafff0'}, graine=1, **k)
def lea(nom='lea', bain=True, **k): return P(nom, '#ff5f8f', {'hair': '#8a3f1e'}, dict({'longHair': True, 'lashes': True, 'clip': '#ffd23a'}, **({'topStyle': 'sweater', 'glassesUp': True} if bain else {})), graine=3, pants='#3f5fb8', **k)
nageur = lambda **k: P('nageur', '#ff4a2e', {'hat': 'cap', 'cap': '#e8303a'}, {'topStyle': 'sweater', 'mustache': '#6a3a1a', 'stripe': '#fff6e4'}, pants='#ffd23a', graine=5, **k)
def ecrire(n, persos): json.dump({'fps': 24, 'duree': D, 'echelle': 2, 'marge': 330, 'persos': persos}, open(f'/tmp/souseau/p_{n}.json', 'w'))
ecrire('P', [
  hero(mode='sit', parle=parle(3), geste=[[0, NUQUE], [R['p3'], ['hausse', 'pouce']], [R['h1'], NUQUE], [R['h2'], 'hausse'], [R['q1'], 'v'], [R['q2'], NUQUE], [R['q3'], 'deux_pouces'], [T[3], 'coucou'], [R['r2'], 'coeur'], [R['r3'], 'pointe'], [T[4], NUQUE], [R['s2'], 'victoire'], [T[5], NUQUE], [T[6], 'hausse'], [R['u2'], 'coucou']],
       expr=[[0, 'content'], [R['p3'], 'smile'], [R['h1'], 'grin'], [R['h2'], 'smile'], [R['q2'], 'content'], [R['q3'], 'grin'], [T[3], 'smile'], [R['r3'], 'grin'], [T[4], 'content'], [R['s2'], 'laugh'], [T[5], 'content'], [R['u2'], 'grin']]),
  nageur(parle=parle(0, 6), tient_t=[[0, [None, None]], [T[5], [None, 'phone']]], geste=[[0, 'joues'], [R['p2'], 'hausse'], [R['p2'] + .3, 'supplie'], [R['p3'], 'joues'], [R['h2'], 'gratte'], [R['q3'], 'joues'], [T[4], 'mains_bouche'], [R['s2'], 'joues'], [T[5], ['repos', 'telephone']], [R['t2'], ['hanche', 'oreille']], [w(6, "J'ai") - .05, ['montre', 'oreille']]],
       expr=[[0, 'shock'], [R['p2'], 'scared'], [R['h2'], 'nervous'], [R['q3'], 'shock'], [T[5], 'think'], [R['t2'], 'grin'], [T[6], 'shock'], [w(6, "J'ai") - .05, 'laugh']]),
  lea(parle=[[w(4, 'Quarante'), E[4]]], geste=[[0, 'mains_bouche'], [R['h2'], 'joues'], [T[4], MONTRE], [w(4, 'montre') + .1, ['pointe', 'croise_b']], [R['s2'], 'victoire'], [T[5], 'mains_bouche']], expr=[[0, 'shock'], [R['h2'], 'scared'], [T[4], 'think'], [T[4] + .3, 'shock'], [R['s2'], 'laugh'], [T[5], 'grin']]),
])
ecrire('A', [
  P('prof', '#7a5ac8', {'hair': '#c8783a'}, {'topStyle': 'shirt', 'glasses': True, 'bun': True, 'lashes': True}, pants='#3a3a52', graine=4, parle=parle(8), tient_t=[[0, [None, None]], [R['b3'], ['carnet', 'pen']]],
    geste=[[0, ['montre', 'hanche']], [T[8], ['repos', 'montre']], [R['b2'], ['mains_hanches', 'pointe'][1]], [R['b3'], [[.30, .30, .34, -.04], 'tend']]], expr=[[0, 'grin'], [T[8], 'shock'], [R['b2'], 'smile'], [R['b3'], 'content']]),
  hero(parle=parle(9), geste=[[0, 'joues'], [R['a3'], 'facepalm'], [T[8], 'gratte'], [T[9], 'gratte'], [w(9, 'oui') - .05, 'hausse'], [R['c2'], 'chut'], [T[10], 'repos']], expr=[[0, 'shock'], [R['a3'], 'nervous'], [T[9], 'nervous'], [R['c2'], 'smile'], [T[10], 'shock']]),
  lea(bain=False, parle=parle(10), geste=[[0, 'menton'], [T[8], 'mains_bouche'], [T[9], 'reflechit'], [T[10], ['repos', 'chut']]], expr=[[0, 'smile'], [T[8], 'laugh'], [T[9], 'think'], [T[10], 'grin']]),
  P('e1', '#ffc21e', {'hair': '#1f1a2a'}, {'topStyle': 'zip', 'glasses': True}, graine=9, geste=[[0, 'pointe'], [R['a3'], 'hausse'], [T[8], 'mains_bouche']], expr=[[0, 'shock'], [R['a3'], 'laugh']]),
  P('e2', '#e84a8a', {'hair': '#e0b050'}, {'longHair': True, 'lashes': True}, graine=12, geste=[[0, 'joues'], [R['a3'], 'mains_bouche'], [T[8], 'coucou']], expr=[[0, 'shock'], [R['a3'], 'laugh'], [T[8], 'grin']]),
  P('e3', '#3f8cff', {'hair': '#5a2f1a'}, {'curls': True, 'topStyle': 'sweater'}, graine=6, geste=[[0, 'telephone'], [T[8], 'victoire'], [T[9], 'menton']], tient=[None, None], expr=[[0, 'grin'], [T[8], 'laugh'], [T[9], 'think']]),
  P('e4', '#38b0a8', {'hat': 'cap', 'cap': '#e8503a'}, {}, graine=20, geste=[[0, 'mains_bouche'], [T[8], 'hausse']], expr=[[0, 'shock'], [T[8], 'laugh']]),
])
ecrire('Q', [
  hero(mode='sit', geste=[[0, 'joues'], [R['d4'], 'hausse'], [T[11], 'reflechit'], [R['v3'], 'repos'], [R['v4'], 'chut'], [R['v5'], 'hausse']], expr=[[0, 'shock'], [R['d4'], 'laugh'], [T[11], 'think'], [R['v3'], 'nervous'], [R['v4'], 'grin'], [R['v5'], 'smile']]),
  lea('lea', mode='sit', parle=parle(10), geste=[[0, 'coeur'], [R['d3'], NUQUE], [R['d4'], 'coucou'], [T[11], 'coeur'], [R['v3'], 'chut'], [R['v5'], 'pointe']], expr=[[0, 'smile'], [R['d3'], 'grin'], [R['d4'], 'laugh'], [T[11], 'smile'], [R['v4'], 'content'], [R['v5'], 'grin']]),
  hero('champ', tient=[None, 'coupe_m'], geste=[[0, ['victoire', 'bras_haut']], [R['v2'], ['poing', 'bras_haut']]], expr=[[0, 'laugh'], [R['v2'], 'grin']]),
  nageur(geste=[[0, 'repos'], [R['v1'], 'victoire'], [R['v2'], 'pouce'], [R['v3'], 'visiere'], [R['v5'], 'hausse']], expr=[[0, 'smile'], [R['v1'], 'laugh'], [R['v3'], 'think'], [R['v5'], 'nervous']]),
])
