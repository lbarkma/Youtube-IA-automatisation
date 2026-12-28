# Assemblage final : python 5_final.py <montage.mp4> <voix.wav> <captions.json> <sortie.mp4>
import json, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI), str(ICI.parents[1])]
import final_short as FS
from temps import D, DEB as R, E, FIN, T, decompte, w
q, u = w(3, 'trente') - .1, w(4, 'quarante') - .1
B = [[.02, 'pop', .8], [.05, 'cloche', .20, 1.8]] + [[R[n] - .1, 'whoosh', .24] for n in ('a2', 'b2', 'b3', 'c1', 'i_m', 'd1', 'e1', 'f1', 'g1', 'h1', 'h2', 'i2', 'i3', 'k2', 'm2', 'm3', 'n2', 'n3', 'o2', 'v1', 'v3')]
B += [[t, 'tic', .55] for i, n in ((1, 100), (6, 21), (8, 18)) for t, _ in decompte(i, n)] + [[q + .05 * k, 'tic', .34] for k in range(10)] + [[q + .5, 'pop', .6]] + [[u + .05 * k, 'tic', .34] for k in range(12)] + [[u + .6, 'cloche', .28, 1.6]]
B += [[R['c1'] + .04, 'pop', .6], [w(2, 'zéro'), 'coeur', .5]] + [[R['i_m'] + .06 + .09 * k, 'tic', .28] for k in range(9)] + [[R['i_m'] + .5, 'vibreur', .3], [R['d2'] + .03, 'boing', .4], [R['e1'] + .03, 'toc', .5], [R['i4'] + .02, 'cloche', .30, 1.8]]
B += [[R['j1'] + .02, 'cloche', .34, 2.0], [R['j1'] + .1, 'train', .28], [R['k3'] + .02, 'coeur', .55], [R['l1'] + .02, 'sonnerie', .22], [R['i_p'] + .02, 'vibreur', .3], [R['n1'] + .12, 'porte', .35], [R['n3'] + .05, 'coeur', .5], [R['o1'] + .02, 'coeur', .5]]
B += [[w(15, 'A'), 'pop', .8], [w(15, 'B'), 'pop', .8], [R['z'], 'coeur', .5]]
M = lambda k, a, b, v=.5: {'type': k, 'debut': a, 'fin': b, 'volume': v}
H = dict(json.load(open(ICI / 'hauteurs.json'))); H.update({'i_m': 1500, 'i_p': 1500})
FS.assembler(*sys.argv[1:5], D, B, [[0, R['d1'], 'nuit', .12], [R['d1'], R['f1'], 'interieur', .22], [R['f1'], R['j1'], 'nuit', .12], [R['j1'], R['m1'], 'gare', .19], [R['m1'], R['n1'], 'interieur', .10], [R['n1'], R['n2'], 'gare', .19], [R['n2'], R['o1'], 'interieur', .10], [R['o1'], R['o3'], 'gare', .22], [R['v3'], D, 'gare', .20]],
             [M('marimba_mineur', 0, R['b1'], .44), M('marimba', R['b1'], R['f1'], .46), M('marimba_mineur', R['f1'], R['j1'], .42), M('marimba_mineur', R['j1'] + .5, D, .46)],
             [(w(15, 'A') - .05, R['z'] + 9, 'A', '« Je t’aime, Papa. »', FS.ROUGE), (w(15, 'B') - .05, R['z'] + 9, 'B', '« Reste avec moi. »', FS.BLEU)],
             "cent|mots|match|soir|quatre-vingt-onze|zéro|son|écrits|comptent|blague|trente|dispute|frites|quarante|vingt|viendras|promis|hôpital|pont|gauche|blanc|trois|an|dire|papa|bloc|entendre|avant|train|infirmière|téléphone|qui|aime|reste|moi",
             hauteurs=[(R[n], FIN[n], y) for n, y in H.items()], y_choix=(1500, 1630))
