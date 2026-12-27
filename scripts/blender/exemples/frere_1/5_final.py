# Assemblage final : python 5_final.py <montage.mp4> <voix.wav> <captions.json> <sortie.mp4>
import json, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI), str(ICI.parents[1])]
import final_short as FS
from temps import D, DEB as R, E, FIN, T, w
B = [[.02, 'pop', .8], [.05, 'cloche', .22, 2.0]] + [[R[n] - .1, 'whoosh', .26] for n in ('a1', 'a2', 'a4', 'b1', 'c1', 'c2', 'd1', 'd2', 'e1', 'f1', 'g1', 'g2', 'h2', 'i1', 'i3', 'k1', 'k3', 'k4', 'l1', 'l2', 'm2', 'n1', 'n2', 'o1', 'o2', 'p1', 'p3', 'q1', 'v1', 'v3')]
B += [[R['b1'] + .02, 'toc', .8], [R['b1'] + .05, 'carillon', .32], [R['c2'] + .02, 'pop', .8], [R['d2'] + .04, 'pop', .6], [R['d3'], 'pop', .9], [R['d3'] + .02, 'cloche', .3, 1.2]]
B += [[R['f1'] + .20 + .085 * k, 'tic', .55] for k in range(7)] + [[R['f2'] + .06, 'cloche', .36, 1.4], [R['h2'], 'cloche', .22, 1.6]]
B += [[R['i1'] + .02, 'toc', .7], [w(10, 'un') - .10, 'pop', .9], [w(10, 'un') - .08, 'cloche', .4, 2.0], [R['k2'], 'tenue', .22, 1.4], [R['k4'] + .1, 'pop', .6], [R['k4'] + .12, 'cloche', .26, 1.4]]
B += [[R['m2'], 'carillon', .26], [R['n2'] + .04, 'pop', .5], [R['n3'], 'carillon', .22], [R['o2'], 'pop', .5]] + [[R['p1'] + .22 * k, 'tic', .7] for k in range(5)] + [[R['q1'], 'cloche', .26, 1.8]]
B += [[w(18, 'A'), 'pop', .8], [w(18, 'B'), 'pop', .8], [R['v4'], 'carillon', .3], [R['z'], 'pop', .7]]
M = lambda k, a, b, v=.5: {'type': k, 'debut': a, 'fin': b, 'volume': v}
FS.assembler(*sys.argv[1:5], D, B, [[0, D, 'interieur', .16]],
             [M('marimba', 0, R['f1']), M('marimba_mineur', R['f1'], R['g1'], .48), M('marimba', R['g1'], R['h1']), M('marimba_mineur', R['h1'], R['m1'], .48), M('marimba', R['m1'], R['o1'], .45), M('marimba_mineur', R['o1'], R['v1'], .48), M('marimba', R['v1'], D, .5)],
             [(w(18, 'A') - .05, R['z'], 'A', 'Tout avouer à Papa', FS.ROUGE), (w(18, 'B') - .05, R['z'], 'B', 'Te taire, filer chez Léa', FS.BLEU)],
             'fois|grand|frère|puni|vase|un|frites|vingt|quarante|nul|voiture|voyage|fini|rayure|rouge|vélo|moi|petit|jamais|protège|six|gâteau|promis|train|heure|parles|place',
             hauteurs=[(R[n], FIN[n], y) for n, y in json.load(open(ICI / 'hauteurs.json')).items()], y_choix=(1500, 1630))   # hauteurs mesurées dans la scène (HAUT=…)
