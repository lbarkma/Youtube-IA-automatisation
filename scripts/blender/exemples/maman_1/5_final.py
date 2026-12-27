# Assemblage final : python 5_final.py <montage.mp4> <voix.wav> <captions.json> <sortie.mp4>
import json, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI), str(ICI.parents[1])]
import final_short as FS
from temps import D, DEB as R, E, FIN, T, w
ETEINT = lambda t, v=.6: [[t, 'toc', v], [t + .02, 'pop', v * .6]]   # un rêve s'éteint
B = [[.02, 'pop', .8], [.05, 'cloche', .22, 2.0]] + [[R[n] - .1, 'whoosh', .26] for n in ('a1', 'a3', 'a4', 'b1', 'c1', 'd1', 'e2', 'f1', 'f2', 'f4', 'g2', 'i2', 'j1', 'j2', 'k1', 'k2', 'l1', 'm2', 'n1', 'n3', 'o1', 'q1', 'v1', 'v2')]
B += sum((ETEINT(R['a1'] + .10 + .13 * k, .4) for k in range(3)), [])
B += [[R['b1'] + .1, 'carillon', .3], [w(1, 'un') - .02, 'pop', .9], [w(1, 'un'), 'cloche', .3, 1.4]] + ETEINT(w(1, 'guitare') + .42, .7) + [[R['c1'] + .1, 'carillon', .3], [w(2, 'deux') - .02, 'pop', .9]] + ETEINT(w(2, 'mer') - .02, .7)
B += sum((ETEINT(R['d1'] + .14 + .15 * k, .5) for k in range(4)), []) + [[R['d2'], 'cloche', .34, 1.6]]
B += [[R['g2'] + .22, 'pop', .6]] + ETEINT(T[7] + .06, .9) + [[T[7] + .08, 'cloche', .42, 2.2], [R['i1'], 'tenue', .22, 1.0], [R['j2'], 'pop', .6], [R['j3'], 'pop', .5], [R['j4'], 'pop', .6]] + [[R['j5'] + .22 * k, 'tic', .8] for k in range(4)]
B += [[R['k2'], 'tenue', .18, 1.8]] + [[R['k4'] + .05 + .21 * k, 'pop', .4] for k in range(7)] + [[R['k4'] + .05, 'carillon', .3], [R['k4'] + 1.35, 'carillon', .3], [R['l1'], 'pop', .8], [R['l2'], 'carillon', .3], [R['m2'], 'pop', .6], [R['o2'], 'cloche', .26, 1.8]]
B += [[w(16, 'A'), 'pop', .8], [w(16, 'B'), 'pop', .8], [R['v1'] + .1, 'carillon', .3], [R['z'], 'pop', .7]]
M = lambda k, a, b, v=.5: {'type': k, 'debut': a, 'fin': b, 'volume': v}
FS.assembler(*sys.argv[1:5], D, B, [[0, D, 'interieur', .16]],
             [M('marimba', 0, R['c3']), M('marimba_mineur', R['c3'], R['e1'], .5), M('marimba', R['e1'], R['h1']), M('marimba_mineur', R['h1'], R['l1'], .45), M('marimba', R['l1'], R['m1']), M('marimba_mineur', R['m1'], R['v1'], .48), M('marimba', R['v1'], D, .5)],
             [(w(16, 'A') - .05, R['z'], 'A', 'Emmener Maman chanter', FS.ROUGE), (w(16, 'B') - .05, R['z'], 'B', 'Danser avec Léa', FS.BLEU)],
             'rêves|mère|abandonnés|un|guitare|vélo|deux|mer|études|six|loin|finale|costume|euros|sept|renoncé|poubelle|concours|chant|vingt|jamais|donnés|maman|même|danser|habitude|rêve',
             hauteurs=[(R[n], FIN[n], y) for n, y in json.load(open(ICI / 'hauteurs.json')).items()], y_choix=(1500, 1630))   # hauteurs mesurées dans la scène (HAUT=…)
