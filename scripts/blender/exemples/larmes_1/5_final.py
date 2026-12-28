# Assemblage final : python 5_final.py <montage.mp4> <voix.wav> <captions.json> <sortie.mp4>
import json, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI), str(ICI.parents[1])]
import final_short as FS
from temps import D, DEB as R, E, FIN, T, w
B = [[.02, 'piece', .7], [.10, 'whoosh', .30], [.28, 'plop', .45]] + [[R[n] - .1, 'whoosh', .24] for n in ('a1', 'a2', 'a3', 'b1', 'c1', 'c2', 'd1', 'd2', 'e2', 'f1', 'f2', 'f3', 'g1', 'g2', 'g3', 'h1', 'i2', 'j1', 'k1', 'k2', 'k3', 'l1', 'm1', 'n1', 'o1', 'v1', 'v3', 'v4')]
B += [[R['a1'] + .02, 'pop', .5], [R['a2'] + .22, 'plop', .6], [R['a2'] + .10, 'piece', .5], [R['b1'] + .04, 'boing', .35], [R['b2'] + .02, 'bip', .3], [R['c2'] + .02, 'chute', .25], [R['d2'] + .04, 'toc', .5], [w(3, 'meurt'), 'tenue', .14, 1.0]]
B += [[R['e1'] + .02, 'cloche', .22, 1.6]] + [[R['e1'] + .42 + .14 * k, 'piece', .34] for k in range(10)] + [[R['f2'] + .02, 'carillon', .32], [R['g1'] + .05, 'porte', .4], [R['g2'] + .04, 'toc', .8], [R['g3'] + .10, 'metal', .30]]
B += [[R['h2'] + .55, 'plop', .5], [R['i1'] + .02, 'toc', .7], [R['i2'] + .5, 'coeur', .45], [w(9, 'ton') - .05, 'vibreur', .6], [R['i_t'] + .02, 'pop', .5], [w(9, 'cinquante') + .05, 'roule', .4], [w(9, 'cinquante') + .62, 'piece', .6], [R['j2'] + .02, 'coeur', .55], [R['j2'] + .5, 'coeur', .5]]
B += [[R['k1'] + .02, 'pop', .35], [R['k2'] + .02, 'carillon', .22], [R['l2'] + .3, 'coeur', .4], [R['m2'] + .58, 'metal', .5], [R['m2'] + .66, 'souffle', .4], [R['n1'] + .50, 'plop', .6], [R['n2'] + .10, 'piece', .55], [R['n2'] + .3, 'tenue', .14, 1.4], [R['o2'] + .02, 'coeur', .45]]
B += [[w(15, 'A'), 'pop', .8], [R['v1'] + .75, 'souffle', .45], [w(15, 'B'), 'pop', .8], [R['z'], 'coeur', .5]]
M = lambda k, a, b, v=.5: {'type': k, 'debut': a, 'fin': b, 'volume': v}
FS.assembler(*sys.argv[1:5], D, B, [[0, R['k1'], 'interieur', .14], [R['k1'], R['l1'], 'interieur', .14], [R['l1'], R['m1'], 'nuit', .16], [R['m1'], R['n2'], 'interieur', .12], [R['n2'], D, 'nuit', .16]],
             [M('marimba', 0, R['g1'], .48), M('marimba_mineur', R['g1'], R['k1'], .44), M('marimba', R['k1'], R['l1'], .44), M('marimba_mineur', R['l1'], D, .44)],
             [(w(15, 'A') - .05, R['z'] + 9, 'A', 'Tu entres', FS.ROUGE), (w(15, 'B') - .05, R['z'] + 9, 'B', 'Tu sauves Maman', FS.BLEU)],
             "mille|euros|larme|larmes|couler|pique|oignon|compte|dommage|série|chien|meurt|deux|dix|génial|maman|coiffure|ferme|demain|cinquante|grave|zéro|toi|téléphone|mamie|venir|gâteau|chocolat|bientôt|chez|noir|bus|une|dernière|pleurer|souffler|bougies|dehors|sauves",
             hauteurs=[(R[n], FIN[n], y) for n, y in json.load(open(ICI / 'hauteurs.json')).items()], y_choix=(1500, 1630))
