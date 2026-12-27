# Persos (cartes 2D façon TOI) : /tmp/trahison/p_{A,C,F}.json
import json, os
from temps import D, DEB as R, E, T, parle, w
os.makedirs('/tmp/trahison', exist_ok=True)
W = {'white': True, 'hairOnWhite': True}
def P(nom, jacket, hair, x, **k):
    d = {'nom': nom, 'o': dict({'jacket': jacket, 'pants': k.pop('pants', '#3a5088')}, **hair), 'x': x, 'opts': W, 'graine': k.pop('graine', len(nom) * 7 % 31 + 1), 'tient': [None, None]}; d.update(k); return d
hero = lambda **k: P('hero', '#2f9a5a', {'hair': '#3a2416'}, {'strings': '#eafff0'}, graine=1, **k)
theo = lambda **k: P('theo', '#ff8a3a', {'hat': 'cap', 'cap': '#3f7ac8'}, {'strings': '#ffffff'}, graine=17, pants='#4a4468', **k)
lea = lambda **k: P('lea', '#ff5a9a', {'hair': '#7a3c1c'}, {'longHair': True, 'lashes': True, 'barrette': '#ffd23a', 'strings': '#ffe6f0'}, graine=3, pants='#3a3a62', **k)
def ecrire(n, persos): json.dump({'fps': 24, 'duree': D, 'echelle': 2, 'marge': 330, 'persos': persos}, open(f'/tmp/trahison/p_{n}.json', 'w'))
ecrire('A', [
  hero(parle=parle(9, 12), geste=[[0, 'bras_croises'], [R['a1'], ['repos', 'menton']], [T[1], 'gratte'], [R['h2'], 'reflechit'], [R['h3'], 'joues'], [T[2], 'joues'], [T[3], 'facepalm'], [T[7], 'mains_bouche'], [R['d4'], 'joues'], [T[8], 'reflechit'], [T[9], 'victoire'], [w(9, 'Elle') - .05, 'coeur'], [T[10], 'joues'], [T[11], ['repos', 'repos']], [R['g2'], 'gratte'], [T[12], ['poing', 'pointe']], [R['g4'], 'hausse']],
       expr=[[0, 'think'], [T[1], 'think'], [R['h3'], 'shock'], [T[3], 'pained'], [T[7], 'scared'], [T[8], 'smile'], [T[9], 'laugh'], [T[10], 'shock'], [T[11], 'nervous'], [T[12], 'angry'], [R['g4'], 'shock']]),
  theo(parle=parle(0, 3), geste=[[0, ['repos', 'coeur']], [w(0, 'trahir') - .05, 'joues'], [R['a1'], ['coeur', 'v']], [T[1], 'mains_hanches'], [R['h2'], 'pouce'], [T[2], 'coucou'], [R['b2'], 'hausse'], [T[3], ['repos', 'bouche']], [w(3, 'espèces') - .1, ['repos', 'tend']], [T[8], 'gratte'], [T[11], 'coucou']],
       expr=[[0, 'shock'], [R['a1'], 'grin'], [T[1], 'smile'], [T[2], 'grin'], [R['b2'], 'nervous'], [T[3], 'think'], [w(3, 'espèces') - .1, 'grin'], [T[8], 'smile']]),
  lea(parle=parle(11), geste=[[0, 'menton'], [T[8], 'coucou'], [R['e2'], ['hanche', 'coeur']], [T[10], 'gratte'], [R['f2'], 'joues'], [T[11], ['repos', 'bouche']], [R['g2'], ['repos', 'pointe']], [T[12], 'hausse']], expr=[[0, 'smile'], [T[8], 'content'], [R['f1'], 'nervous'], [R['f2'], 'shock'], [T[11], 'nervous'], [T[12], 'sad']]),
  P('prof', '#4a6ab8', {'hair': '#8a8a96'}, {'topStyle': 'shirt', 'glasses': True, 'mustache': '#8a8a96'}, pants='#3a3a52', graine=4, parle=parle(7), geste=[[0, 'bras_croises'], [T[7], 'index_haut'], [R['d3'], ['hanche', 'pointe']], [R['d4'], 'mains_hanches']], expr=[[0, 'neutral'], [T[6], 'smile'], [T[7], 'grin'], [R['d4'], 'laugh']]),
])
ecrire('C', [
  P('soeur', '#ffc21e', {'hair': '#3a2416'}, {'pigtails': True, 'lashes': True}, pants='#7a4ab0', graine=11, taille=.72, parle=parle(5), tient_t=[[0, [None, 'bonbon']]], geste=[[0, ['hanche', 'tend']], [R['c2'], ['hanche', 'salut']], [T[5], ['bras_haut', 'poing']], [R['c4'], ['pointe', 'poing']], [R['c5'], ['hanche', 'poing']]], expr=[[0, 'grin'], [T[5], 'laugh'], [R['c4'], 'grin']]),
  hero(geste=[[0, 'supplie'], [T[5], 'mains_bouche'], [R['c4'], 'joues'], [R['c5'], 'facepalm']], expr=[[0, 'nervous'], [T[5], 'scared'], [R['c4'], 'shock'], [R['c5'], 'pained']]),
])
ecrire('F', [
  theo(tient_t=[[0, [None, None]], [R['k2'], [None, 'console']], [R['k3'], [None, None]], [R['k4'], [None, 'portefeuille']], [R['m2'], [None, None]], [R['v3'], [None, 'cadeau']]], geste=[[0, 'coucou'], [R['k2'], ['gobelet', 'gobelet']], [R['k3'], 'victoire'], [R['k4'], ['coeur', 'gobelet']], [R['k5'], ['hanche', 'gobelet']], [T[14], ['repos', 'repos']], [R['m2'], 'coeur'], [T[15], 'coucou'], [R['v3'], ['salut', 'gobelet']], [T[17], ['hanche', 'gobelet']]],
       expr=[[0, 'smile'], [R['k2'], 'sad'], [R['k3'], 'laugh'], [R['k4'], 'nervous'], [R['k5'], 'sad'], [T[14], 'smile'], [R['m2'], 'content'], [R['v3'], 'laugh'], [T[17], 'smile']]),
  lea(parle=parle(15), tient_t=[[0, [None, None]], [T[15], [None, 'cine']]], geste=[[0, ['repos', 'repos']], [T[15], ['hanche', 'gobelet']], [R['n2'], ['hanche', 'tend']], [R['n3'], ['hanche', 'gobelet']], [T[16], ['salut', 'gobelet']], [T[17], ['hanche', 'tend']]], expr=[[0, 'smile'], [T[15], 'grin'], [R['n3'], 'content'], [T[16], 'smile']]),
  hero(geste=[[0, ['repos', 'repos']], [T[15], 'joues'], [R['n3'], 'gratte'], [T[16], 'hausse'], [R['v3'], 'gratte'], [T[17], 'reflechit'], [R['q2'], 'hausse']], expr=[[0, 'smile'], [T[15], 'shock'], [R['n3'], 'content'], [T[16], 'nervous'], [T[17], 'think'], [R['q2'], 'nervous']]),
])
