# Persos du chapitre 2 (cartes 2D façon TOI) et Biscuit le chien : /tmp/deteste2/p_A.json, /tmp/deteste2/a_A.json
import json
from temps import D, DEB as R, T, parle, w
import roles as RO
RO.ecrire('/tmp/deteste2/p_A.json', [
  RO.hero(parle=parle(1, 6, 9), tient_t=[[0, [None, None]], [R['b2'], [None, 'yaourt']], [R['e1'], [None, None]], [R['i1'], ['poubelle', None]], [R['l1'], [None, None]]],
    geste=[[0, 'reflechit'], [R['a2'], 'hausse'], [R['b1'], 'mains_hanches'], [R['b2'], ['repos', 'gobelet']], [R['b3'], ['repos', 'boit']], [R['c1'], ['hanche', 'boit']], [R['d1'], ['repos', 'gobelet']], [R['d2'], ['menton', 'gobelet']], [R['e1'], 'dos'], [T[6], ['dos', 'index_haut']], [R['g1'], 'supplie'], [R['g2'], 'mains_bouche'], [R['h1'], 'gratte'], [R['i1'], ['porte', 'repos']], [R['i2'], ['porte', 'pouce']], [T[10], ['porte', 'repos']], [w(11, '100'), ['porte', 'joue']],
           [R['l1'], 'coucou'], [R['l4'], ['joue', 'hausse']], [R['m1'], ['joue', 'croise_b']]],
    expr=[[0, 'think'], [R['a2'], 'smile'], [R['b1'], 'think'], [R['b2'], 'smile'], [R['b3'], 'grin'], [R['c1'], 'smile'], [R['d1'], 'think'], [R['e1'], 'smile'], [R['g1'], 'nervous'], [R['g2'], 'scared'], [R['h1'], 'nervous'], [R['h2'], 'think'], [T[9], 'smile'], [R['j1'], 'shock'], [R['l1'], 'smile'], [R['l3'], 'shock'], [R['l4'], 'laugh'], [R['m1'], 'stern']]),
  RO.zoe(parle=parle(0, 3), geste=[[0, ['hanche', 'montre']], [R['a1'], ['repos', 'index_haut']], [R['a2'], 'bras_croises'], [R['b1'], 'mains_hanches'], [R['b4'], 'joues'], [T[3], ['poing', 'pointe']], [T[4], 'bras_croises']],
    expr=[[0, 'think'], [R['a2'], 'stern'], [R['b1'], 'smile'], [R['b4'], 'shock'], [T[3], 'angry'], [T[4], 'stern']]),
  RO.maman(parle=parle(7), tient_t=[[0, [None, None]], [R['e1'], [None, 'assiettes']], [R['g2'], ['robe', None]], [R['h1'], [None, None]]],
    geste=[[0, 'coeur'], [R['e1'], ['gobelet', 'gobelet']], [R['g1'], ['hanche', 'gobelet']], [R['g2'], ['bras_haut', 'pointe']], [R['g3'], ['salut', 'hanche']], [R['h1'], 'bras_croises']],
    expr=[[0, 'smile'], [T[6], 'think'], [R['g1'], 'stern'], [R['g2'], 'angry'], [w(7, 'un'), 'smile'], [R['h1'], 'smile']]),
], D)
json.dump({'fps': 24, 'duree': D, 'echelle': 2, 'animaux': [{'nom': 'biscuit',
  'pose': [[0, 'assis'], [R['l4'], 'debout'], [R['m2'], 'assis']], 'expr': [[0, 'content'], [R['j1'], 'juge'], [R['l1'], 'joie'], [R['l4'], 'leche'], [R['m2'], 'content']],
  'queue': [[0, 2], [R['j1'], 0], [R['l1'], 5], [R['m2'], 3]], 'gauche': [[0, True], [R['l4'], False], [R['m2'], True]]}]}, open('/tmp/deteste2/a_A.json', 'w'))
