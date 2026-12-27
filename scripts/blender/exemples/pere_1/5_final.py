# Assemblage final : python 5_final.py <montage.mp4> <voix.wav> <captions.json> <sortie.mp4>
import json, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI), str(ICI.parents[1])]
import final_short as FS
from temps import D, DEB as R, E, FIN, T, w
u, q = w(8, 'et') - .04, w(4, 'quarante') + .20
B = [[.02, 'pop', .8], [.05, 'cloche', .22, 2.0]] + [[R[n] - .1, 'whoosh', .26] for n in ('a1', 'a2', 'a3', 'a4', 'b1', 'b3', 'c1', 'c2', 'd1', 'e1', 'f1', 'g2', 'i1', 'i2', 'j2', 'j3', 'j4', 'k2', 'l3', 'l4', 'm1', 'm3', 'm4', 'n1', 'n2', 'p1', 'v1', 'v3')]
B += [[R['b1'] + .04, 'pop', .6], [R['b1'] + .06, 'cloche', .22, 1.4], [R['b2'] + .02, 'pop', .6], [w(3, 'deux') - .06, 'pop', .8]] + [[R['d1'] + .12 + .07 * k, 'tic', .4] for k in range(int((q - R['d1'] - .12) / .07))] + [[q, 'cloche', .34, 1.8]]
B += [[R['f2'], 'toc', .4], [R['h1'] + .55, 'porte', .6], [u, 'pop', .8], [u + .02, 'cloche', .30, 1.6], [R['i1'] + .04, 'toc', .6], [R['i2'] + .04, 'pop', .5]] + [[R['i3'] + .04 + .167 * k, 'pas_suite', .30] for k in range(1)]
B += [[R['j1'] + .1, 'tenue', .16, 1.4], [R['j2'] + .04, 'pop', .4], [R['j3'] + .04, 'pop', .4], [R['j4'] + .02, 'cloche', .20, 1.6], [R['j5'] + .02, 'toc', .5], [R['l4'], 'carillon', .22]]
B += [[R['m1'] + .0, 'vibreur', .35], [R['m4'] + .04, 'pop', .5]] + [[R['n2'] + .15 + .3 * k, 'tic', .55] for k in range(5)]
B += [[R['p1'] + .02, 'cloche', .20, 1.8], [w(16, 'A'), 'pop', .8], [w(16, 'B'), 'pop', .8], [R['v2'], 'carillon', .20], [R['v4'], 'applaudissements', .22], [R['z'], 'pop', .7]]
M = lambda k, a, b, v=.5: {'type': k, 'debut': a, 'fin': b, 'volume': v}
FS.assembler(*sys.argv[1:5], D, B, [[0, D, 'interieur', .14]],
             [M('marimba_mineur', 0, R['b1'], .46), M('marimba', R['b1'], R['d1'], .46), M('marimba_mineur', R['d1'], R['l3'], .42), M('marimba', R['l3'], R['n1'], .46), M('marimba_mineur', R['n1'], R['v1'], .42), M('marimba', R['v1'], D, .5)],
             [(w(16, 'A') - .05, R['z'], 'A', 'Monter avec Papa', FS.ROUGE), (w(16, 'B') - .05, R['z'], 'B', 'Courir aider Théo', FS.BLEU)],
             "fois|père|pleuré|cachette|naissance|un|l'oignon|rentrée|deux|quarante|route|semaines|jamais|mange|porte|repas|camion|dessins|anniversaires|rouge|ratés|papa|rien|pleure|montes|petit|nuit|spectacle|coupe|promis|cinq|minutes|pleurer|théo",
             hauteurs=[(R[n], FIN[n], y) for n, y in json.load(open(ICI / 'hauteurs.json')).items()], y_choix=(1500, 1630))   # hauteurs mesurées dans la scène (HAUT=…)
