# Persos du chapitre 2 : /tmp/dh2/p_A.json (boulangerie), p_B.json (gare), p_C.json (place).
import sys
from pathlib import Path
from temps import D, DEB as R, E, FIN, T, parle, w
sys.path.insert(0, str(Path(__file__).resolve().parents[1])); import roles as RO
from roles import figurants
K = '/tmp/dh2/'; figurants()

# ---- A : la boulangerie. Boulon « rate » un croissant exprès, et te regarde le prendre
RO.ecrire(K + 'p_A.json', [
  RO.hero(tient_t=[[0, [None, None]], [R['f1'] + .55, [None, 'gros_croissant']]], geste=[[0, 'repos'], [R['a2'], 'frotte'], [R['c1'], ['repos', 'menton']], [R['d3'], 'supplie'], [R['f1'], ['chut', 'tend']], [R['f1'] + .55, ['chut', 'gobelet']], [R['f2'], ['repos', 'boit']], [R['g1'], ['repos', 'boit']], [R['g1'] + .9, ['hausse', 'gobelet']], [R['g2'], ['pointe', 'gobelet']]],
    expr=[[0, 'nervous'], [R['a2'], 'smile'], [R['d1'], 'shock'], [R['d3'], 'grin'], [R['f1'], 'sly'], [R['f2'], 'content'], [R['g1'], 'content'], [R['g1'] + .9, 'think'], [R['g2'], 'grin']]),
  RO.turbine(parle=parle(1), tient_t=[[0, [None, None]], [R['d3'], [None, 'boulons']]], geste=[[0, 'coeur'], [R['b1'], ['repos', 'v']], [R['b2'], 'supplie'], [R['d1'], 'mains_bouche'], [R['d3'], ['repos', 'gobelet']]], expr=[[0, 'smile'], [R['b1'], 'grin'], [R['b2'], 'smile'], [R['c1'], 'think'], [R['d1'], 'shock'], [R['d3'], 'content']]),
  RO.boulon(parle=parle(2, 4, 5), tient_t=[[0, [None, None]], [R['b2'], [None, 'gros_croissant']], [R['d2'] + .5, [None, None]]],
    geste=[[0, 'mains_hanches'], [R['a2'], ['hanche', 'salut']], [R['b2'], ['menton', 'gobelet']], [R['c1'], 'hausse'], [R['d1'], ['hanche', 'tend']], [R['d2'] + .5, ['hanche', 'paume']], [R['d3'], ['hanche', 'pointe']], [R['e1'], ['hanche', 'pouce']], [R['f1'], 'dos'], [R['f2'], 'coeur']],
    expr=[[0, 'grin'], [R['b2'], 'sad'], [R['c1'], 'nervous'], [R['d1'], 'stern'], [w(4, 'jette'), 'think'], [R['d3'], 'sly'], [R['e1'], 'grin'], [R['f1'], 'neutral'], [R['f2'], 'content']], jambes=[[0, 'droit']]),
  RO.passant(2, geste=[[0, ['repos', 'gobelet']], [R['d1'], 'hausse']], expr=[[0, 'content'], [R['d1'], 'think']], tient_t=[[0, [None, 'cafe']]]), RO.passant(4, geste=[[0, 'repos'], [R['a2'], 'coucou']], expr=[[0, 'neutral']]), RO.passant(7, geste=[[0, 'bras_croises']], expr=[[0, 'content']]),
], D)

