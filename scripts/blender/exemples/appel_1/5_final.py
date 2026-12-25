# Assemblage final : python 5_final.py <montage.mp4> <voix.wav> <captions.json> <sortie.mp4>
import json, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI), str(ICI.parents[1])]
import numpy as np
import final_short as FS
from temps import D, DEB as R, FIN, T, w
B = [[.02, 'pop', .8], [.05, 'cloche', .22, 2.0]] + [[R[n] - .1, 'whoosh', .26] for n in ('a1', 'a2', 'a3', 't1', 'l1', 'l4', 'g0', 'p1', 'h2', 'p2', 'h7', 'd1', 'h8', 'g1', 'v0', 'v1', 'v2', 'q1')]
B += [[w(1, 'zéro') - .05, 'pop', .7], [w(2, 'pigeon') - .05, 'carillon', .28], [w(3, 'trois') - .05, 'pop', .7], [R['i_lea'], 'sonnerie', .4, FIN['i_lea'] - R['i_lea']], [R['l5'], 'applaudissements', .16, 1.1], [R['h1'], 'pop', .5]]
B += [[R['i_liste'] + .1, 'tic', .8], [R['i_liste'] + .45, 'tic', .8], [R['i_papa'] + .02, 'cloche', .4, 2.6], [R['i_papa'], 'pop', .6], [R['p1'], 'tenue', .4, 1.6]]   # Papa : 212 jours
B += [[R['i_sonne'] + .05, 'tonalite', .28, FIN['i_sonne'] - R['i_sonne'] - .1], [R['p2'] + .02, 'pop', .7]] + [[float(t), 'tic', .45] for t in np.arange(R['p2'] + .1, R['p3'] - .1, .06)]   # le chiffre redescend à 0
B += [[R['s1'], 'tic', .8], [R['s2'], 'tic', .8], [R['i_grand'] + .1, 'tic', .7], [R['s3'], 'cloche', .22, 2.4], [w(11, 'reposé') + .15, 'toc', .35], [R['d2'], 'tenue', .32, 2.2]]
B += [[R['g1'], 'carillon', .34], [w(15, 'dix'), 'tic', .9], [w(15, 'minutes'), 'tic', .9], [w(16, 'A'), 'pop', .8], [R['v1'], 'carillon', .22], [w(16, 'B'), 'pop', .8]] + [[float(t), 'tic', .45] for t in np.arange(R['v3'] + .08, FIN['v3'] - .1, .06)] + [[w(17, 'qui'), 'cloche', .26, 2.4]]
M = lambda k, a, b, v=.5: {'type': k, 'debut': a, 'fin': b, 'volume': v}
FS.assembler(*sys.argv[1:5], D, B, [[0, R['a2'], 'interieur', .16], [R['a2'], T[6], 'nuit', .16], [T[6] - .1, R['p1'], 'gare', .22], [R['p1'], T[13], 'interieur', .16], [T[13], T[14], 'gare', .16], [T[14], R['g1'], 'interieur', .16], [R['g1'], D, 'gare', .2]],
             [M('marimba', 0, R['i_papa']), M('marimba_mineur', R['i_papa'], R['p2'], .5), M('marimba', R['p2'], R['p6'], .42), M('marimba_mineur', R['p6'], R['g1'], .52), M('marimba', R['g1'], T[17]), M('marimba_mineur', T[17], D, .5)],
             [(w(16, 'A') - .05, T[17], 'A', 'Monter dans le train', FS.ROUGE), (w(16, 'B') - .05, T[17], 'B', 'Partir avec Léa', FS.BLEU)],
             'jours|zéro|trois|pigeon|papa|deux|cent|douze|furieux|jamais|déranger|prénom|assiettes|dernier|train|dix|minutes|léa|appel',
             hauteurs=[(R[n], FIN[n], y) for n, y in json.load(open(ICI / 'hauteurs.json')).items()], y_choix=(1500, 1630))   # hauteurs mesurées dans la scène (HAUT=…)
