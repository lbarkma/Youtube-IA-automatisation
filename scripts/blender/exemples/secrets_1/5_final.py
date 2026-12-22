# Assemblage final : python 5_final.py <montage.mp4> <voix.wav> <captions.json> <sortie.mp4>
import json, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI), str(ICI.parents[1])]
import final_short as FS
from temps import D, DEB as R, FIN, T, w
# chaque secret qui s'affiche : même signal (pop) ; les gros secrets ont en plus une cloche
B = [[.02, 'pop', .8], [.05, 'cloche', .22, 2.0]] + [[R['a1'] + .05 + .12 * i, 'pop', .55] for i in range(4)]
B += [[R[n] - .1, 'whoosh', .28] for n in ('a1', 'a2', 'a3', 'b1', 'b3', 'c1', 'c3', 'm1', 'n1', 'n6', 'p1', 'r1')]
B += [[R['a4'], 'tenue', .3, 1.2], [T[3] + .02, 'toc', .8], [T[3], 'pop', .6], [R['b4'] + .1, 'whoosh', .3], [R['c1'] + .05, 'pop', .7], [R['c2'], 'toc', .5], [T[6], 'pop', .8], [T[6], 'cloche', .22, 1.6]]
B += [[w(7, 'grand-mère') + .1, 'pop', .8], [R['m2'], 'carillon', .3], [w(7, 'Loto') - .05, 'piece', .7], [R['n1'] + .05, 'pop', .7]] + [[w(8, 'clignote') - .1 + .18 * i, 'tic', .9] for i in range(5)]
B += [[R['n5'], 'cloche', .35, 2.2], [w(10, 'aussi') - .05, 'tenue', .5, 2.2], [R['n7'], 'toc', .8], [w(11, 'tête') - .1, 'pop', .8], [w(11, 'aimes'), 'cloche', .4, 3.0], [w(12, 'A'), 'pop', .8], [w(12, 'B'), 'pop', .8], [T[13], 'pop', .8], [w(13, 'secret'), 'cloche', .22, 2.0]]
M = lambda k, a, b, v=.5: {'type': k, 'debut': a, 'fin': b, 'volume': v}
MUS = [M('marimba', 0, T[8]), M('marimba_mineur', T[8], T[13], .55), M('marimba', T[13], D)]
FS.assembler(*sys.argv[1:5], D, B, [[0, R['m1'], 'interieur', .22], [R['m1'], R['n1'], 'interieur', .22], [R['n1'], D, 'nuit', .28]], MUS,
             [(w(12, 'A') - .05, T[13], 'A', 'Tu lui avoues tout', FS.ROUGE), (w(12, 'B') - .05, T[13], 'B', 'Tu gardes ton amie', FS.BLEU)],
             'secrets?|triché|triche|yaourts?|loto|gagnante|deux|mois|clignote|tout|aussi|jamais|trois|ans|aimes|tête',
             hauteurs=[(R[n], FIN[n], y) for n, y in json.load(open(ICI / 'hauteurs.json')).items()], y_choix=(1500, 1630))   # hauteurs mesurées dans la scène (HAUT=…)
