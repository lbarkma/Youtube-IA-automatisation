# Persos du chapitre 3 : /tmp/dh3/p_A.json (cantine), p_B.json (amphi), p_C.json (garage).
import sys
from pathlib import Path
from temps import D, DEB as R, E, FIN, T, parle, w
sys.path.insert(0, str(Path(__file__).resolve().parents[1])); import roles as RO
K = '/tmp/dh3/'; RO.figurants(); S0 = dict(jambes=False)

# ---- A : la cantine. Léa a le hoquet, et la pile sent la fraise
RO.ecrire(K + 'p_A.json', [
  RO.hero(parle=parle(3, 6, 8), **S0, tient_t=[[0, [None, None]], [R['a3'], [None, 'cable']], [R['a4'], [None, None]], [R['f1'], [None, 'pile']], [R['i4'], [None, None]]],
    geste=[[0, 'repos'], [R['a3'], ['repos', 'gobelet']], [R['a4'], ['hanche', 'hanche']], [R['b1'], 'repos'], [R['c1'], 'coeur'], [R['c3'], 'repos'], [R['d1'], ['repos', 'pointe']], [R['d3'], 'repos'], [R['e1'], ['menton', 'repos']], [R['e3'], 'dos'], [R['f1'], ['hausse', 'gobelet']], [R['g1'], ['repos', 'gobelet']], [R['i3'], ['repos', 'boit']], [R['i4'], ['repos', 'coeur']]],
    expr=[[0, 'smile'], [R['a3'], 'think'], [R['a4'], 'sly'], [R['b1'], 'smile'], [R['b2'], 'shock'], [R['c1'], 'relief'], [R['d1'], 'think'], [R['d3'], 'shock'], [R['e1'], 'think'], [R['e3'], 'nervous'], [R['f1'], 'nervous'], [E[8] - .1, 'grin'], [R['g1'], 'scared'], [R['h1'], 'nervous'], [R['i1'], 'shock'], [R['i3'], 'nervous'], [R['i4'], 'shock']]),
  RO.lea(parle=parle(1, 4, 5, 7), tient_t=[[0, [None, None]], [R['b1'], [None, 'boulons']], [R['c1'], [None, None]]], jambes=[[0, 'droit'], [w(1, 'Hic'), 'saute'], [E[1], 'droit'], [R['c3'] + .3, 'saute'], [R['c3'] + .7, 'droit'], [T[5], 'saute'], [E[5] + .1, 'droit']],
    geste=[[0, 'repos'], [R['b1'], ['salut', 'gobelet']], [w(1, 'Hic'), ['repos', 'gobelet']], [R['c1'], ['hanche', 'repos']], [R['c2'], 'coeur'], [R['c3'], 'repos'], [R['c3'] + .7, ['repos', 'bouche']], [R['d1'], 'dos'], [R['d2'], 'bras_croises'], [R['d3'], 'repos'], [E[5], ['repos', 'bouche']], [R['e2'], 'frotte'], [R['e3'], ['repos', 'pointe']], [R['e4'], ['repos', 'menton']], [R['g1'], 'dos'], [R['i1'], 'coeur']],
    expr=[[0, 'smile'], [w(1, 'Hic'), 'shock'], [R['c1'], 'smile'], [R['c2'], 'content'], [R['c3'], 'smile'], [R['c3'] + .3, 'shock'], [R['c3'] + .8, 'nervous'], [R['d2'], 'stern'], [R['d3'], 'shock'], [E[5] + .1, 'nervous'], [R['e1'], 'nervous'], [R['e2'], 'think'], [R['e3'], 'sly'], [R['f1'], 'sly'], [R['g1'], 'scared'], [R['h1'], 'nervous'], [R['i1'], 'shock'], [R['i3'], 'nervous']]),
  RO.inspecteur(parle=parle(10), marche=1.8, marche_t=[[R['g1'], FIN['g1']]], tient_t=[[0, [None, 'compteur3']], [R['i3'], [None, None]]], geste=[[0, ['dos', 'gobelet']], [R['h1'], ['menton', 'gobelet']], [w(10, "N'importe") - .05, ['hausse', 'gobelet']], [R['i1'], ['bras_haut', 'gobelet']], [w(11, 'claque') - .10, ['claque', 'gobelet']], [w(11, 'claque') + .25, ['bras_haut', 'gobelet']], [w(11, 'claque') + .40, ['claque', 'gobelet']], [R['i3'], 'dos']], expr=[[0, 'stern'], [R['h1'], 'think'], [w(10, "N'importe") - .05, 'angry'], [R['i1'], 'angry']]),
  RO.passant(4, geste=[[0, ['repos', 'gobelet']]], expr=[[0, 'content'], [R['g1'], 'nervous']], tient_t=[[0, [None, 'cable']], [R['b1'], [None, None]]], **S0), RO.passant(2, geste=[[0, ['repos', 'gobelet']], [R['b1'], 'repos']], tient_t=[[0, [None, 'cable']], [R['b1'], [None, None]]], expr=[[0, 'smile']], **S0),
  RO.passant(6, geste=[[0, 'coucou'], [R['a2'], 'repos']], expr=[[0, 'smile']], **S0), RO.passant(7, geste=[[0, 'repos']], expr=[[0, 'content']], **S0), RO.passant(9, geste=[[0, 'repos']], expr=[[0, 'neutral']], **S0),
], D)

