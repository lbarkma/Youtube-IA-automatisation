# Assemblage final : python 5_final.py <montage.mp4> <voix.wav> <captions.json> <sortie.mp4>
import json, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI), str(ICI.parents[1])]
import numpy as np
import final_short as FS
from temps import D, DEB as R, E, FIN, T, w
TICS = lambda a, b, v=.45: [[float(t), 'tic', v] for t in np.arange(a, b, .06)]   # le chiffre qui défile
tr = w(4, 'trois') - .06; pl = w(8, 'plouf') - .02
B = [[.02, 'pop', .8], [.05, 'cloche', .22, 2.0]] + [[R[n] - .1, 'whoosh', .26] for n in ('a1', 'a2', 'a3', 'b1', 'c1', 'c3', 'e1', 'h1', 'h3', 'h4', 'i1', 'j1', 'k3', 'm1', 'n1', 'o1', 'p1', 'p2', 'v1', 'v2')]
B += [[R['a2'] + .10 + .11 * k, 'pop', .32] for k in range(7)]   # les photos s'effacent
B += [[R['b1'], 'carillon', .3], [R['b2'], 'pop', .7]] + TICS(R['c4'] + .05, tr - .05) + [[tr, 'pop', .9], [tr + .02, 'cloche', .4, 2.2]]
B += [[R['e3'], 'tenue', .24, 1.0], [R['f1'] + .04, 'pop', .9], [R['f1'] + .06, 'cloche', .36, 1.8], [R['h2'], 'toc', .4], [R['h3'], 'carillon', .3], [pl, 'eau', .8], [pl, 'plop', .6], [R['i2'], 'pop', .7]]
B += [[R[n], 'pop', .75] for n in ('j1', 'j2', 'j3')] + [[R['j3'] + .05, 'carillon', .3], [R['k2'], 'tenue', .2, 1.8]]
B += [[R['m1'], 'toc', .5], [R['m1'] + .12, 'toc', .45]] + [[R['n0'] + .22 * k, 'tic', .8] for k in range(4)] + TICS(R['n2'] + .15, R['n3']) + TICS(R['n3'] + .1, R['n4'] - .06) + [[R['n4'], 'pop', .8], [R['n4'] + .02, 'cloche', .34, 1.8]]
B += [[w(17, 'A'), 'pop', .8], [w(17, 'B'), 'pop', .8]] + TICS(R['v1'] + .15, R['v1'] + .9, .4) + [[R['z'], 'pop', .7]]
M = lambda k, a, b, v=.5: {'type': k, 'debut': a, 'fin': b, 'volume': v}
FS.assembler(*sys.argv[1:5], D, B, [[0, D, 'interieur', .16]],
             [M('marimba', 0, R['c4']), M('marimba_mineur', R['c4'], R['h1'], .5), M('marimba', R['h1'], R['k1']), M('marimba_mineur', R['k1'], R['k4'], .42), M('marimba', R['k4'], R['n1'], .45), M('marimba_mineur', R['n1'], R['p2'], .5), M('marimba', R['p2'], D, .5)],
             [(w(17, 'A') - .05, R['z'], 'A', 'Rester avec Papi', FS.ROUGE), (w(17, 'B') - .05, R['z'], 'B', 'Partir avec Léa', FS.BLEU)],
             'souvenirs|papi|mille|photos|trois|pain|deux|album|vélo|étang|plouf|grenouille|dix|cinquante|cent|quelqu|raconter|vacances|concert|heure|vingt|demain|souviendrai|souvenir',
             hauteurs=[(R[n], FIN[n], y) for n, y in json.load(open(ICI / 'hauteurs.json')).items()], y_choix=(1500, 1630))   # hauteurs mesurées dans la scène (HAUT=…)
