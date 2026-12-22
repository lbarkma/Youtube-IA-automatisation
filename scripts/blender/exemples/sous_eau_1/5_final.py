# Assemblage final : python 5_final.py <montage.mp4> <voix.wav> <captions.json> <sortie.mp4>
import json, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI), str(ICI.parents[1])]
import final_short as FS
from temps import D, DEB as R, FIN, T, w
B = [[.02, 'eau', .6], [.03, 'cloche', .22, 1.6]]
B += [[R[n] - .1, 'whoosh', .28] for n in ('p2', 'h1', 'q1', 'r1', 's0', 't1', 'a1', 'a3', 'c1', 'v1', 'v3', 'v5')]
B += [[R[n], 'eau', .4] for n in ('p3', 'h1', 'q2', 'r1', 'r3', 'd2', 'd4', 'v3', 'v5')]
B += [[t, 'tic', .5] for t in (R['q3'], R['q3'] + .13, R['q3'] + .26, R['q3'] + .39)] + [[t, 'tic', .5] for t in (R['s0'] + .1, R['s0'] + .24, R['s0'] + .38)]
B += [[w(1, 'sous') - .05, 'pop', .6], [w(4, 'Quarante'), 'pop', .6], [R['s2'], 'carillon', .32], [R['t2'], 'pop', .4], [T[6], 'toc', .6], [R['a2'], 'pop', .6], [R['a3'], 'toc', .5], [T[8], 'pop', .4], [R['b3'], 'pop', .4], [T[10], 'toc', .6], [R['d3'], 'carillon', .3], [w(11, 'A'), 'pop', .8], [R['v2'], 'carillon', .28], [w(11, 'B'), 'pop', .8], [R['v5'], 'cloche', .3, 1.8]]
M = lambda k, a, b, v=.5: {'type': k, 'debut': a, 'fin': b, 'volume': v}
FS.assembler(*sys.argv[1:5], D, B, [[0, T[7], 'interieur', .24], [T[7], R['d2'], 'interieur', .30], [R['d2'], D, 'interieur', .22]], [M('marimba', 0, T[10]), M('marimba_mineur', T[10], R['d3'], .45), M('marimba', R['d3'], D)],
             [(w(11, 'A') - .05, D, 'A', 'Champion olympique', FS.ROUGE), (w(11, 'B') - .05, D, 'B', 'Tout cacher', FS.BLEU)],
             "vingt|minutes|impossible|respirer|sous|l'eau|toujours|mieux|quarante|record|monde|france|poisson|humain|photo|l'amphi|dédicace|discret|dix|ans|club|poissons|champion|olympique|caches|léa",
             hauteurs=[(R[n], FIN[n], y) for n, y in json.load(open(ICI / 'hauteurs.json')).items()], y_choix=(1500, 1630))   # hauteurs mesurées dans la scène (HAUT=…)
