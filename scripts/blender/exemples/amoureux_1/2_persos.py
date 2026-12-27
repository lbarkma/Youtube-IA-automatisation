# Persos (cartes 2D façon TOI) : /tmp/amo/p_{A,B,C,N}.json
import json, os
from temps import D, DEB as R, E, T, parle, w
os.makedirs('/tmp/amo', exist_ok=True)
W = {'white': True, 'hairOnWhite': True}
def P(nom, jacket, hair, x, **k):
    d = {'nom': nom, 'o': dict({'jacket': jacket, 'pants': k.pop('pants', '#3a5088')}, **hair), 'x': x, 'opts': W, 'graine': k.pop('graine', len(nom) * 7 % 31 + 1), 'tient': [None, None]}; d.update(k); return d
hero = lambda **k: P('hero', '#2f9a5a', {'hair': '#3a2416'}, {'strings': '#eafff0'}, graine=1, **k)
theo = lambda **k: P('theo', '#ff8a3a', {'hat': 'cap', 'cap': '#3f7ac8'}, {'strings': '#ffffff'}, graine=17, pants='#4a4468', **k)
lea = lambda **k: P('lea', '#ff5a9a', {'hair': '#7a3c1c'}, {'longHair': True, 'lashes': True, 'barrette': '#ffd23a', 'strings': '#ffe6f0'}, graine=3, pants='#3a3a62', **k)
sofia = lambda **k: P('sofia', '#e23a4e', {'hair': '#241a3a'}, {'longHair': True, 'lashes': True, 'strings': '#ffe6e6'}, graine=9, pants='#3a3a5a', **k)
def ecrire(n, persos): json.dump({'fps': 24, 'duree': D, 'echelle': 2, 'marge': 330, 'persos': persos}, open(f'/tmp/amo/p_{n}.json', 'w'))
VIDE, EFF = [None, None], [None, 'effaceur']
ecrire('A', [
  hero(parle=parle(9), tient_t=[[0, VIDE], [T[14], EFF]], geste=[[0, 'joues'], [T[1], 'mains_bouche'], [R['b6'], 'facepalm'], [T[5], ['repos', 'menton']], [T[6], 'facepalm'], [R['d4'], 'hausse'], [T[7], 'reflechit'], [T[8] - .1, 'mains_bouche'], [R['f2'], 'joues'], [T[9], 'victoire'], [R['f4'], 'coeur'], [T[10], 'coeur'], [R['g6'], 'joues'], [T[12], 'gratte'], [T[14], ['repos', 'gobelet']], [R['q2'], 'efface']],
    expr=[[0, 'shock'], [T[1], 'laugh'], [T[5], 'think'], [R['d2'], 'pained'], [R['d4'], 'neutral'], [T[7], 'think'], [T[8] - .1, 'nervous'], [R['f2'], 'shock'], [T[9], 'laugh'], [R['f4'], 'content'], [R['g6'], 'shock'], [T[12], 'nervous'], [T[14], 'think'], [R['q2'], 'scared']]),
  theo(parle=parle(6), tient_t=[[0, VIDE], [T[6] - .1, [None, 'tel']]], geste=[[0, 'mains_hanches'], [T[1], 'joues'], [T[5], 'pouce'], [R['d2'], 'coeur'], [T[6] - .1, ['menton', 'lit']], [R['d4'], ['salut', 'lit']]], expr=[[0, 'grin'], [T[1], 'laugh'], [T[5], 'grin'], [T[6], 'content'], [R['d4'], 'grin']]),
  lea(parle=parle(12), geste=[[0, ['repos', 'menton']], [T[8] - .1, ['repos', 'gratte']], [R['f2'], 'joues'], [T[9], 'coucou'], [T[12], ['hanche', 'tend']], [R['n2'], ['coeur', 'tend']]], expr=[[0, 'smile'], [T[8] - .1, 'nervous'], [R['f2'], 'shock'], [T[9], 'content'], [T[12], 'smile'], [R['n2'], 'content']]),
  sofia(parle=parle(11), geste=[[0, ['repos', 'repos']], [T[7], 'cache_tete'], [T[11], ['sur_tete', 'supplie']], [R['g5'], 'cache_tete'], [R['g6'], 'frotte'], [T[12], 'coeur']], expr=[[0, 'neutral'], [T[7], 'nervous'], [T[10], 'scared'], [T[11], 'sad']]),
  P('prof', '#4a6ab8', {'hair': '#8a8a96'}, {'topStyle': 'shirt', 'glasses': True, 'mustache': '#8a8a96'}, pants='#3a3a52', graine=4, parle=parle(2), tient_t=[[0, EFF], [R['b4'], [None, 'frites']]], geste=[[0, 'efface'], [T[1], ['joue', 'gobelet']], [R['b2'], 'efface'], [T[2], ['bras_haut', 'gobelet']], [R['b4'], ['coeur', 'gobelet']], [R['b5'], ['index_haut', 'gobelet']], [R['b6'], ['hanche', 'gobelet']]], expr=[[0, 'scared'], [T[1], 'shock'], [T[2], 'scared'], [R['b4'], 'content'], [R['b6'], 'nervous']]),
])
ecrire('C', [
  P('soeur', '#ffc21e', {'hair': '#3a2416'}, {'pigtails': True, 'lashes': True}, pants='#7a4ab0', graine=11, taille=.72, parle=parle(4), tient_t=[[0, VIDE], [T[4] - .1, [None, 'dino']]], geste=[[0, 'coeur'], [T[3], ['repos', 'salut']], [R['c2'], 'coeur'], [T[4] - .1, ['hanche', 'bras_haut']]], expr=[[0, 'content'], [T[4] - .1, 'grin']]),
  hero(geste=[[0, 'bras_croises'], [R['c2'], 'joues'], [T[4], 'hausse']], expr=[[0, 'think'], [R['c2'], 'angry'], [T[4], 'pained']]),
])
ecrire('B', [
  hero(geste=[[0, 'danse'], [R['v2'], ['victoire', 'danse_a']]], expr=[[0, 'laugh']]), lea(geste=[[0, 'danse'], [R['v2'], 'coeur']], expr=[[0, 'content']]),
  theo(geste=[[0, 'danse']], expr=[[0, 'grin']]),
])
ecrire('N', [
  hero(geste=[[0, ['repos', 'tend']], [R['v4'], ['coeur', 'tend']]], expr=[[0, 'scared'], [R['v4'], 'sad']]), sofia(geste=[[0, 'frotte']], expr=[[0, 'sad']]),
])
