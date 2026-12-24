# Assemblage final : python 5_final.py <montage.mp4> <voix.wav> <captions.json> <sortie.mp4>
import json, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI), str(ICI.parents[1])]
import numpy as np
import final_short as FS
from temps import D, DEB as R, FIN, T, w
B = [[.0, 'whoosh', .5], [.03, 'pop', .7], [.05, 'carillon', .2]]
B += [[R[n] - .1, 'whoosh', .26] for n in ('h1', 'h2', 'h3', 'a1', 'd1', 'k1', 'm1', 'm4', 'u1', 'u6', 'b1', 'c1', 'v1', 'v3', 'q1')]
B += [[R['h2'], 'toc', .9], [R['h2'] + .03, 'pop', .6], [w(2, 'six') - .05, 'pop', .65], [w(4, 'quatre') - .05, 'pop', .65], [R['k5'], 'boing', .4], [w(6, 'dix') - .05, 'carillon', .32], [R['m3b'], 'pop', .4], [R['m5'], 'pop', .5], [R['m6'], 'applaudissements', .10, .7]]
B += [[R['u2'], 'chute', .5], [R['u5'], 'pop', .5], [R['u6'], 'carillon', .28], [R['u9'], 'pop', .5]] + [[R['w1'] + .1 * i, 'tic', .5] for i in range(5)] + [[R['i_msg'] + .25, 'pop', .6]]
B += [[R['b1'], 'vibreur', .3, .35], [R['b2'], 'tenue', .42, 2.2]] + [[float(t), 'tic', .5] for t in np.arange(R['b3'] + .1, R['b3'] + .85, .07)] + [[w(13, 'quatre') + .35, 'cloche', .34, 2.6]]   # « désolé », et Mamie prend 63 ans d'un coup
B += [[R['c1'] + .05, 'carillon', .3], [w(15, 'dix'), 'tic', .9], [w(15, 'minutes'), 'tic', .9], [w(16, 'A'), 'pop', .8], [w(16, 'B'), 'pop', .8]] + [[float(t), 'tic', .4] for t in np.arange(R['v3'] + .1, R['v3'] + .8, .07)] + [[R['v4'], 'carillon', .22], [T[17], 'cloche', .26, 2.4]]
M = lambda k, a, b, v=.5: {'type': k, 'debut': a, 'fin': b, 'volume': v}
H = json.load(open(ICI / 'hauteurs.json'))   # mesurées dans la scène (HAUT=…) : jamais sur un visage
FS.assembler(*sys.argv[1:5], D, B, [[0, R['h2'], 'interieur', .2], [R['h2'], T[4], 'interieur', .24], [T[4], R['u1'], 'interieur', .14], [R['u1'], R['b1'], 'nuit', .18], [R['b1'], D, 'interieur', .2]], [M('marimba', 0, R['w1']), M('marimba_mineur', R['w1'], R['v1'], .52), M('marimba', R['v1'], T[17]), M('marimba_mineur', T[17], D, .5)],
             [(w(16, 'A') - .05, T[17], 'A', 'Le ciné avec Léa', FS.ROUGE), (w(16, 'B') - .05, T[17], 'B', 'Danser avec Mamie', FS.BLEU)],
             "goûter|l'âge|âge|mental|six|quatre|dinosaure|cabane|dix-neuf|bal|promis|danse|danses|dernière|écroule|s'écroule|ciné|désolé|quatre-vingt-deux|rien|dix|minutes|léa|mamie", bpm=104,
             hauteurs=[(R[n], FIN[n], y) for n, y in H.items()], y_choix=(1500, 1630))
