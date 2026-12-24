# Sons du chapitre 2 (boulangerie, gare, place). Bruit = [instant, nom, volume, (durée)] ; musique coupée net sur les chutes.
from temps import D, DEB as R, E, FIN, T, w
M = lambda a, b, v=.5: {'type': 'marimba', 'debut': a, 'fin': b, 'volume': v}
B = [[0, 'whoosh', .3], [w(0, 'boulons') - .05, 'metal', .3], [R['b2'], 'whoosh', .2], [w(3, 'vrai'), 'pop', .4], [w(4, 'jette'), 'plop', .4], [w(4, 'poubelle') - .02, 'toc', .4], [w(4, 'Toute') - .02, 'pop', .3], [T[5] - .05, 'pop', .35],
     [R['f1'] + .1, 'pop', .25], [w(7, 'commentaire'), 'bip', .4],
     [T[8] - .05, 'train', .55, 2.6], [R['h1'], 'carillon', .22], [w(9, 'Chapeau') - .02, 'toc', .35], [w(9, 'Gants') - .02, 'toc', .35], [w(9, 'Grand') - .02, 'toc', .35], [w(10, 'UN') - .02, 'toc', .5],
     [T[11], 'ouah', .4], [w(13, 'machine') - .05, 'allume', .4], [w(13, 'compte'), 'bip', .4], [w(13, '2') - .05, 'bip', .6], [w(14, 'Voilà') - .15, 'tic', .6], [R['n1'], 'chuchotis', .25, 1.5], [w(15, "s'arrête"), 'toc', .5],
     [T[16] - .05, 'pop', .35], [R['o3'] + .05, 'plop', .5], [T[18] - .03, 'pouet', .7], [E[19] + .02, 'tic', .4],
     [w(20, 'énorme') - .05, 'bascule', .25], [w(20, 'bulle') + .1, 'plop', .5], [w(22, 'mousse') - .05, 'boing', .25], [w(22, 'soupe') - .05, 'pop', .35], [T[24], 'toc', .5], [E[24] + .05, 'tic', .4],
     [w(25, 'frigo') - .05, 'pop', .3], [w(27, 'TUT') - .03, 'pouet', .6], [w(28, '18') - .05, 'cloche', .35, 1.8], [w(28, 'portique') - .05, 'allume', .4], [w(28, 'zéro') - .02, 'chute', .3], [T[30] - .25, 'whoosh', .25], [w(30, 'vis') - .02, 'tic', .6], [w(30, 'passoire') - .02, 'metal', .4]]
MUS = [M(0, T[5] - .1), M(T[6], T[8] - .25), M(T[13] - .1, T[14] - .1), M(T[16] - .05, R['o3']), M(T[20], E[23]), {'type': 'berceuse', 'debut': T[25] - .1, 'fin': T[27] - .1, 'volume': .5}, M(T[30] - .3, D)]
AMB = [[0, T[8] - .1, 'interieur', .10], [T[8] - .1, R['r1'], 'gare', .10], [R['r1'], D, 'aube', .16]]
