# Persos (cartes 2D façon TOI) : /tmp/age/p_{A,K,U,B}.json
import json, os
from temps import D, DEB as R, T, parle, w
os.makedirs('/tmp/age', exist_ok=True)
W = {'white': True, 'hairOnWhite': True}
def P(nom, jacket, hair, x, **k):
    d = {'nom': nom, 'o': dict({'jacket': jacket, 'pants': k.pop('pants', '#3a5088')}, **hair), 'x': x, 'opts': W, 'graine': k.pop('graine', len(nom) * 7 % 31 + 1), 'tient': [None, None]}; d.update(k); return d
hero = lambda **k: P('hero', '#2f9a5a', {'hair': '#3a2416'}, {'strings': '#eafff0'}, graine=1, **k)
theo = lambda **k: P('theo', '#ff8a3a', {'hat': 'cap', 'cap': '#3f7ac8'}, {'strings': '#ffffff'}, graine=17, pants='#4a4468', **k)
lea = lambda **k: P('lea', '#ff5a9a', {'hair': '#7a3c1c'}, {'longHair': True, 'lashes': True, 'barrette': '#ffd23a', 'strings': '#ffe6f0'}, graine=3, pants='#3a3a62', **k)
mamie = lambda **k: P('mamie', '#a85aa0', {'hair': '#e2e2ea'}, {'bun': True, 'glasses': True, 'wrinkles': True, 'cardigan': True, 'lashes': True}, graine=5, pants='#4a4468', **k)
def ecrire(n, persos): json.dump({'fps': 24, 'duree': D, 'echelle': 2, 'marge': 330, 'persos': persos}, open(f'/tmp/age/p_{n}.json', 'w'))
ecrire('A', [
  P('prof', '#4a6ab8', {'hair': '#8a8a96'}, {'topStyle': 'shirt', 'glasses': True, 'mustache': '#8a8a96'}, pants='#3a3a52', graine=4, parle=parle(0, 3), tient_t=[[0, [None, 'gouter']]],
    geste=[[0, ['victoire', 'gobelet']], [R['a1'], ['pointe', 'gobelet']], [R['d1'], ['hanche', 'gobelet']], [T[3], ['repos', 'gobelet']], [R['d4'], ['joue', 'gobelet']]], expr=[[0, 'angry'], [R['d1'], 'sad'], [R['d4'], 'pained']]),
  hero(geste=[[0, 'bras_croises'], [R['h1'], ['repos', 'menton']], [R['h3'], 'joues'], [R['d4'], 'mains_bouche']], expr=[[0, 'nervous'], [R['h1'], 'think'], [R['h3'], 'shock']]),
  P('e1', '#3f7ac8', {'hair': '#4a2c18'}, {'curly': True, 'strings': '#ffffff'}, graine=9, geste=[[0, 'coucou'], [R['h2'], 'victoire']], expr=[[0, 'grin'], [R['h2'], 'laugh']]),
  P('e2', '#e8503a', {'hair': '#e8a53a'}, {'longHair': True, 'lashes': True, 'strings': '#ffffff'}, graine=13, geste=[[0, 'menton'], [R['h2'], 'bras_croises']], expr=[[0, 'neutral'], [R['h2'], 'think']]),
])
ecrire('K', [
  theo(parle=parle(5), geste=[[0, 'coucou'], [T[5], 'victoire'], [R['k4'], 'danse'], [R['s1'], 'pouce'], [R['m1'], 'coucou']], expr=[[0, 'grin'], [T[5], 'laugh'], [R['s1'], 'grin']]),
  hero(geste=[[0, ['repos', 'menton']], [R['k3'], 'joues'], [R['k5'], 'facepalm'], [R['s1'], 'hausse'], [T[7], 'gratte'], [R['s4'], 'supplie'], [R['m1'], 'joues'], [R['m4'], 'coucou']], expr=[[0, 'think'], [R['k3'], 'shock'], [R['k5'], 'pained'], [R['s1'], 'nervous'], [R['s4'], 'scared'], [R['m1'], 'shock'], [R['m4'], 'smile']]),
  P('soeur', '#ffc21e', {'hair': '#3a2416'}, {'pigtails': True, 'lashes': True}, pants='#7a4ab0', graine=11, taille=.72, parle=parle(7), tient_t=[[0, [None, None]], [T[7], [None, 'facture']]],
    geste=[[0, 'bras_croises'], [R['s2'], 'mains_hanches'], [T[7], ['hanche', 'gobelet']], [R['s4'], ['hanche', 'tend']], [R['m1'], ['hanche', 'gobelet']]], expr=[[0, 'neutral'], [R['s2'], 'think'], [T[7], 'angry']]),
  mamie(parle=parle(9), geste=[[0, 'coucou'], [R['m2'], 'mains_hanches'], [R['m3'], 'danse'], [R['m4'], 'coucou']], expr=[[0, 'grin'], [R['m3'], 'laugh'], [R['m4'], 'grin']], rythme=112),
])
ecrire('U', [
  hero(parle=parle(11), geste=[[0, 'coucou'], [R['u2'], 'joues'], [T[11], 'supplie'], [R['u4'], 'frotte'], [R['u5'], ['repos', 'gratte']], [T[12], 'joues'], [R['u7'], 'gratte'], [R['u8'], 'victoire'], [T[15], 'coucou']], expr=[[0, 'smile'], [R['u2'], 'scared'], [T[11], 'nervous'], [T[12], 'shock'], [R['u8'], 'laugh'], [T[15], 'grin']]),
  lea(parle=parle(12), tient_t=[[0, [None, None]], [R['u7'], [None, 'cine']]], geste=[[0, 'coucou'], [R['u4'], 'menton'], [T[12], 'mains_bouche'], [R['u7'], ['coeur', 'gobelet']], [R['u8'], ['hanche', 'tend']], [T[15], ['salut', 'gobelet']]], expr=[[0, 'smile'], [R['u4'], 'content'], [T[12], 'laugh'], [R['u7'], 'content'], [R['u8'], 'grin']]),
])
ecrire('B', [
  mamie(parle=parle(14), geste=[[0, 'danse'], [R['b2'], ['repos', 'coeur']], [R['b3'], ['repos', 'repos']], [T[14], ['repos', 'joue']], [R['b5'], 'hausse'], [T[15], ['repos', 'tend']], [R['v4'], 'supplie'], [T[16], ['repos', 'tend']]], expr=[[0, 'smile'], [R['b2'], 'nervous'], [R['b3'], 'sad'], [T[15], 'smile'], [R['v4'], 'content']], rythme=112),
  hero(geste=[[0, ['repos', 'repos']], [T[16], 'reflechit'], [R['q2'], 'hausse']], expr=[[0, 'neutral'], [T[16], 'think'], [R['q2'], 'nervous']]),
])
