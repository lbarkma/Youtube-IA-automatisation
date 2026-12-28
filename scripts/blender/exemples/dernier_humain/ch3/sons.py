# Sons du chapitre 3 (cantine, amphi, garage).
from temps import D, DEB as R, E, FIN, T, w
M = lambda a, b, v=.5: {'type': 'marimba', 'debut': a, 'fin': b, 'volume': v}
B = [[0, 'whoosh', .3], [w(0, 'branchent'), 'bip', .4], [w(0, 'branchent') + .22, 'bip', .35], [w(0, 'branchent') + .4, 'bip', .3], [w(0, 'branches') + .1, 'plop', .5], [R['b2'], 'pop', .25], [T[2], 'allume', .25], [w(2, 'bug'), 'bip', .35], [R['d3'] - .02, 'pop', .3], [E[5] + .06, 'tic', .4], [w(7, 'fraise') - .05, 'pop', .4],
     [T[9], 'pas', .7], [T[9] + .45, 'pas', .7], [T[9] + .9, 'pas', .7], [w(9, '3') - .05, 'bip', .6], [w(11, 'claque') + .02, 'clap', .8], [w(11, 'claque') + .52, 'clap', .6], [w(11, 'claque') + .54, 'metal', .4], [w(11, 'avales') + .1, 'plop', .55], [E[11] + .02, 'gargouille', .4, .5],
     [R['j1'], 'whoosh', .3], [w(12, 'brosse') - .05, 'pop', .4], [w(13, 'bouche'), 'tic', .4], [E[14] + .02, 'tic', .4], [w(16, 'dents') - .02, 'pop', .3], [w(16, 'yeux') - .02, 'plop', .3], [w(16, 'explose') - .02, 'boing', .35]]
B += [[w(17, x) - .02, 'tic', .55] for x in 'ATCHOU'] + [[w(17, 'M') - .02, 'cloche', .2, 1.0]]
B += [[R['p1'] + .15 * k, 'tic', .25] for k in range(8)] + [[w(19, 'Une') + .35, 'plop', .5], [w(19, 'Deux') + .35, 'plop', .5]] + [[w(21, 'ouvre') + .16 * k, 'porte', .3] for k in range(4)]
B += [[w(21, 'climatisation') - .1, 'souffle', .5, 2.2], [w(21, 'geler') - .1, 'gel', .5], [T[22], 'gel', .3, .6],
      [R['u1'], 'whoosh', .3], [w(23, 'contrôle') - .05, 'toc', .5], [w(23, 'mécanicien') - .05, 'metal', .45], [T[24] - .04, 'metal', .3], [E[25] + .05, 'tic', .4], [w(26, 'Oh') - .05, 'pop', .35], [E[27] + .04, 'tic', .4], [E[29] + .04, 'tic', .4]]
B += [[w(30, 'cœur') + .55 * k, 'coeur', .9] for k in range(6)] + [[T[31] - .2, 'coeur', .5], [E[31] + .15, 'coeur', .8]] + [[T[32] - .04, 'pop', .35], [w(33, 'tamponne') + .05, 'tampon', .9], [w(33, 'Bon') - .05, 'pop', .3], [w(33, 'tamponne', 1) + .05, 'tampon', .8], [E[34] - .1, 'metal', .3]]
MUS = [M(0, T[1] - .1), M(T[2], T[3] - .15), M(T[6], T[9] - .2), M(T[12] - .05, T[14] - .15), M(T[15], T[17] - .15), M(T[18], w(18, 'Personne') - .1), M(T[21] - .1, E[22]), M(T[23] - .05, T[24] - .1), M(T[26], w(26, 'Oh') - .15), M(T[32], D)]
AMB = [[0, R['j1'], 'interieur', .12], [R['j1'], R['u1'], 'interieur', .08], [R['u1'], D, 'interieur', .12]]
