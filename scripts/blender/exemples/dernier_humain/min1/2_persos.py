# Persos de la 1re minute (cartes 2D façon TOI) : /tmp/min1/p_A.json (portique), p_B.json (appartement), p_C.json (ville), et les figurants fixes de la foule.
import os, sys
from pathlib import Path
from temps import CH, D, DEB as R, E, T, parle, w
sys.path.insert(0, str(Path(__file__).resolve().parents[1])); import roles as RO
K = '/tmp/min1/'; VENTRE = [[.16, .46, -.30, .62], [.16, .46, -.34, .54]]

# ---- A : le portique, vendredi
RO.ecrire(K + 'p_A.json', [   # ombre=True : images 1 à 203 seulement (a0 à c1) ; après, le portique vert jaunirait ce gris, les images viennent du rendu avec ombre=False
  RO.hero(ombre=True, parle=parle(7), marche=2.0, marche_t=[[R['e1'], R['e3']]], jambes=[[0, 'droit'], [R['f1'], 'penche'], [R['f2'], 'choc'], [R['g1'], 'droit'], [R['i1'], 'choc']],
    geste=[[0, 'repos'], [R['b2'] + .10, ['repos', 'gratte']], [R['b3'], ['repos', 'pouce']], [R['c1'], 'repos'], [R['d3'], 'frotte'], [R['e1'], 'repos'], [R['e3'], 'coeur'], [R['f1'], VENTRE], [R['f3'], 'repos'], [R['g1'], VENTRE], [R['h1'], 'gratte'], [w(7, 'mise') - .05, 'hausse'], [R['i1'], 'joues']],
    expr=[[0, 'nervous'], [w(0, 'HUMAIN') - .1, 'scared'], [R['a1'], 'nervous'], [R['b3'], 'grin'], [R['d1'], 'nervous'], [R['e3'], 'relief_open'], [R['f1'], 'shock'], [R['f2'], 'scared'], [R['h1'], 'nervous'], [w(7, 'jour'), 'grin'], [E[7] + .4, 'nervous'], [R['i1'], 'shock']]),
  RO.inspecteur(parle=parle(2, 6), tient_t=[[0, [None, 'liste']], [R['g1'], [None, None]]], geste=[[0, ['hanche', 'gobelet']], [R['c1'], ['index_haut', 'gobelet']], [R['d1'], ['hanche', 'gobelet']], [R['g1'], ['hanche', 'menton']], [R['i1'], ['hanche', 'pointe']]], expr=[[0, 'stern'], [R['d3'], 'sly'], [R['e1'], 'stern'], [R['g1'], 'think'], [R['i1'], 'angry']]),
  RO.turbine(parle=[[CH['start'] + .03, CH['end'] - .04]], geste=[[0, 'coeur'], [CH['start'] - .08, 'supplie'], [R['c1'], 'coeur'], [R['f3'], 'supplie'], [R['i1'], 'frotte']], expr=[[0, 'smile'], [CH['start'] - .08, 'grin'], [R['c1'], 'smile'], [R['f3'], 'shock']]),
  RO.boulon(geste=[[0, 'mains_hanches'], [R['f3'], 'gratte'], [R['i1'], 'hausse']], expr=[[0, 'smile'], [R['f3'], 'shock']]),
  RO.passant(1, marche=1.6, marche_t=[[R['d1'], R['d3']]], geste=[[0, 'repos'], [R['d1'] + .5, 'coucou']], expr=[[0, 'smile'], [R['d1'] + .5, 'grin']]),
  RO.passant(3, geste=[[0, 'repos'], [R['f3'], 'hausse'], [R['i1'], 'frotte']], expr=[[0, 'smile'], [R['f3'], 'shock']]), RO.passant(5, geste=[[0, 'coeur'], [R['f3'], 'supplie'], [R['i1'], 'hausse']], expr=[[0, 'smile'], [R['f3'], 'shock']]),
], D)

