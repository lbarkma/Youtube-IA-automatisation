# Persos (cartes 2D façon TOI) : /tmp/chi/p_{E,P,V}.json ; Biscuit est un chien (chien_toi.js)
import json, os
from temps import D, DEB as R, E, FIN, T, parle, w
os.makedirs('/tmp/chi', exist_ok=True)
W = {'white': True, 'hairOnWhite': True}
def P(nom, jacket, hair, x, **k):
    d = {'nom': nom, 'o': dict({'jacket': jacket, 'pants': k.pop('pants', '#3a5088')}, **hair), 'x': x, 'opts': W, 'graine': k.pop('graine', len(nom) * 7 % 31 + 1), 'tient': [None, None]}; d.update(k); return d
hero = lambda **k: P('hero', '#2f9e4a', {'hair': '#3a2416'}, {'strings': '#eafff0'}, graine=1, **k)
lea = lambda **k: P('lea', '#ff5a9a', {'hair': '#7a3c1c'}, {'longHair': True, 'lashes': True, 'barrette': '#ffd23a', 'strings': '#ffe6f0'}, graine=3, pants='#3a3a62', **k)
chien = lambda nom='biscuit', **k: dict({'nom': nom, 'type': 'chien', 'graine': 2, 'taille': .85}, **k)
def ecrire(n, persos): json.dump({'fps': 24, 'duree': D, 'echelle': 2, 'marge': 330, 'persos': persos}, open(f'/tmp/chi/p_{n}.json', 'w'))
TEL, VIDE = [None, 'tel'], [None, None]
ecrire('E', [
  hero(parle=parle(2, 5), tient_t=[[0, VIDE], [T[2] - .1, TEL], [T[3], VIDE], [T[9], TEL], [R['j1'], VIDE]],
    geste=[[0, 'joues'], [T[2] - .1, ['paume', 'lit']], [T[3], ['repos', 'salut']], [R['d4'], 'joues'], [R['d6'], 'victoire'], [R['e1'], ['victoire', 'coeur']], [R['e2'], 'joues'], [T[9], ['gratte', 'lit']], [R['j1'], ['repos', 'coeur']], [R['j3'], 'mains_bouche'], [R['j4'], 'frotte'], [T[11] - .1, 'frotte'], [R['v3'], ['repos', 'tend']]],
    expr=[[0, 'shock'], [T[2] - .1, 'neutral'], [T[3], 'smile'], [R['d4'], 'shock'], [R['d6'], 'laugh'], [R['e2'], 'scared'], [T[9], 'nervous'], [R['j1'], 'sad'], [R['j3'], 'shock'], [R['j4'], 'sad'], [R['v3'], 'smile']]),
  lea(parle=parle(4, 11), tient_t=[[0, [None, 'cle']], [T[11] - .1, VIDE], [R['v3'], [None, 'cle']]], geste=[[0, ['hanche', 'tend']], [R['d2'], ['salut', 'gobelet']], [R['d4'], ['coeur', 'gobelet']], [R['d5'], ['victoire', 'gobelet']], [R['d6'], ['hanche', 'tend']], [T[11] - .1, 'frotte'], [R['k2'], 'hausse'], [R['k3'], ['coeur', 'supplie']], [R['v3'], ['salut', 'tend']], [R['v4'], ['coeur', 'gobelet']]],
    expr=[[0, 'smile'], [R['d4'], 'laugh'], [R['d6'], 'content'], [T[11] - .1, 'sad'], [R['k3'], 'nervous'], [R['v3'], 'smile'], [R['v4'], 'content']]),
  chien(tient_t=[[0, 'laisse'], [R['c2'] + .25, None], [R['j2'], 'laisse']], pose=[[0, 'assis'], [R['b1'], 'saute'], [R['b2'], 'assis'], [R['c2'], 'assis'], [T[3], 'couche'], [R['e1'], 'assis'], [R['h1'], 'couche'], [R['j1'], 'assis'], [R['j4'], 'patte'], [T[11] - .1, 'assis'], [R['v3'], 'couche'], [T[13], 'assis']],
    expr=[[0, 'content'], [R['c2'] + .2, 'triste'], [R['e3'], 'triste'], [R['j2'], 'content'], [R['j4'], 'malin'], [T[11] - .1, 'triste'], [T[13], 'surpris'], [R['q2'], 'content']], queue=[[0, 2], [R['c2'] + .2, 0], [R['j2'], 1], [T[11] - .1, 0], [T[13], 1], [R['q2'], 2]]),
])
ecrire('P', [
  P('papi', '#5a7ac8', {'hair': '#d8d8e0'}, {'mustache': '#d8d8e0', 'glasses': True, 'wrinkles': True, 'cardigan': True}, pants='#6a5a4a', graine=8, geste=[[0, ['repos', 'tend']]], expr=[[0, 'content']]),
  hero(marche=1.0, marche_t=[[R['v1'], R['v2']]], geste=[[0, 'coucou'], [R['v2'], ['victoire', 'poing']]], expr=[[0, 'laugh']]),
  P('fille', '#ffc21e', {'hair': '#4a2c18'}, {'pigtails': True, 'lashes': True, 'strings': '#ffffff'}, pants='#7a4ab0', graine=11, geste=[[0, 'coucou']], expr=[[0, 'grin']]),
  chien(pose=[[0, 'debout'], [R['v2'], 'saute']], expr=[[0, 'content']], queue=[[0, 2]], marche=2, marche_t=[[R['v1'], R['v2']]]),
  chien('vieux', o={'poil': '#b9b2c4', 'fonce': '#8a8298', 'clair': '#f6f2fa', 'collier': '#3f7ac8'}, graine=5, pose=[[0, 'assis']], expr=[[0, 'content']], queue=[[0, 1]]),
  chien('chiot', o={'poil': '#6a4630', 'fonce': '#4a2c18', 'clair': '#ffe6c4', 'collier': '#2fb0a0'}, graine=9, taille=.62, pose=[[0, 'saute']], expr=[[0, 'content']], queue=[[0, 2]]),
])
ecrire('V', [
  hero(parle=parle(7), geste=[[0, 'supplie'], [R['f2'], 'joues'], [R['g1'], 'supplie'], [R['g3'], 'gratte']], expr=[[0, 'scared'], [R['g3'], 'think']]),
  P('veto', '#f4f8ff', {'hair': '#5a3218'}, {'bun': True, 'lashes': True, 'glasses': True, 'strings': '#2fb0a0'}, pants='#2fb0a0', graine=13, parle=parle(8), geste=[[0, ['repos', 'menton']], [R['g1'], ['hanche', 'salut']], [R['g2'], ['coeur', 'pouce']]], expr=[[0, 'think'], [R['g1'], 'laugh'], [R['g2'], 'grin']]),
  chien(pose=[[0, 'assis'], [R['g2'], 'saute'], [R['g3'], 'assis']], expr=[[0, 'surpris'], [R['g1'], 'content'], [R['g3'], 'malin']], queue=[[0, 1], [R['g2'], 2]]),
])
