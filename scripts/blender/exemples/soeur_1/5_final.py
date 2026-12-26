# Assemblage final : python 5_final.py <montage.mp4> <voix.wav> <captions.json> <sortie.mp4>
import json, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI), str(ICI.parents[1])]
import numpy as np
import final_short as FS
from temps import D, DEB as R, E, FIN, T, w
TICS = lambda a, b, v=.45: [[float(t), 'tic', v] for t in np.arange(a, b, .06)]   # le chiffre qui défile
B = [[.02, 'pop', .8], [.05, 'cloche', .22, 2.0]] + [[R[n] - .1, 'whoosh', .26] for n in ('a1', 'a2', 'b1', 'c1', 'd1', 'd2', 'e2', 'f2', 'g1', 'h1', 'h4', 'k1', 'l1', 'm1', 'v1', 'v3')]
B += [[R['a3'], 'pop', .4], [R['b1'], 'carillon', .3], [w(1, 'trois') - .05, 'pop', .7], [R['c1'], 'pop', .45], [R['c3'] + .2, 'tic', .6]]
B += TICS(R['d1'] + .12, R['d1'] + .55) + [[R['d1'] + .55, 'pop', .6]] + TICS(R['e1'] + .10, R['e1'] + .48) + [[R['e1'] + .48, 'pop', .7], [R['e2'], 'tenue', .26, 1.2]]
B += [[R['f2'] + .05, 'carillon', .24], [R['f3'], 'pop', .5], [R['g2'], 'toc', .35]]
B += TICS(R['h1'] + .25, w(10, 'UN') - .12, .5) + [[w(10, 'UN') - .05, 'pop', .9], [w(10, 'UN'), 'cloche', .4, 2.4], [R['h4'], 'pop', .5]]
B += [[R['k1'], 'cloche', .34, 1.0], [R['k1'] + .30, 'cloche', .26, 1.2], [R['k2'], 'toc', .5], [R['k3'], 'toc', .45], [R['l1'] + .05, 'tenue', .22, 1.4], [R['l3'], 'pop', .45]]
B += [[w(16, 'A'), 'pop', .8], [w(16, 'B'), 'pop', .8], [R['v2'], 'carillon', .22]] + TICS(R['v1'] + .15, R['v2'] + .05, .4) + [[R['z'], 'pop', .7]]
M = lambda k, a, b, v=.5: {'type': k, 'debut': a, 'fin': b, 'volume': v}
FS.assembler(*sys.argv[1:5], D, B, [[0, D, 'interieur', .16]],
             [M('marimba', 0, R['e2']), M('marimba_mineur', R['e2'], T[9], .5), M('marimba', T[9], R['h1'], .45), M('marimba_mineur', R['h1'], R['h3'], .52), M('marimba', R['h3'], R['k1']), M('marimba_mineur', R['k1'], D, .5)],
             [(w(16, 'A') - .05, E[16] - .10, 'A', 'Rester jouer avec elle', FS.ROUGE), (w(16, 'B') - .05, E[16] - .10, 'B', 'Accompagner Théo', FS.BLEU)],
             'fois|sœur|jouer|joues|trois|cents|deux|cinquante|un|plus|tard|sweat|jamais|rien|maintenant|théo|avion|an|australie|valise',
             hauteurs=[(R[n], FIN[n], y) for n, y in json.load(open(ICI / 'hauteurs.json')).items()], y_choix=(1500, 1630))   # hauteurs mesurées dans la scène (HAUT=…)
