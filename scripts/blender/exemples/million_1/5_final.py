# Assemblage final : python 5_final.py <montage.mp4> <voix.wav> <captions.json> <sortie.mp4>
import json, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI), str(ICI.parents[1])]
import final_short as FS
from temps import D, DEB as R, E, FIN, T, w
B = [[.02, 'bascule', .8], [.10, 'whoosh', .35], [.36, 'cloche', .30, 2.0]] + [[R[n] - .1, 'whoosh', .24] for n in ('a1', 'a2', 'a3', 'b1', 'b3', 'c1', 'c3', 'c4', 'd1', 'd2', 'e2', 'f1', 'f3', 'g1', 'g2', 'g3', 'i1', 'j1', 'k1', 'l1', 'l2', 'm1', 'n1', 'o1', 'v1', 'v3')]
B += [[R['a1'] + .02, 'argent' if False else 'piece', .6], [R['b2'] + .02, 'toc', .8], [R['b3'] + .04, 'pop', .5], [R['c2'] + .04, 'boing', .3], [R['c3'] + .34, 'bascule', .9], [R['c4'] + .06, 'cloche', .20, 1.6]]
B += [[R['d2'] + .04, 'toc', .7], [R['e2'] + .02, 'tenue', .14, 1.2], [R['f2'] + .02, 'pop', .6], [R['f3'] + .02, 'coeur', .5]] + [[R[n] + .02, 'tic', .7] for n in ('g1', 'g2', 'g3')] + [[R['g1'] + .28 * k, 'pas_suite', .22] for k in range(2)]
B += [[R['h1'] + .02, 'toc', .6], [R['i2'] + .45, 'coeur', .55], [R['i2'] + .85, 'coeur', .55], [R['k1'] + .02, 'carillon', .30], [R['k2'] + .04, 'chute', .35], [R['l2'] + .04, 'cloche', .34, 2.0], [R['l3'] + .04, 'coeur', .6]]
B += [[R['m2'] + .02, 'metal', .35], [R['m3'] + .04, 'tenue', .14, 1.4], [R['n2'] + .04, 'coeur', .45], [w(15, 'A'), 'pop', .8], [w(15, 'B'), 'pop', .8], [R['z'], 'coeur', .5]]
M = lambda k, a, b, v=.5: {'type': k, 'debut': a, 'fin': b, 'volume': v}
FS.assembler(*sys.argv[1:5], D, B, [[0, R['d1'], 'aube', .10], [R['d1'], R['f1'], 'interieur', .14], [R['f1'], R['k1'], 'aube', .10], [R['k1'], R['m1'], 'interieur', .14], [R['m1'], D, 'aube', .10]],
             [M('marimba_mineur', 0, R['c1'], .44), M('marimba', R['c1'], R['d1'], .46), M('marimba_mineur', R['d1'], R['f1'], .42), M('marimba', R['f1'], R['f2'], .44), M('marimba_mineur', R['f2'], R['k1'], .44), M('marimba', R['k1'], R['l1'], .5), M('marimba_mineur', R['l1'], D, .44)],
             [(w(15, 'A') - .05, R['z'] + 9, 'A', 'Tu lui dis merci', FS.ROUGE), (w(15, 'B') - .05, R['z'] + 9, 'B', 'Tu le laisses croire', FS.BLEU)],
             "un|million|jamais|parler|ami|mot|théo|balles|sous|maman|cartons|rien|tata|racontes|blanc|parle|argent|sérieux|yeux|oui|fini|payé|maison|nom|dinosaure|seul|reprends|banc|taire|ferait|merci|croire|détestes",
             hauteurs=[(R[n], FIN[n], y) for n, y in json.load(open(ICI / 'hauteurs.json')).items()], y_choix=(1500, 1630))
