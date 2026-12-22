# Persos (cartes 2D façon TOI) : /tmp/ressent/p_{A,K,X}.json
import json, os
from temps import D, DEB as R, E, T, parle, w
os.makedirs('/tmp/ressent', exist_ok=True)
W = {'white': True, 'hairOnWhite': True}
PINCE = [[.40, .22, .34, -.30], [.02, .34, -.98, -.02]]   # un bras tendu devant soi, l'autre main vient le pincer
FROTTE = [[.38, .24, .30, -.26], [.02, .36, -.92, .04]]   # se frotte le bras au même endroit
MANGE = [.30, .44, -.24, -.02]   # l'objet arrive à la bouche
VENTRE = [[.16, .44, -.30, .56], [.16, .44, -.26, .62]]
def P(nom, jacket, hair, x, **k):
    d = {'nom': nom, 'o': dict({'jacket': jacket, 'pants': k.pop('pants', '#3a5088')}, **hair), 'x': x, 'opts': W, 'graine': k.pop('graine', len(nom) * 7 % 31 + 1), 'tient': [None, None]}; d.update(k); return d
hero = lambda **k: P('hero', '#2f9a5a', {'hair': '#3a2416'}, {'strings': '#eafff0'}, graine=1, **k)
def lea(manteau=False, **k): return P('lea', '#ff5f8f', {'hair': '#8a3f1e'}, dict({'longHair': True, 'lashes': True, 'clip': '#ffd23a'}, **({'neckScarf': '#ffd23a'} if manteau else {})), graine=3, pants='#3f5fb8', **k)
karim = lambda **k: P('karim', '#3f8cff', {'hair': '#1f1a2a'}, {'curls': True, 'topStyle': 'zip'}, graine=13, **k)
def ecrire(n, persos): json.dump({'fps': 24, 'duree': D, 'echelle': 2, 'marge': 330, 'persos': persos}, open(f'/tmp/ressent/p_{n}.json', 'w'))
ecrire('A', [
  lea(parle=parle(0, 3), geste=[[0, FROTTE], [T[1], 'hausse'], [R['a3'] - .25, FROTTE], [T[2], 'mains_bouche'], [T[3], 'hausse'], [R['b3'], VENTRE]],
      expr=[[0, 'shock'], [R['a0b'], 'angry'], [T[1], 'nervous'], [R['a3'], 'shock'], [T[2], 'shock'], [T[3], 'nervous'], [w(3, 'faim'), 'pained']], sourcils=[[w(0, 'pincer'), T[1]]]),
  hero(geste=[[0, PINCE], [R['a1'], 'frotte'], [R['a2'], PINCE], [R['a4'], 'joues'], [T[2], 'chut'], [T[3], VENTRE]], expr=[[0, 'pained'], [R['a1'], 'nervous'], [R['a2'], 'pained'], [R['a3'], 'shock'], [T[2], 'nervous'], [R['b3'], 'pained']]),
  P('prof', '#7a5ac8', {'hair': '#c8783a'}, {'topStyle': 'shirt', 'glasses': True, 'bun': True, 'lashes': True}, pants='#3a3a52', graine=4, parle=parle(2), geste=[[0, 'index_haut'], [T[2], 'mains_hanches'], [w(2, 'problème') - .1, 'hausse']], expr=[[0, 'smile'], [T[2], 'think']]),
  P('e1', '#ffc21e', {'hair': '#1f1a2a'}, {'topStyle': 'zip', 'glasses': True}, graine=9, geste=[[0, 'menton'], [T[1], 'mains_bouche']], expr=[[0, 'neutral'], [T[1], 'shock']]),
  P('e2', '#e84a8a', {'hair': '#e0b050'}, {'longHair': True, 'lashes': True}, graine=12, geste=[[0, 'repos'], [T[1], 'mains_bouche'], [T[2], 'menton']], expr=[[0, 'shock'], [T[1], 'laugh'], [T[2], 'smile']]),
  P('e3', '#3f8cff', {'hair': '#5a2f1a'}, {'curls': True, 'topStyle': 'sweater'}, graine=6, geste=[[0, 'bras_croises']], expr=[[0, 'think'], [T[1], 'grin']]),
  P('e4', '#38b0a8', {'hat': 'cap', 'cap': '#e8503a'}, {}, graine=20, geste=[[0, 'joue']], expr=[[0, 'tired'], [T[1], 'laugh']]),
])
ecrire('K', [
  hero(tient_t=[[0, [None, 'piment']], [R['k3'], [None, 'piment']]], geste=[[0, ['repos', 'poing']], [R['k2'], [[.14, .46, .17, .88], MANGE]], [w(4, 'piment') - .1, ['joue', 'gobelet']], [R['k3'], ['joue', 'gobelet']], [R['k5'], ['hausse', 'gobelet']]],
       expr=[[0, 'grin'], [R['k2'], 'smile'], [w(4, 'piment') - .1, 'pained'], [R['k3'], 'scared'], [T[6], 'nervous'], [R['k6'], 'nervous']]),
  lea(parle=parle(5), tient_t=[[0, [None, None]], [R['k4'] + .25, [None, 'verre']]], geste=[[0, 'menton'], [T[5], 'joues'], [w(5, 'brûle') + .1, 'hausse'], [R['k4'], ['hausse', 'tend']], [R['k4'] + .25, ['joue', 'gobelet']], [R['k6'], [[.30, .30, .08, -.55], MANGE]], [R['k6'] + .6, ['hausse', 'gobelet']]],
      expr=[[0, 'smile'], [w(4, 'piment') + .1, 'shock'], [w(5, 'brûle') - .1, 'cry_open'], [R['k6'], 'cry']]),
  karim(parle=parle(6), geste=[[0, 'menton'], [T[5], 'joues'], [T[6], 'pointe'], [w(6, 'et') - .05, 'hausse']], expr=[[0, 'smile'], [T[5], 'shock'], [T[6], 'think']]),
  P('e1', '#ffc21e', {'hair': '#1f1a2a'}, {'topStyle': 'zip', 'glasses': True}, graine=9, geste=[[0, 'gobelet'], [T[5], 'mains_bouche']], expr=[[0, 'smile'], [T[5], 'shock']]),
  P('e2', '#e84a8a', {'hair': '#e0b050'}, {'longHair': True, 'lashes': True}, graine=12, geste=[[0, 'coucou'], [T[5], 'pointe']], expr=[[0, 'laugh'], [T[5], 'shock']]),
])
ecrire('X', [
  hero(parle=parle(9), geste=[[0, 'repos'], [R['x2'], 'gratte'], [R['x4'], 'dos'], [R['x5'], 'joues'], [R['x6'], 'gratte'], [w(9, 'sais'), ['repos', 'paume']], [R['x7'], 'coeur'], [T[10], 'frotte'], [R['x9'], 'hausse'], [R['x10'], 'coeur'], [R['y1'], ['coeur', 'tend']], [R['y2'], 'repos'], [R['y3'], 'coeur']],
       expr=[[0, 'smile'], [R['x2'], 'content'], [R['x4'], 'nervous'], [R['x5'], 'shock'], [R['x6'], 'nervous'], [R['x7'], 'smile'], [T[10], 'nervous'], [R['x9'], 'shock'], [R['x10'], 'content'], [R['y1'], 'smile'], [R['y2'], 'triste'], [R['y3'], 'smile']]),
  lea(True, parle=parle(7, 8, 10), geste=[[0, 'coeur'], [R['x3'], 'coeur'], [T[8], 'pointe'], [R['x5'], 'mains_hanches'], [T[9], 'dos'], [T[10], 'coeur'], [w(10, 'surprise') - .1, 'index_haut'], [R['x10'], 'coeur'], [R['y1'], 'joues'], [R['y2'], 'repos'], [R['y3'], 'coucou']],
      expr=[[0, 'nervous'], [R['x3'], 'shock'], [T[8], 'grin'], [T[9], 'smile'], [T[10], 'content'], [R['x9'], 'grin'], [R['x10'], 'content'], [R['y2'], 'triste'], [R['y3'], 'grin']]),
])