# ---- B : l'amphi. Le professeur Ampoule explique les humains… à un humain
am = dict(parle=parle(13, 15, 16, 17, 20), tient_t=[[0, [None, None]], [R['j2'], [None, 'brosse']], [R['m1'], [None, None]]],
  geste=[[0, 'mains_hanches'], [R['j2'], ['hanche', 'gobelet']], [R['j3'], ['pointe', 'gobelet']], [R['k1'], ['index_haut', 'gobelet']], [R['m1'], ['hanche', 'pointe']], [R['m2'], 'hausse'], [R['n1'], ['pointe', 'hanche']], [R['n3'], ['index_haut', 'dos']], [w(16, 'explose') - .05, 'victoire'], [R['o1'], ['index_haut', 'dos']], [R['p1'], 'dos'], [R['r1'], ['repos', 'salut']], [R['s1'], 'victoire'], [R['s2'], ['hanche', 'bras_haut']]],
  expr=[[0, 'smile'], [R['j3'], 'content'], [R['k1'], 'think'], [R['m1'], 'smile'], [R['m2'], 'think'], [R['n1'], 'grin'], [R['n3'], 'stern'], [w(16, 'explose') - .05, 'shock'], [R['o1'], 'stern'], [R['p1'], 'content'], [R['r1'], 'sly'], [R['s1'], 'grin']])
note = lambda i, n: RO.passant(i, n, geste=[[0, 'repos'], [R['k2'], ['repos', 'menton']], [R['n3'], 'joues' if i % 2 else 'coeur'], [R['p1'], ['repos', 'lit']], [R['q1'], 'repos']], expr=[[0, 'smile'], [R['k2'], 'think'], [R['n3'], 'shock'], [R['p1'], 'think'], [R['s3'], 'nervous']], **S0)
RO.ecrire(K + 'p_B.json', [
  RO.hero(**S0, coule=[[R['q1'], R['s2']]], tient_t=[[0, [None, None]], [R['q2'], [None, 'feuille']], [R['s1'], [None, None]]],
    geste=[[0, 'repos'], [R['k2'], 'reflechit'], [R['l1'], 'bras_croises'], [R['l2'], ['repos', 'bouche']], [R['p1'], 'repos'], [R['p2'], 'dos'], [R['q1'], ['frotte', 'repos']], [R['q2'], ['repos', 'gobelet']], [R['q3'], ['repos', 'gobelet']], [R['r1'], 'supplie'], [R['s1'], 'coeur'], [R['t2'], 'pouce']],
    expr=[[0, 'smile'], [R['k2'], 'shock'], [R['l1'], 'nervous'], [R['l2'], 'grin'], [R['p1'], 'nervous'], [R['p2'], 'sly'], [R['q1'], 'tired'], [R['q2'], 'shock'], [R['q3'], 'scared'], [R['r1'], 'nervous'], [R['s1'], 'relief'], [R['t2'], 'nervous']]),
  RO.lea(**S0, geste=[[0, 'repos'], [R['k2'], 'frotte'], [R['l1'], ['repos', 'bouche']], [R['p1'], 'repos'], [R['p2'], ['repos', 'gratte']], [R['q3'], 'repos'], [R['s1'], 'coeur']], expr=[[0, 'smile'], [R['k2'], 'nervous'], [R['l1'], 'nervous'], [R['p2'], 'nervous'], [R['q1'], 'think'], [R['q3'], 'shock'], [R['s1'], 'relief']]),
  RO.ampoule(**am), RO.ampoule('ampoule_gel', gel=True, parle=parle(22), geste=[[0, 'frotte'], [R['t2'], ['repos', 'pouce']]], expr=[[0, 'nervous'], [R['t2'], 'grin']]),
  note(4, 'n4'), note(7, 'n7'), note(9, 'n9'), note(12, 'n12'), note(15, 'n15'),
], D)

