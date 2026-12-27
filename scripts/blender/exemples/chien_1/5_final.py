# Assemblage final : python 5_final.py <montage.mp4> <voix.wav> <captions.json> <sortie.mp4>
import json, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI), str(ICI.parents[1])]
import numpy as np
import final_short as FS
from temps import D, DEB as R, E, FIN, T, w
B = [[.02, 'pop', .8], [.05, 'cloche', .22, 2.0]] + [[R[n] - .1, 'whoosh', .26] for n in ('a1', 'a2', 'a3', 'b1', 'c1', 'd1', 'd2', 'd4', 'f1', 'g1', 'h1', 'j3', 'k1', 'v1', 'v3', 'q1')]
B += [[R['a4'], 'pop', .4], [R['b1'], 'carillon', .3], [w(1, 'trois') - .05, 'pop', .7], [R['c2'] + .25, 'toc', .5], [R['c2'] + .3, 'pop', .6], [R['d3'], 'carillon', .26], [R['d6'], 'applaudissements', .14, 1.0]]
B += [[float(t), 'tic', .5] for t in np.arange(R['e2'] + .1, w(6, 'UN') - .1, .06)] + [[w(6, 'UN') - .05, 'pop', .9], [w(6, 'UN'), 'cloche', .4, 2.4], [R['e4'], 'tenue', .32, 1.2]]
B += [[R['g2'], 'carillon', .3], [R['i_contrat'] + .05, 'tic', .8], [w(9, 'Animaux') - .05, 'pop', .7], [w(9, 'interdits') + .1, 'cloche', .36, 2.4], [R['j2'], 'toc', .35], [R['j3'], 'pop', .5]]
B += [[R['i_heure'] + .05, 'vibreur', .4, .8], [R['i_heure'] + .1, 'tic', .9], [w(12, 'A'), 'pop', .8], [R['v2'], 'carillon', .22], [w(12, 'B'), 'pop', .8]] + [[float(t), 'tic', .4] for t in np.arange(R['v1'] + .15, R['v2'] - .1, .06)] + [[w(13, 'qui'), 'cloche', .26, 2.4], [R['q2'], 'pop', .5]]
B += [[R['b1'] + .45, 'ouaf', .34], [R['c2'] + .45, 'gemit', .3], [E[8] + .05, 'ouaf', .34], [R['v2'] + .2, 'ouaf', .26], [FIN['q2'] - .75, 'gemit', .24]]   # Biscuit
M = lambda k, a, b, v=.5: {'type': k, 'debut': a, 'fin': b, 'volume': v}
FS.assembler(*sys.argv[1:5], D, B, [[0, R['a1'], 'interieur', .16], [R['a1'], R['a4'], 'aube', .2], [R['a4'], R['v1'], 'interieur', .16], [R['v1'], R['v3'], 'aube', .2], [R['v3'], D, 'interieur', .16]],
             [M('marimba', 0, R['e2']), M('marimba_mineur', R['e2'], T[8], .52), M('marimba', T[8], R['i_contrat'], .45), M('marimba_mineur', R['i_contrat'], T[12], .52), M('marimba', T[12], T[13]), M('marimba_mineur', T[13], D, .5)],
             [(w(12, 'A') - .05, T[13], 'A', 'Rester avec Biscuit', FS.ROUGE), (w(12, 'B') - .05, T[13], 'B', 'Emménager avec Léa', FS.BLEU)],
             'promenades|chien|biscuit|trois|mille|cent|un|clés|appart|malade|contrat|animaux|interdits|toi|seul|dix-huit|heures|léa|porte',
             hauteurs=[(R[n], FIN[n], y) for n, y in json.load(open(ICI / 'hauteurs.json')).items()], y_choix=(1500, 1630))   # hauteurs mesurées dans la scène (HAUT=…)
