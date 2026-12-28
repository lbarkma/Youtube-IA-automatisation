# Assemblage final : python 5_final.py <montage.mp4> <voix.wav> <captions.json> <sortie.mp4>
import json, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI), str(ICI.parents[1])]
import final_short as FS
from temps import D, DEB as R, E, FIN, T, w
B = [[.02, 'cloche', .34, 1.8], [.45, 'souffle', .5]] + [[R[n] - .1, 'whoosh', .24] for n in ('a1', 'a2', 'b1', 'c1', 'c2', 'd1', 'd2', 'e1', 'e2', 'e3', 'f1', 'f2', 'g1', 'h1', 'i1', 'k1', 'k2', 'l2', 'm1', 'n1', 'n2', 'v1', 'v3')]
B += [[.2 + .5 * k, 'tic', .32] for k in range(int((R['c1'] - .2) / .5))] + [[R['a1'] + .04, 'toc', .6], [R['a2'] + .12, 'souffle', .4], [R['a2'] + .40, 'souffle', .35], [R['b1'] + .05, 'pop', .4], [R['c1'] + .04, 'boing', .28], [R['c3'] + .06, 'souffle', .5], [R['c3'] + .4, 'plop', .35]]
B += [[R['d1'] + .02, 'cloche', .22, 1.4], [R['d2'] + .06, 'toc', .4], [R['e2'] + .05, 'eau', .30], [R['e3'] + .3, 'coeur', .5], [R['f1'] + .02, 'cloche', .22, 1.4], [R['f2'] + .3, 'toc', .35]] + [[R[g] + .04, 'pop', .5] for g in ('g2', 'g3', 'g4')]
B += [[R['h1'] + .04, 'coeur', .4], [R['j1'] + .6, 'coeur', .45], [R['k2'] + .04, 'carillon', .22], [R['l1'] + .02, 'cloche', .42, 2.2], [R['l3'] + .1, 'souffle', .55], [R['l3'] + .7, 'souffle', .4]] + [[R['l1'] + .1 + .5 * k, 'tic', .55] for k in range(int((D - .3 - R['l1']) / .5))]
B += [[R[m] + .10 + .13 * k, 'toc', .16] for m in ('m2', 'm3') for k in range(6)] + [[R['m3'] + .02, 'coeur', .5], [R['m4'] + .02, 'coeur', .5], [R['n1'] + .5, 'coeur', .4], [w(14, 'A'), 'pop', .8], [w(14, 'B'), 'pop', .8], [R['z'], 'coeur', .6]]
M = lambda k, a, b, v=.5: {'type': k, 'debut': a, 'fin': b, 'volume': v}
FS.assembler(*sys.argv[1:5], D, B, [[0, R['d1'], 'interieur', .14], [R['d1'], R['f1'], 'nuit', .16], [R['f1'], R['v3'], 'interieur', .14], [R['v3'], R['z'], 'nuit', .16], [R['z'], D, 'interieur', .14]],
             [M('marimba_mineur', 0, R['c1'], .44), M('marimba', R['c1'], R['c3'] + .4, .46), M('marimba_mineur', R['c3'] + .4, R['k1'], .42), M('marimba', R['k1'], R['l1'], .42), M('marimba_mineur', R['l1'], D, .46)],
             [(w(14, 'A') - .05, R['z'] + 9, 'A', 'Maman', FS.ROUGE), (w(14, 'B') - .05, R['z'] + 9, 'B', 'Léa', FS.BLEU)],
             "oubliait|minuit|une|toi|choisis|moi|anniversaire|trente|léa|photos|plage|maillot|oublier|maman|écrit|partout|fils|lumière|fromage|pâtes|arrête|cœur|reconnaîtrai|reconnais|sonnes|trop|l'encre|s'efface|repasse|encore|reconnaîtrait|souvenirs",
             hauteurs=[(R[n], FIN[n], y) for n, y in json.load(open(ICI / 'hauteurs.json')).items()], y_choix=(1500, 1630),
             heures=[(-1, '23:12'), (T[3] - .12, '23:30'), (R['f1'], '23:46'), (R['h1'], '23:52'), (R['l1'], '23:59')])
