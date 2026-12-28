# Assemblage final : python 5_final.py <montage.mp4> <voix.wav> <captions.json> <sortie.mp4>
import json, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI), str(ICI.parents[1])]
import final_short as FS
from temps import D, DEB as R, E, FIN, T, w
d1 = R['d1'] + .30
B = [[.02, 'pop', .8], [.05, 'cloche', .22, 2.0]] + [[R[n] - .1, 'whoosh', .26] for n in ('a1', 'a2', 'a3', 'a4', 'b3', 'c1b', 'c2', 'd1', 'e1', 'e2', 'e3', 'f1', 'g1', 'i1', 'i2', 'i3', 'j1', 'n1', 'n3', 'v1', 'v3')]
B += [[R['a4'] + .04, 'pop', .6], [T[1] + .06, 'pop', .6], [w(1, 'sans'), 'pop', .6], [R['b3'] + .02, 'toc', .5], [R['c3'] + .04, 'toc', .4], [R['c4'] + .06, 'pop', .4]]
B += [[t, 'tic', .55] for t in (d1, d1 + .22, d1 + .42, d1 + .58)] + [[d1 + .62, 'cloche', .22, 1.6], [R['f2'] + .03, 'cloche', .18, 1.8], [R['f3'] + .05, 'pop', .5], [T[7] + .10, 'tic', .5], [w(7, 'quand'), 'tic', .5], [R['h1'] + .02, 'toc', .5]]
B += [[R[n] - .06, 'porte', .7] for n in ('h3', 'i3', 'j1', 'v4')] + [[R[n] + .05 + .17 * k, 'pas_suite', .28] for n in ('h2', 'v3') for k in range(1)] + [[R['i2'] + .05, 'pop', .8], [R['i3'] + .05, 'pop', .8]]
B += [[R['l2'] + .05, 'tenue', .14, 1.4], [R['m2'] + .02, 'cloche', .16, 2.0]] + [[R['m2'] + .10 + .5 * k, 'tic', .6] for k in range(4) if R['m2'] + .10 + .5 * k < R['n1'] - .1]
B += [[w(15, 'Rappelle') + .10, 'tic', .55], [w(17, 'A'), 'pop', .8], [w(17, 'laisses') + .16, 'carillon', .20], [w(17, 'B'), 'pop', .8], [R['z'], 'pop', .7]]
M = lambda k, a, b, v=.5: {'type': k, 'debut': a, 'fin': b, 'volume': v}
FS.assembler(*sys.argv[1:5], D, B, [[0, D, 'interieur', .14]],
             [M('marimba_mineur', 0, R['d1'], .46), M('marimba', R['d1'], R['f1'], .46), M('marimba_mineur', R['f1'], R['i1'], .44), M('marimba', R['i1'], R['j1'], .48), M('berceuse', R['j1'], R['v1'], .42), M('marimba', R['v1'], D, .5)],
             [(w(17, 'A') - .05, R['z'], 'A', 'La laisser finir', FS.ROUGE), (w(17, 'B') - .05, R['z'], 'B', "L'interrompre encore", FS.BLEU)],
             "dernière|phrase|théo|regarde|mains|caché|vélo|mamie|rappelle-moi|arrivé|dimanche|mourir|train|marche|un|deux|ans|manteau|rien|parle|trop|dors|sonné|courant|appelé|finir|toujours|interromps",
             hauteurs=[(R[n], FIN[n], y) for n, y in json.load(open(ICI / 'hauteurs.json')).items()], y_choix=(1500, 1630))   # hauteurs mesurées dans la scène (HAUT=…)
