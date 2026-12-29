# Assemblage final : python 5_final.py <montage.mp4> <voix.wav> <captions.json> <sortie.mp4>
import json, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI), str(ICI.parents[1])]
import final_short as FS
from temps import D, DEB as R, E, FIN, T, w
B = [[.02, 'pop', .6], [R['a1'], 'whoosh', .22]] + [[R[n] - .1, 'whoosh', .22] for n in ('b1', 'b3', 'c2', 'd1', 'd2', 'e1', 'e3', 'f1', 'g1', 'h1', 'i1', 'j1', 'j4', 'k1', 'k2', 'l1', 'm1', 'v1')]
B += [[R['b1'] + .12 * k, 'pop', .40] for k in (.5, 1.8, 3.1)] + [[R[n] + .03, 'pop', .5] for n in ('c3', 'd4', 'f2', 'g3', 'g4', 'i3', 'i4', 'k4')] + [[E[3] + .05, 'boing', .30], [R['b2'] + .05, 'boing', .26]]
B += [[R['d5'] + .30, 'plop', .75], [R['d5'] + .60, 'plop', .75], [R['d6'] + .02, 'boing', .30], [R['e2'] + .10, 'tic', .6], [R['e2'] + .55, 'tic', .6], [R['e2'] + 1.0, 'tic', .6], [R['f3'] + .1, 'tic', .3], [R['f3'] + 1.1, 'tic', .3]]
B += [[R['g1'] + .25, 'toc', .35], [R['g4'] + .25, 'coeur', .5], [R['g4'] + .95, 'coeur', .55], [R['g5'] + .10, 'coeur', .6], [R['h2'], 'pop', .4], [R['h3'], 'pop', .4], [R['h4'], 'pop', .4], [R['i4'] + .3, 'coeur', .45]]
B += [[R['j1'] + .15 + .32 * k, 'pas', .35] for k in range(4)] + [[R['j4'] + .2, 'bip', .16], [R['j6'] + .02, 'toc', .3], [R['k1'] + .75, 'toc', .45], [R['k2'] + .30, 'toc', .45], [R['k3'] + .5, 'toc', .35], [R['k5'] + .12, 'souffle', .20], [R['k6'] + .3, 'coeur', .4], [R['k6'] + 1.1, 'coeur', .45], [R['l2'], 'coeur', .55], [R['m1'], 'porte', .35], [R['m2'] + .5, 'coeur', .4], [w(26, 'A'), 'pop', .8], [w(26, 'B'), 'pop', .8], [R['z'], 'coeur', .6]]
M = lambda k, a, b, v=.5: {'type': k, 'debut': a, 'fin': b, 'volume': v}
FS.assembler(*sys.argv[1:5], D, B, [[0, R['d1'], 'aube', .16], [R['d1'], R['j1'], 'interieur', .14], [R['j1'], R['k1'], 'aube', .18], [R['k1'], D, 'interieur', .13]],
             [M('marimba', 0, R['f2'], .44), M('marimba_mineur', R['f2'], R['g1'], .38), M('marimba_mineur', R['g3'], R['k1'], .42), M('marimba_mineur', R['k1'], D, .46)],
             [(w(26, 'A') - .05, R['z'] + 9, 'A', 'Tu souffles ton prénom', FS.ROUGE), (w(26, 'B') - .05, R['z'] + 9, 'B', 'Tu fais semblant', FS.BLEU)],
             "mamie|penser|régales|josiane|coupe|gâteau|faim|deux|seul|l'heure|dimanche|file|autre|chose|appelle|t'appelle|grand|bien|été|parler|minutes|dire|venu|bouton|cherche|souffles|prénom|rien|comment",
             hauteurs=[(R[n], FIN[n], y) for n, y in json.load(open(ICI / 'hauteurs.json')).items()], y_choix=(1500, 1630))
