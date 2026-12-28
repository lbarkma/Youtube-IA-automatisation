# Assemblage final : python 5_final.py <montage.mp4> <voix.wav> <captions.json> <sortie.mp4>
import json, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI), str(ICI.parents[1])]
import final_short as FS
from temps import D, DEB as R, FIN, T, w
B = [[.0, 'whoosh', .8], [.03, 'pop', .7], [.05, 'cloche', .2, 1.6]]
B += [[t, 'whoosh', .75] for t in (R['t2'] - .05, R['b1'] - .05, R['b3'] - .02, R['g2'] + .06, R['g3'] - .02, R['v1'] - .05)]   # chaque départ éclair
B += [[R[n] - .1, 'whoosh', .25] for n in ('a1', 'h3', 'c1', 'd1', 'e2', 'j1', 'v3', 'v5')]
B += [[R['h2'] - .05 + .09 * i, 'tic', .5] for i in range(8)] + [[R['c2'] + .1 * i, 'tic', .7] for i in range(12)] + [[R['j3'] + .1 + .09 * i, 'tic', .5] for i in range(8)]   # la vitesse monte, le stylo crépite, la vitesse tombe
B += [[R['b2'] + .05, 'pop', .6], [R['b4'], 'toc', .5], [R['c3'] + .35, 'carillon', .28], [w(5, 'deux') - .05, 'pop', .6], [R['i1'] + .16, 'toc', 1.0], [R['i1'] + .3, 'applaudissements', .2, 1.2], [R['j3'], 'cloche', .22, 1.8]]
B += [[T[11], 'tenue', .5, 2.2], [T[12], 'tenue', .45, 2.0], [w(13, 'A'), 'pop', .8], [w(13, 'B'), 'pop', .8], [R['v4'], 'cloche', .25, 1.8]]
M = lambda k, a, b, v=.5: {'type': k, 'debut': a, 'fin': b, 'volume': v}
H = json.load(open(ICI / 'hauteurs.json'))   # mesurées dans la scène (HAUT=…) : jamais sur un visage
FS.assembler(*sys.argv[1:5], D, B, [[0, T[4], 'interieur', .24], [T[4], T[8], 'interieur', .18], [T[8], D, 'interieur', .26]], [M('marimba', 0, T[11]), M('marimba_mineur', T[11], R['v1'], .5), M('marimba', R['v1'], D)],
             [(w(13, 'A') - .05, D, 'A', 'Choisir ta vitesse', FS.ROUGE), (w(13, 'B') - .05, D, 'B', 'Celle des autres', FS.BLEU)],
             'vitesse|chaque|matin|turbo|maximale|deux|heures|fume|seconde|dunk|autres|ralenti|parti', bpm=112,
             hauteurs=[(R[n], FIN[n], y) for n, y in H.items()], y_choix=(1500, 1630))
