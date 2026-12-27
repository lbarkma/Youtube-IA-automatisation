# Assemblage final : python 5_final.py <montage.mp4> <voix.wav> <captions.json> <sortie.mp4>
import json, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI), str(ICI.parents[1])]
import numpy as np
import final_short as FS
from temps import D, DEB as R, FIN, T, w
B = [[.02, 'pop', .8], [.05, 'cloche', .22, 2.0]] + [[R[n] - .1, 'whoosh', .26] for n in ('a1', 'a2', 'a3', 'b2', 'b3', 'c1', 'c3', 'd1', 'd3', 'e1', 'f1', 'f3', 'g1', 'g6', 'n1', 'v1', 'v3', 'q1')]
B += [[R['a2'], 'pop', .5], [R['a3'], 'pop', .5], [T[1], 'pop', .7], [R['b4'], 'carillon', .24], [w(3, 'Kevin') - .05, 'pop', .7], [R['c3'] + .05, 'pop', .5], [R['d2'], 'pop', .8]]
B += [[R['e2'], 'tenue', .3, 1.4]] + [[float(t), 'tic', .5] for t in np.arange(T[8] - .05, R['f2'] - .1, .28)] + [[R['f2'], 'pop', .9], [R['f2'], 'carillon', .34], [R['f3'], 'applaudissements', .14, 1.0]]
B += [[R['g2'], 'tenue', .32, 1.6], [R['g4'], 'pop', .8], [R['g5'], 'cloche', .4, 2.6], [R['g5'], 'pop', .5], [R['n3'], 'cloche', .24, 2.0], [w(13, 'A'), 'pop', .8], [R['v1'], 'carillon', .22], [w(13, 'B'), 'pop', .8], [T[14], 'pop', .6], [R['q2'], 'cloche', .26, 2.2]]
M = lambda k, a, b, v=.5: {'type': k, 'debut': a, 'fin': b, 'volume': v}
FS.assembler(*sys.argv[1:5], D, B, [[0, R['v1'], 'interieur', .14], [R['v3'], R['q1'], 'nuit', .2], [R['q1'], D, 'interieur', .14]],
             [M('marimba', 0, T[7]), M('marimba_mineur', T[7], T[8] - .1, .45), M('marimba', T[8] - .1, T[10], .52), M('marimba_mineur', T[10], T[13], .54), M('marimba', T[13], D)],
             [(w(13, 'A') - .05, T[14], 'A', 'Danser avec Léa', FS.ROUGE), (w(13, 'B') - .05, T[14], 'B', 'Rattraper Sofia', FS.BLEU)],
             'qui|amoureux|cantine|frites|kevin|dinosaure|théo|cache|crush|prénom|sofia|tête|regarde|danses|léa|toi',
             hauteurs=[(R[n], FIN[n], y) for n, y in json.load(open(ICI / 'hauteurs.json')).items()], y_choix=(1500, 1630))   # hauteurs mesurées dans la scène (HAUT=…)
