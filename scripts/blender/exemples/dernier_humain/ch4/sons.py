# Sons du chapitre 4 (l'appartement, la chambre, la boulangerie, le détecteur, la gare la nuit).
from temps import D, DEB as R, E, FIN, T, w
M = lambda a, b, v=.5: {'type': 'marimba', 'debut': a, 'fin': b, 'volume': v}
X = lambda a, b, v=.55: {'type': 'berceuse', 'debut': a, 'fin': b, 'volume': v}
def tictac(a, b, v=.45): return [[a + .5 * k, 'tic', v * (1 if k % 2 else .8)] for k in range(int((b - a) / .5))]
B = [[0, 'whoosh', .25], [w(0, 'trois') - .02, 'pop', .35], [T[1] - .03, 'toc', .4], [w(2, 'pois') - .1, 'billes', .35, .7], [w(2, 'Dans') - .05, 'plop', .35], [T[3] - .15, 'gel', .4, .7], [T[4] - .03, 'toc', .4], [w(5, 'réveil') - .1, 'metal', .4], [T[6] - .03, 'toc', .4], [E[7] + .04, 'tic', .4], [R['i3'] + .15, 'plop', .3]]
B += tictac(w(5, 'Tic') - .05, T[6] - .3)
B += [[T[11] - .22, 'coeur', .8], [E[11] + .02, 'coeur', .8], [w(13, 'bzzz'), 'bip', .3], [w(13, 'Le', 1), 'coeur', .6], [E[16] + .02, 'bip', .3],
      [R['r1'], 'whoosh', .3], [w(17, 'monde') + .1, 'chuchotis', .3, .8], [w(18, 'POUM') - .02, 'coeur', .8], [E[18] + .05, 'tic', .5], [E[18] + .5, 'tic', .5], [T[19], 'metal', .3], [w(19, 'grille') - .02, 'cloche', .25, .9], [w(21, 'TUT') - .03, 'pouet', .7], [w(23, 'Courroie') - .02, 'metal', .3]]
B += [[T[24] + .28 * k, 'coeur', .45] for k in range(6)]
SONNE = [w(26, 'sonne') - .05, w(27, 'sonne') - .05, w(27, 'sonne', 1) - .05]
B += [[SONNE[0], 'alarme', .22, .8], [SONNE[1], 'alarme', .28, .8], [SONNE[2], 'alarme', .38, 1.1], [w(27, 'rampant') - .1, 'pas', .3], [w(27, 'rampant') + .15, 'pas', .3], [w(30, 'tremblent') - .05, 'metal', .15, .3], [w(30, 'tremblent') + .12, 'metal', .12, .3], [w(30, 'tremblent') + .27, 'metal', .1, .3], [T[32] - .05, 'porte', .25]]
B += [[T[33] - .2, 'carillon', .25], [w(33, 'sac') - .02, 'pop', .25], [w(33, 'passoire') - .02, 'metal', .25], [w(33, 'billet') - .02, 'pop', .25]] + [[T[34] + .42 * k, 'pas', .5] for k in range(4)] + [[w(34, '12') - .05, 'toc', .4], [w(35, 'clé') - .02, 'metal', .2, .3], [w(35, 'ouverte') - .05, 'porte', .3], [w(35, 'Vides') - .05, 'toc', .35], [E[36] + .02, 'billes', .3, .4], [T[40] - .05, 'train', .6, 3.0]]
MUS = [M(0, T[3] - .2), M(T[4], w(5, 'Tic') - .15), X(T[8] - .25, T[9] - .15), M(T[10] - .2, T[11] - .3), X(w(13, 'Le', 1) - .1, E[13] + .1, .5), M(T[17] - .15, T[18] - .1), M(T[21] - .05, T[23] - .1), M(T[24] - .1, R['aa3'] - .1), X(w(30, 'Mais') - .1, E[32], .5), X(T[36] - .2, T[40] - .2, .6), X(T[41] - .15, D, .6)]
AMB = [[0, R['r1'], 'interieur', .10], [R['r1'], R['aa1'], 'interieur', .06], [R['aa1'], R['hh1'], 'interieur', .10], [R['hh1'], D, 'nuit', .10]]