# ---- C : le garage. Monsieur Cric, très mauvais mécanicien
RO.ecrire(K + 'p_C.json', [
  RO.hero(parle=parle(25, 27, 29), coule=[[R['aa2'], R['cc1']]], tient_t=[[0, [None, None]], [R['ee1'], [None, 'fiche']]],
    geste=[[0, 'frotte'], [R['v2'], 'bras_croises'], [R['w1'], 'dos'], [R['x1'], 'hausse'], [R['y1'], 'repos'], [R['z1'], 'mains_hanches'], [R['aa1'], 'repos'], [R['cc1'], 'coeur'], [R['dd1'], 'supplie'], [R['ee1'], ['repos', 'gobelet']]],
    expr=[[0, 'nervous'], [R['v2'], 'nervous'], [R['w1'], 'shock'], [R['x1'], 'nervous'], [E[27] - .1, 'grin'], [R['y1'], 'nervous'], [R['y2'], 'shock'], [R['z1'], 'neutral'], [R['aa1'], 'scared'], [R['cc1'], 'relief'], [R['dd1'], 'nervous'], [R['ee1'], 'grin']]),
  RO.cric(parle=parle(24, 26, 28, 31, 32), tient_t=[[0, [None, 'cle']], [R['w1'], [None, None]], [R['dd2'], [None, 'fiche']], [R['ee1'], [None, None]]],
    geste=[[0, ['hanche', 'gobelet']], [R['v1'], ['pointe', 'gobelet']], [R['w1'], ['dos', 'pointe']], [R['w2'], ['menton', 'dos']], [R['y1'], ['repos', 'pointe']], [R['aa1'], ['repos', 'oreille']], [R['bb1'], ['hanche', 'menton']], [R['bb2'], ['hanche', 'index_haut']], [R['cc1'], 'hausse'], [R['dd2'], ['bras_haut', 'gobelet']], [R['dd3'], ['tend', 'gobelet']], [R['dd3'] + .5, ['bras_haut', 'gobelet']], [R['dd3'] + .9, ['tend', 'gobelet']], [R['ee1'], ['hanche', 'pouce']]],
    expr=[[0, 'grin'], [R['v1'], 'stern'], [R['w1'], 'think'], [w(26, 'Oh') - .05, 'shock'], [w(26, "C'est") - .05, 'think'], [R['y1'], 'think'], [R['aa1'], 'think'], [R['aa3'], 'shock'], [R['bb1'], 'stern'], [R['cc1'], 'content'], [R['dd2'], 'grin'], [R['dd3'], 'laugh'], [R['ee1'], 'sly']]),
  RO.klaxon(geste=[[0, 'repos'], [R['aa3'], 'coeur'], [R['bb1'], 'mains_bouche'], [R['cc1'], 'coeur'], [R['ee1'], 'victoire']], expr=[[0, 'smile'], [R['y1'], 'nervous'], [R['bb1'], 'scared'], [R['cc1'], 'relief'], [R['ee1'], 'grin']]),
], D)