# ---- B : la gare. L'inspecteur descend du train
OH = R['k1'] + .22
peur = lambda i, x: RO.passant(i, f'p{i}', geste=[[0, x], [R['h3'], 'hausse'], [R['i1'], x], [OH, 'mains_bouche' if i % 2 else 'joues'], [R['l1'], 'repos']], expr=[[0, 'smile'], [R['h3'], 'think'], [OH, 'shock'], [R['l1'], 'nervous']], parle=[[OH, OH + .8]])
RO.ecrire(K + 'p_B.json', [
  RO.hero(parle=parle(12), coule=[[R['n3'], D]], geste=[[0, 'repos'], [R['h3'], 'visiere'], [R['j2'], 'repos'], [R['j3'], 'coeur'], [R['k1'], 'repos'], [w(12, 'Oh') - .04, ['repos', 'paume']], [R['l1'], 'dos'], [R['n3'], 'coeur'], [R['o1'], 'supplie'], [R['o3'], 'joues'], [R['p1'], 'repos'], [R['p3'], 'hausse']],
    expr=[[0, 'smile'], [R['h3'], 'think'], [R['j2'], 'nervous'], [R['j3'], 'scared'], [R['k1'], 'nervous'], [w(12, 'Oh') - .04, 'shock'], [E[12] + .15, 'grin'], [R['l1'], 'nervous'], [R['n3'], 'scared'], [R['o1'], 'shock'], [R['o3'], 'scared'], [R['p1'], 'shock'], [R['p3'], 'nervous'], [R['p3'] + .7, 'grin']]),
  RO.puce(parle=parle(16) + [[OH, OH + .7]], jambes=[[0, 'droit'], [R['o1'], 'saute'], [R['o2'], 'droit']], geste=[[0, 'repos'], [R['h3'], 'victoire'], [R['j2'], 'repos'], [OH, 'joues'], [R['k2'], 'repos'], [R['o1'], ['repos', 'bras_haut']], [R['o2'], ['hanche', 'pointe']], [R['o3'], 'coeur'], [R['p3'], 'victoire']],
    expr=[[0, 'smile'], [R['h3'], 'laugh'], [R['j2'], 'think'], [OH, 'shock'], [R['k2'], 'think'], [R['o1'], 'grin'], [R['p1'], 'shock'], [R['p3'], 'laugh']]),
  RO.turbine(parle=parle(17) + [[OH, OH + .8]], jambes=[[0, 'droit'], [R['p1'], 'saute'], [R['p2'], 'droit']], geste=[[0, 'coeur'], [R['h3'], 'hausse'], [R['i1'], 'coeur'], [OH, 'mains_bouche'], [R['l1'], 'coeur'], [R['p1'], 'victoire'], [R['p2'], 'hausse'], [R['p3'], ['salut', 'bras_haut']]], expr=[[0, 'smile'], [R['h3'], 'think'], [OH, 'shock'], [R['l1'], 'nervous'], [R['p1'], 'grin'], [R['p3'], 'laugh']]),
  RO.klaxon(parle=parle(18) + [[OH, OH + .8]], tient_t=[[0, [None, None]], [R['p3'], [None, 'arrosoir_verse']]], geste=[[0, ['hanche', 'salut']], [R['i1'], 'repos'], [OH, 'joues'], [R['l1'], 'repos'], [R['p2'], ['hanche', 'bras_haut']], [R['p3'], ['paume', 'bras_haut']]], expr=[[0, 'grin'], [R['i1'], 'stern'], [OH, 'shock'], [R['l1'], 'nervous'], [R['p2'], 'grin'], [R['p3'], 'laugh']]),
  RO.inspecteur(parle=parle(10, 14), marche=1.7, marche_t=[[R['i1'], R['i2']]], tient_t=[[0, [None, None]], [R['l1'], [None, 'compteur1']], [w(13, 'humains') - .1, [None, 'compteur2']], [w(14, 'Voilà') - .15, [None, 'compteur1']], [R['n1'], [None, None]]],
    geste=[[0, 'repos'], [R['i2'], ['repos', 'visiere']], [R['i3'], 'frotte'], [R['i4'], 'mains_hanches'], [R['j1'], ['hanche', 'salut']], [R['j2'], ['dos', 'index_haut']], [R['l1'], ['dos', 'gobelet']], [R['l2'], ['dos', 'tend']], [R['l3'], ['paume', 'gobelet']], [R['m1'], ['menton', 'gobelet']], [w(14, 'Je') - .05, ['tend', 'gobelet']], [R['m2'], ['pouce', 'gobelet']], [R['n1'], 'dos'], [R['n2'], ['dos', 'menton']], [R['o3'], ['dos', 'pointe']], [R['p1'], 'hausse'], [R['q1'], ['dos', 'visiere']]],
    expr=[[0, 'stern'], [R['j1'], 'sly'], [R['j2'], 'stern'], [R['l1'], 'sly'], [R['l3'], 'think'], [R['m2'], 'smile'], [R['n1'], 'stern'], [R['o3'], 'angry'], [R['p1'], 'shock'], [R['p3'], 'think'], [R['q1'], 'think']]),
  peur(3, 'repos'), peur(6, 'coeur'), peur(8, 'bras_croises'), peur(11, 'repos'), peur(13, 'coeur'),
], D)

