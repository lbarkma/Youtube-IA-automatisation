# Persos (cartes 2D façon TOI) : /tmp/reso/p_{F,A,S}.json
import json, os
from temps import D, DEB as R, T, parle, w
os.makedirs('/tmp/reso', exist_ok=True)
W = {'white': True, 'hairOnWhite': True}
def P(nom, jacket, hair, x, **k):
    d = {'nom': nom, 'o': dict({'jacket': jacket, 'pants': k.pop('pants', '#3a5088')}, **hair), 'x': x, 'opts': W, 'graine': k.pop('graine', len(nom) * 7 % 31 + 1), 'tient': [None, None]}; d.update(k); return d
def ecrire(n, persos): json.dump({'fps': 24, 'duree': D, 'echelle': 2, 'marge': 330, 'persos': persos}, open(f'/tmp/reso/p_{n}.json', 'w'))
ecrire('F', [
  P('theo', '#ff8a3a', {'hat': 'cap', 'cap': '#3f7ac8'}, {'strings': '#ffffff'}, graine=17, pants='#4a4468', parle=parle(0, 3, 11), tient_t=[[0, [None, None]], [R['f5'], [None, 'console']], [T[14], [None, None]]],
    geste=[[0, 'victoire'], [R['h1'], 'joues'], [R['h2'], ['bras_haut', 'tend']], [R['b1'], 'victoire'], [T[3], 'supplie'], [R['b4'], 'mains_bouche'], [T[8], 'mains_hanches'], [T[11], ['hanche', 'tend']], [R['f5'], ['victoire', 'gobelet']], [T[14], 'joues'], [T[16], 'hausse']],
    expr=[[0, 'shock'], [T[2], 'scared'], [T[3], 'pained'], [T[8], 'grin'], [R['f5'], 'laugh'], [T[14], 'scared'], [T[16], 'nervous']]),
  P('hero', '#2f9a5a', {'hair': '#3a2416'}, {'strings': '#eafff0'}, graine=1, parle=parle(12), tient_t=[[0, [None, None]], [R['f4'], [None, 'console']], [R['f5'], [None, None]]],
    geste=[[0, 'joues'], [R['h1'], ['repos', 'menton']], [R['h3'], 'mains_bouche'], [T[2], ['repos', 'menton']], [T[8], 'coucou'], [T[9], 'joues'], [R['e5'], 'gratte'], [T[10], 'reflechit'], [R['f2'], 'mains_bouche'], [T[11], 'hausse'], [R['f4'], ['repos', 'tend']], [T[12], 'supplie'], [R['f6'], 'joues'], [T[14], 'mains_bouche'], [R['v2'], 'supplie'], [T[16], 'reflechit'], [R['q2'], 'hausse']],
    expr=[[0, 'shock'], [R['h1'], 'think'], [R['h3'], 'scared'], [T[8], 'smile'], [T[9], 'shock'], [R['e5'], 'content'], [T[10], 'think'], [R['f2'], 'scared'], [T[11], 'nervous'], [R['f6'], 'pained'], [T[14], 'scared'], [R['v2'], 'nervous'], [T[16], 'think'], [R['q2'], 'nervous']]),
  P('lea', '#ff5a9a', {'hair': '#7a3c1c'}, {'longHair': True, 'lashes': True, 'barrette': '#ffd23a', 'strings': '#ffe6f0'}, graine=3, pants='#3a3a62', parle=parle(9),
    geste=[[0, 'joues'], [R['h1'], 'menton'], [T[8], 'coucou'], [R['e2'], ['hanche', 'index_haut']], [T[9], ['repos', 'coeur']], [R['e5'], 'mains_bouche'], [T[10], 'joues'], [T[14], 'supplie'], [T[16], 'coucou']],
    expr=[[0, 'shock'], [R['h1'], 'think'], [T[8], 'smile'], [T[9], 'content'], [R['e5'], 'shock'], [T[10], 'nervous'], [T[14], 'scared'], [T[16], 'smile']]),
  P('i1', '#3f7ac8', {'hair': '#4a2c18'}, {'curly': True, 'strings': '#ffffff'}, graine=9, rythme=118, geste=[[0, 'danse']], expr=[[0, 'grin']]),
  P('i2', '#ffc21e', {'hair': '#e8a53a'}, {'bun': True, 'lashes': True}, graine=13, rythme=118, geste=[[0, 'danse']], expr=[[0, 'laugh']]),
])
ecrire('A', [
  P('prof', '#4a6ab8', {'hair': '#8a8a96'}, {'topStyle': 'shirt', 'glasses': True, 'mustache': '#8a8a96'}, pants='#3a3a52', graine=4, parle=parle(5), geste=[[0, ['poing', 'pointe']], [R['c2'], 'facepalm'], [T[5], 'chut'], [R['c4'], 'supplie']], expr=[[0, 'angry'], [R['c2'], 'pained'], [T[5], 'nervous'], [R['c4'], 'sad']]),
])
ecrire('S', [
  P('mere', '#e8643a', {'hair': '#5a3a22'}, {'bun': True, 'lashes': True, 'wrinkles': False}, graine=7, pants='#3a3a62', parle=parle(7, 13), marche=3.4, marche_t=[[0, D]], geste=[[0, ['repos', 'repos']]], expr=[[0, 'scared'], [T[7], 'pained'], [T[13], 'sad'], [T[15], 'pained']]),
])
