# Assemblage final : python 5_final.py <montage.mp4> <voix.wav> <captions.json> <sortie.mp4>
import json, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI), str(ICI.parents[1])]
import final_short as FS
from temps import D, DEB as R, E, FIN, T, w
d2 = w(12, 'Deux') - .10
B = [[.02, 'pop', .8], [.05, 'cloche', .22, 2.0]] + [[R[n] - .1, 'whoosh', .26] for n in ('a1', 'a2', 'a4', 'b1', 'b2', 'c1', 'c2', 'd1', 'e1', 'f2', 'g2', 'g3', 'h1', 'h3', 'i2', 'j1', 'k1', 'l1', 'n2', 'n3', 'o1', 'o2', 'o3', 'p1', 'v1', 'v3')]
B += [[R['b1'] + .10 + .11 * k, 'tic', .45] for k in range(14)] + [[R['b3'] + .04, 'cloche', .34, 1.8]]
B += [[R['c1'] + .02, 'toc', .7], [R['c2'] + .02, 'toc', .6], [R['d2'], 'pop', .6], [R['e1'] + .04, 'pop', .8], [R['e1'] + .06, 'cloche', .26, 1.2]]
B += [[R['f1'], 'porte', .55], [R['f3'] + .02, 'cloche', .28, 1.8], [R['g3'] + .06, 'pop', .5], [R['h2'] + .04, 'toc', .8], [R['h2'] + .06, 'tenue', .20, 1.2]] + [[R['h2'] + .25 * k, 'tic', .6] for k in range(1, 5)]
B += [[R['i2'] + .02 + .20 * k, 'pop', .5] for k in range(3)] + [[R['i3'], 'carillon', .24], [d2, 'pop', .9], [d2 + .03, 'carillon', .34]]
B += [[R['n2'] + .1, 'pop', .4], [R['o1'], 'vibreur', .35], [R['p1'] + .02, 'cloche', .22, 1.8], [w(16, 'A'), 'pop', .8], [w(16, 'B'), 'pop', .8], [R['v2'], 'carillon', .22], [R['v4'], 'carillon', .26], [R['z'], 'pop', .7]]
M = lambda k, a, b, v=.5: {'type': k, 'debut': a, 'fin': b, 'volume': v}
FS.assembler(*sys.argv[1:5], D, B, [[0, D, 'interieur', .14]],
             [M('marimba_mineur', 0, R['c1'], .46), M('marimba', R['c1'], R['f1']), M('marimba_mineur', R['f1'], R['i3'], .44), M('marimba', R['i3'], R['l1'], .46), M('marimba_mineur', R['l1'], R['m1'], .40), M('marimba', R['m1'], R['o1'], .46), M('marimba_mineur', R['o1'], R['v1'], .44), M('marimba', R['v1'], D, .5)],
             [(w(16, 'A') - .05, R['z'], 'A', 'Rester avec ton prof', FS.ROUGE), (w(16, 'B') - .05, R['z'], 'B', 'Courir aider Léa', FS.BLEU)],
             'mercis|merci|prof|trente|trois|mille|un|retenue|fond|toujours|compte|gobelets|zéro|dossier|bourse|soir|oubliée|aider|dit|venu|vrai|deux|dernier|verre|oral|demain|promis|remercier',
             hauteurs=[(R[n], FIN[n], y) for n, y in json.load(open(ICI / 'hauteurs.json')).items()], y_choix=(1500, 1630))   # hauteurs mesurées dans la scène (HAUT=…)