# ---- B : l'appartement. Quatre dessins du héros : tel qu'il est, + passoire, + peinture, déguisement complet (l'objet apparaît sur sa réponse, caméra posée)
G0 = dict(geste=[[0, ['repos', 'gratte']], [R['k2'], 'repos']], expr=[[0, 'tired']], dort=[[w(12, 'dors') - .05, R['l1']]])
h3 = RO.hero('hero3', deguise=False, passoire=True, geste=[[0, 'repos']], expr=[[0, 'stern']], parle=parle(16)); h3['x']['peinture'] = RO.GRIS
RO.ecrire(K + 'p_B.json', [
  RO.hero('hero1', deguise=False, **G0), RO.hero('hero2', deguise=False, passoire=True, parle=parle(14), geste=[[0, 'bras_croises']], expr=[[0, 'tired']]), h3,
  RO.hero('hero', parle=parle(18, 20), coule=[[R['n1'] - .4, D]], jambes=[[0, 'droit'], [T[20], 'saute'], [R['m1'], 'droit']],
    geste=[[0, 'repos'], [T[20], 'victoire'], [R['m1'], 'repos'], [R['m3'], 'coeur'], [R['m4'], 'dos'], [R['n1'], 'hausse'], [R['o1'], 'repos'], [R['o3'], 'supplie']],
    expr=[[0, 'tired'], [T[20], 'laugh'], [R['m1'], 'smile'], [R['m3'], 'content'], [R['m4'], 'nervous'], [R['n1'], 'nervous'], [w(22, 'coule') - .05, 'scared'], [R['n3'], 'grin'], [R['o1'], 'smile'], [R['o3'], 'scared']]),
  RO.maman(parle=parle(13, 15, 17, 19, 23), tient_t=[[0, [None, 'passoire']], [T[14], [None, None]], [R['l3'], [None, 'pinceau']], [R['l5'], [None, None]], [R['m1'], [None, 'verre']], [R['m3'], [None, None]]],
    geste=[[0, ['hanche', 'gobelet']], [T[14], ['hanche', 'pouce']], [R['l3'], ['hanche', 'poing']], [R['l5'], ['hanche', 'index_haut']], [R['l7'], 'coeur'], [R['m1'], ['hanche', 'gobelet']], [R['m3'], ['tend', 'tend']], [R['m4'], ['dos', 'chut']], [R['n1'], 'mains_hanches'], [R['n3'], ['hanche', 'hausse']], [R['o1'], 'coeur'], [R['o3'], 'supplie']],
    expr=[[0, 'smile'], [R['l7'], 'content'], [R['m1'], 'smile'], [R['m3'], 'content'], [R['m4'], 'sly'], [R['n1'], 'shock'], [R['n3'], 'grin'], [R['o1'], 'smile'], [R['o3'], 'nervous']]),
  RO.puce(parle=parle(22), jambes=[[0, 'droit'], [R['o1'], 'saute'], [w(24, 'Elle') - .05, 'droit']], geste=[[0, 'coucou'], [R['l1'], 'repos'], [R['m2'], 'coeur'], [R['n1'], ['hanche', 'pointe']], [R['o1'], 'victoire'], [w(24, 'Elle') - .05, 'hausse'], [R['o3'], ['hanche', 'salut']]],
    expr=[[0, 'grin'], [R['m2'], 'smile'], [R['n1'], 'think'], [R['o1'], 'laugh'], [w(24, 'Elle') - .05, 'neutral'], [R['o3'], 'grin']]),
], D)

# ---- C : la ville
REV = w(9, 's\'allume')
dodo = lambda i: RO.passant((0, 1, 2, 4, 5)[i], f'dodo{i}', dort=[[0, REV + .06 * i]], geste=[[0, 'repos'], [REV + .06 * i, 'victoire']], expr=[[0, 'calm'], [REV + .06 * i, 'laugh']], jambes=[[0, 'droit'], [REV + .06 * i + .1, 'saute']])
RO.ecrire(K + 'p_C.json', [dodo(i) for i in range(5)] + [
  RO.hero(parle=parle(26), marche=1.8, marche_t=[[R['x2'], R['y1'] + .55]], geste=[[0, 'repos'], [R['s2'], ['repos', 'salut']], [R['s3'], 'repos'], [R['u1'], 'supplie'], [R['u2'], 'frotte'], [R['x1'], 'coeur'], [R['x2'], ['repos', 'pouce']], [R['y1'], 'repos'], [w(32, "s'arrête") - .05, ['dos', 'salut']]],
    expr=[[0, 'smile'], [R['s2'], 'grin'], [R['s3'], 'smile'], [R['u1'], 'shock'], [R['u2'], 'scared'], [R['x1'], 'relief'], [R['x2'], 'grin'], [w(32, "s'arrête"), 'nervous']]),
  RO.turbine(parle=parle(25, 27), geste=[[0, 'coucou'], [R['s2'], 'coeur'], [R['s3'], 'coucou'], [E[27] + .1, 'coeur']], expr=[[0, 'grin']]),
  RO.klaxon(parle=parle(28, 30), tient_t=[[0, [None, None]], [R['u1'], [None, 'detecteur']], [R['v1'], [None, 'detecteur_x']]], geste=[[0, ['hanche', 'bras_haut']], [R['u1'], ['hanche', 'tend']], [R['v1'], ['repos', 'gobelet']], [w(30, 'Circulez') - .06, ['salut', 'gobelet']], [R['x1'], ['pouce', 'gobelet']]],
    expr=[[0, 'angry'], [R['u1'], 'stern'], [R['v1'], 'think'], [w(30, 'Circulez') - .06, 'smile'], [R['x1'], 'sly']]),
  RO.inspecteur(geste=[[0, 'dos']], expr=[[0, 'stern']]),
  RO.passant(10, 'cafe', tient_t=[[0, ['journal', 'cafe']]], geste=[[0, ['lit', 'gobelet']], [w(10, 'Sans') - .05, 'hausse']], expr=[[0, 'content'], [w(10, 'Sans') - .05, 'think']]),
  RO.passant(11, 'laisse', marche=1.7, tient_t=[[0, [None, 'laisse']]], geste=[[0, ['repos', 'gobelet']]], expr=[[0, 'content']]),
  RO.passant(12, 'arrose', tient_t=[[0, [None, 'arrosoir_verse']]], geste=[[0, ['hanche', 'tend']]], expr=[[0, 'content']]),
  RO.passant(14, 'chien', geste=[[0, 'coucou']], expr=[[0, 'grin']]),
], D, marge=520)

# ---- figurants fixes : 12 robots × 2 expressions (un seul dessin chacun, dupliqué dans la foule)
RO.ecrire(K + 'p_foule.json', [RO.passant(i, f'f{i:02d}', geste=[[0, ('repos', 'coeur', 'repos', 'mains_hanches')[i % 4]]], expr=[[0, ('smile', 'neutral', 'content')[i % 3]]]) for i in range(20)], 1 / 24, 1)
