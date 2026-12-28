# Assemblage final : python 5_final.py <montage.mp4> <voix.wav> <captions.json> <sortie.mp4>
import json, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI), str(ICI.parents[1])]
import final_short as FS
from temps import D, DEB as R, E, FIN, T, w
B = [[.02, 'pop', .5], [R['a1'], 'tic', .6], [R['a1'] + .04, 'boing', .34], [R['a2'] + .02, 'coeur', .5]] + [[R[n] - .1, 'whoosh', .24] for n in ('a2', 'a3', 'b1', 'b2', 'b4', 'c1', 'c2', 'd1', 'd2', 'e1', 'e2', 'f1', 'g1', 'g3', 'g4', 'g5', 'h2', 'i1', 'i2', 'j1', 'k1', 'l1', 'm1', 'm3', 'v1')]
B += [[R['b3'], 'pop', .6], [R['b3'] + .05, 'boing', .34], [R['c3'] + .05, 'plop', .5], [w(5, 'Quarante-cinq') - .05, 'pop', .4], [w(5, 'soixante-quinze') - .08, 'cloche', .34, 1.6], [w(5, 'soixante-quinze') + .1, 'coeur', .5], [R['e3'] - .05, 'coeur', .4], [R['f2'] + .05, 'toc', .4], [R['f3'] + .02, 'coeur', .45]]
B += [[R['f3'] + .12 + .36 * k, 'pas', .5] for k in range(3)] + [[R['g1'] + .3, 'toc', .35], [R['g2'], 'pop', .4], [R['g3'] + .06, 'tonnerre', .75], [R['g3'] + .32, 'boing', .22], [R['g4'] + .06, 'bip', .3], [R['g4'] + .28, 'pop', .45], [R['g4'] + .9, 'bip', .3], [R['g5'] + .02, 'porte', .55], [R['g5'] + .3, 'pop', .4], [w(9, 'deux') - .02, 'pop', .5]]
B += [[R['h1'] + .02, 'pop', .45], [w(10, 'Trente') + .3, 'coeur', .45], [R['h2'] + .3, 'coeur', .45], [R['i1'] + .05, 'porte', .4], [R['j1'] + .04, 'carillon', .20], [R['l1'] + .1, 'coeur', .4], [R['l2'] + .3, 'coeur', .55], [R['l2'] + .8, 'coeur', .6], [R['m3'] + .1, 'coeur', .45], [w(16, 'A'), 'pop', .8], [w(16, 'B'), 'pop', .8], [R['z'], 'coeur', .6]]
M = lambda k, a, b, v=.5: {'type': k, 'debut': a, 'fin': b, 'volume': v}
FS.assembler(*sys.argv[1:5], D, B, [[0, R['b1'], 'interieur', .14], [R['b1'], R['c1'], 'interieur', .20], [R['c1'], R['g1'], 'aube', .16], [R['g1'], R['g3'], 'interieur', .14], [R['g3'], R['g4'], 'pluie', .34], [R['g4'], R['i1'], 'interieur', .14], [R['i1'], D, 'nuit', .15]],
             [M('marimba', 0, R['c3'], .46), M('marimba_mineur', R['c3'], R['d1'], .42), M('marimba', R['d1'], R['e2'], .40), M('marimba_mineur', R['e2'], R['i1'], .44), M('marimba', R['i1'], R['l1'], .40), M('marimba_mineur', R['l1'], D, .46)],
             [(w(16, 'A') - .05, R['z'] + 9, 'A', 'Elle le dit', FS.ROUGE), (w(16, 'B') - .05, R['z'] + 9, 'B', "Tu l'arrêtes", FS.BLEU)],
             "t'aime|je|un|an|vie|pizza|bien|gratuit|maman|quarante-cinq|soixante-quinze|grand-mère|carnet|l'orage|l'hôpital|papa|deux|trente|nuits|peur|l'autre|bout|monde|pull|manger|toi|quand|mère|dernière|fois|dire|l'arrêtes|laisses",
             hauteurs=[(R[n], FIN[n], y) for n, y in json.load(open(ICI / 'hauteurs.json')).items()], y_choix=(1500, 1630))
