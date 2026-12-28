# Assemblage final : python 5_final.py <montage.mp4> <voix.wav> <captions.json> <sortie.mp4>
import json, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI), str(ICI.parents[1])]
import final_short as FS
from temps import CLIC, D, DEB as R, E, FIN, T, w
B = [[.02, 'pop', .7]] + [[R[n] - .1, 'whoosh', .24] for n in ('a1', 'a2', 'i_b', 'b2', 'c2', 'i_d', 'd3', 'e1', 'f1', 'i2', 'j2', 'j3', 'k2', 'l1', 'n2', 'q2', 'q3', 'v1', 'v3')]
B += [[.05, 'vibreur', .5], [.50, 'vibreur', .4], [R['a3'] + .06, 'metal', .22], [R['a3'] + .30, 'metal', .18]] + [[R['c1'] + .06 + .17 * k, 'toc', .75] for k in range(3)] + [[R['b2'] + .15, 'tenue', .12, 1.3], [R['d3'] + .12, 'pop', .5]]
B += [[CLIC, 'bascule', .9], [CLIC + .02, 'tic', .8], [CLIC + .20, 'coeur', .5], [R['h1'] + .05, 'coeur', .45], [R['h1'] + .85, 'coeur', .45], [R['i_c'] + .02, 'cloche', .20, 1.6], [R['k2'] + .06, 'pop', .5], [R['l1'] + .02, 'pop', .6], [R['m2'] + .02, 'coeur', .55]]
B += [[R['n1'] + .1, 'tenue', .12, 1.8], [w(13, 'sec') + .02, 'cloche', .20, 2.0], [R['o1'] + .10, 'porte', .5], [R['p1'] + .05, 'toc', .8], [R['p1'] + .22, 'toc', .8]] + [[R['p1'] + .30 + .24 * k, 'metal', .24] for k in range(5)] + [[R['p3'] + .05, 'coeur', .55]]
B += [[w(17, 'A'), 'pop', .8], [w(17, 'B'), 'pop', .8], [R['z'], 'coeur', .5]]
M = lambda k, a, b, v=.5: {'type': k, 'debut': a, 'fin': b, 'volume': v}
H = {R0: y for R0, y in json.load(open(ICI / 'hauteurs.json')).items()}; H.update({'i_a': 330, 'i_b': 1500, 'i_d': 1500, 'i_c': 1500, 'i_m': 1500})   # petit téléphone : le texte passe au-dessus de la porte
FS.assembler(*sys.argv[1:5], D, B, [[0, D, 'pluie', .34], [0, CLIC, 'interieur', .10]],
             [M('marimba_mineur', 0, CLIC, .46), M('marimba_mineur', CLIC + .5, R['q1'], .40), M('marimba_mineur', R['q1'], D, .46)],
             [(w(17, 'A') - .05, R['z'] + 9, 'A', 'Tu ouvres la porte', FS.ROUGE), (w(17, 'B') - .05, R['z'] + 9, 'B', "Tu montes l'escalier", FS.BLEU)],
             "père|ouvrir|haut|moi|clés|voix|tête|manteau|devant|lumière|éteins|raccroche|téléphone|matin|seule|doudou|monsieur|carotte|pleut|sec|monte|ouvre-moi|chez|sûr|ouvres|montes",
             hauteurs=[(R[n], FIN[n], y) for n, y in H.items()], y_choix=(1500, 1630))