# ---- C : la place. La bulle, le mot sur le frigo, la menace
RO.ecrire(K + 'p_C.json', [
  RO.hero(geste=[[0, 'repos'], [R['s2'], 'coeur'], [R['u1'], 'repos'], [R['u3'], ['repos', 'gratte']], [R['x2'], 'dos'], [R['x3'], 'coeur'], [R['y2'], ['repos', 'salut']], [R['z1'], ['repos', 'gratte']], [R['z2'], ['repos', 'pointe']], [R['z3'], 'hausse']],
    expr=[[0, 'nervous'], [R['s2'], 'scared'], [R['u1'], 'nervous'], [R['u3'], 'shock'], [R['x2'], 'nervous'], [R['x3'], 'scared'], [R['y2'], 'smile'], [R['y2'] + 1.0, 'sad'], [R['z1'], 'grin'], [R['z2'], 'smile'], [R['z3'], 'nervous']]),
  RO.hero('reve', tient_t=[[0, [None, None]], [R['t3'], [None, 'soupe']]], geste=[[0, ['tend', 'tend']], [R['t2'], ['pointe', 'repos']], [R['t3'], ['paume', 'gobelet']]], expr=[[0, 'shock'], [R['t2'], 'think'], [R['t3'], 'sad']]),
  RO.puce(parle=parle(23), geste=[[0, 'repos'], [R['r2'], 'joues'], [R['s1'], 'coeur'], [R['u1'], ['hanche', 'pointe']], [R['u2'], 'repos'], [R['u3'], ['repos', 'menton']], [R['x3'], 'repos']], expr=[[0, 'grin'], [R['r2'], 'laugh'], [R['u1'], 'think'], [R['u2'], 'smile'], [R['u3'], 'shock'], [R['x3'], 'nervous']]),
  RO.maman(geste=[[0, 'coeur'], [R['x3'], 'supplie'], [R['x4'], 'coeur']], expr=[[0, 'nervous'], [R['x3'], 'scared'], [R['x4'], 'scared']]),
  RO.maman('maman0', geste=[[0, 'repos']], expr=[[0, 'neutral']], jambes=False),
  RO.klaxon(parle=parle(27), geste=[[0, ['hanche', 'gobelet']], [R['w1'], ['bras_haut', 'bras_haut']], [R['w2'], ['repos', 'visiere']], [w(27, 'TUT') - .05, 'victoire'], [E[27] + .1, 'repos']], expr=[[0, 'smile'], [R['w1'], 'think'], [R['w2'], 'grin'], [w(27, 'TUT') - .05, 'laugh'], [E[27] + .1, 'content']], jambes=[[0, 'droit']]),
  RO.turbine(geste=[[0, 'coeur']], expr=[[0, 'smile'], [R['x1'], 'nervous']]), RO.boulon(geste=[[0, 'mains_hanches'], [R['x3'], 'frotte']], expr=[[0, 'think'], [R['x1'], 'nervous']]),
  RO.inspecteur(parle=parle(21, 24, 28), geste=[[0, ['hanche', 'tend']], [R['s1'], ['repos', 'paume']], [R['s2'], 'coeur'], [R['u2'], ['dos', 'index_haut']], [R['x1'], ['dos', 'index_haut']], [R['x2'], ['hanche', 'tend']], [R['x3'], ['dos', 'pointe']], [R['x4'], ['tend', 'tend']]], expr=[[0, 'sly'], [R['s1'], 'smile'], [R['s2'], 'content'], [R['u2'], 'stern'], [R['x1'], 'stern'], [R['x3'], 'angry']]),
], D)
