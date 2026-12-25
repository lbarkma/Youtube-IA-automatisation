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
TEL, VIDE = [None, 'tel'], [None, None]
ecrire('A', [
  P('prof', '#4a6ab8', {'hair': '#8a8a96'}, {'topStyle': 'shirt', 'glasses': True, 'mustache': '#8a8a96'}, pants='#3a3a52', graine=4, parle=parle(1, 3), tient_t=[[0, [None, 'gouter']]],
    geste=[[0, ['hanche', 'gobelet']], [T[1], ['victoire', 'gobelet']], [R['a2'], ['pointe', 'gobelet']], [R['d1'], ['hanche', 'gobelet']], [T[3], ['repos', 'gobelet']], [R['d4'], ['joue', 'gobelet']]], expr=[[0, 'angry'], [R['d1'], 'sad'], [R['d4'], 'pained']]),
  hero(geste=[[0, 'joues'], [R['d4'], 'mains_bouche']], expr=[[0, 'shock']]),
  P('e1', '#3f7ac8', {'hair': '#4a2c18'}, {'curly': True, 'strings': '#ffffff'}, graine=9, geste=[[0, 'coucou'], [R['h2'], 'victoire']], expr=[[0, 'grin'], [R['h2'], 'laugh']]),
  P('e2', '#e8503a', {'hair': '#e8a53a'}, {'longHair': True, 'lashes': True, 'strings': '#ffffff'}, graine=13, geste=[[0, 'menton'], [R['h2'], 'bras_croises']], expr=[[0, 'neutral'], [R['h2'], 'think']]),
])
ecrire('K', [
  theo(parle=parle(5), geste=[[0, 'coucou'], [T[5], 'victoire'], [R['k4'], 'danse'], [R['m1'], 'coucou']], expr=[[0, 'grin'], [T[5], 'laugh'], [R['m1'], 'grin']]),
  hero(parle=parle(8), geste=[[0, ['repos', 'menton']], [R['k3'], 'joues'], [R['k5'], 'facepalm'], [R['m1'], 'joues'], [R['m4'], 'hausse'], [R['m5'], ['victoire', 'coeur']], [R['m6'], ['repos', 'pouce']]], expr=[[0, 'think'], [R['k3'], 'shock'], [R['k5'], 'pained'], [R['m1'], 'shock'], [R['m4'], 'smile'], [R['m5'], 'grin']]),
  mamie(parle=parle(7), geste=[[0, 'coucou'], [R['m2'], 'mains_hanches'], [R['m3'], ['coeur', 'salut']], [R['m3b'], 'danse'], [R['m4'], ['coeur', 'tend']], [R['m5'], 'mains_bouche'], [R['m6'], 'victoire']], expr=[[0, 'grin'], [R['m3'], 'laugh'], [R['m4'], 'content'], [R['m6'], 'laugh']], rythme=112),
])
ecrire('U', [
  hero(parle=parle(10, 12), tient_t=[[0, VIDE], [T[13], TEL], [T[16], VIDE]], geste=[[0, 'coucou'], [R['u2'], 'joues'], [T[10], 'supplie'], [R['u4'], 'frotte'], [R['u5'], ['repos', 'gratte']], [T[11], 'joues'], [R['u7'], 'gratte'], [R['u9'], 'victoire'], [T[13], ['gratte', 'lit']], [T[16], 'coucou']], expr=[[0, 'smile'], [R['u2'], 'scared'], [T[10], 'nervous'], [T[11], 'shock'], [R['u9'], 'laugh'], [T[13], 'nervous'], [T[16], 'grin']]),
  lea(parle=parle(11), tient_t=[[0, VIDE], [R['u7'], [None, 'cine']]], geste=[[0, 'coucou'], [R['u4'], 'menton'], [T[11], 'mains_bouche'], [R['u7'], ['coeur', 'gobelet']], [R['u8'], ['hanche', 'tend']], [R['u9'], ['victoire', 'gobelet']], [T[16], ['salut', 'gobelet']]], expr=[[0, 'smile'], [R['u4'], 'content'], [T[11], 'laugh'], [R['u7'], 'content'], [R['u8'], 'grin']]),
])
# le bal : Mamie danse, lit « désolé », attend seule ; en B, « toi » danse avec elle
ecrire('B', [
  mamie(parle=parle(14), tient_t=[[0, VIDE], [R['b1'], TEL], [R['b6'], VIDE]],
    geste=[[0, 'danse'], [R['h1'], 'victoire'], [R['b1'], ['repos', 'lit']], [R['b2'], ['coeur', 'gobelet']], [R['b3'], ['repos', 'lit']], [R['b4'], ['paume', 'gobelet']], [R['b5'], ['coeur', 'gobelet']], [R['b6'], ['repos', 'frotte']], [R['c1'], ['repos', 'repos']], [R['c2'], ['repos', 'coeur']], [R['v3'], 'danse'], [R['v4'], 'victoire'], [T[17], 'frotte'], [R['q2'], ['repos', 'tend']]],
    expr=[[0, 'laugh'], [R['b1'], 'smile'], [R['b2'], 'nervous'], [R['b3'], 'sad'], [R['b4'], 'smile'], [R['b5'], 'nervous'], [R['b6'], 'sad'], [R['v3'], 'laugh'], [T[17], 'sad'], [R['q2'], 'nervous']], rythme=112),
  hero(geste=[[0, 'danse'], [R['v4'], ['victoire', 'poing']]], expr=[[0, 'laugh']], rythme=112),
])
json.dump({'fps': 24, 'duree': D, 'echelle': 1, 'marge': 330, 'persos': [
  P('x_papi1', '#5a7ac8', {'hair': '#d8d8e0'}, {'mustache': '#d8d8e0', 'topStyle': 'shirt'}, geste=[[0, 'danse']], expr=[[0, 'smile']], rythme=112, graine=8), P('x_mamie1', '#e8a03a', {'hair': '#b8b0c0'}, {'bun': True, 'lashes': True, 'cardigan': True}, geste=[[0, 'danse']], expr=[[0, 'grin']], rythme=112, graine=12),
  P('x_papi2', '#3f9a6a', {'hair': '#a8a0b0'}, {'glasses': True, 'topStyle': 'shirt'}, geste=[[0, 'danse']], expr=[[0, 'grin']], rythme=112, graine=15), P('x_mamie2', '#d8506a', {'hair': '#ececf2'}, {'curly': True, 'lashes': True}, geste=[[0, 'danse']], expr=[[0, 'content']], rythme=112, graine=19)]}, open('/tmp/age/p_B2.json', 'w'))
