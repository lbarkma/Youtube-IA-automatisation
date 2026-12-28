# Assemblage final : python 5_final.py <montage.mp4> <voix.wav> <captions.json> <sortie.mp4>
import sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI), str(ICI.parents[1])]
import final_short as FS
from temps import D, DEB as R, FIN, T, w
faux = [w(0, 'Jamais') + .12, T[4] + .05, w(11, 'promo') - .05, w(14, 'perdue') + .1]   # chaque mensonge de plus : même signal (pop + cloche grave)
B = [[.02, 'pop', .8], [.05, 'cloche', .22, 2.0]] + [[t, 'pop', .8] for t in faux] + [[t, 'cloche', .26, 1.6] for t in faux]
B += [[R[n] - .1, 'whoosh', .28] for n in ('a1', 'a2', 'a3', 'a4', 'c1', 'd2', 'e2', 'f2', 'i_bague', 'i_recu', 'v1', 'm2', 'p2', 'p3')]
B += [[R['a2'] + .03, 'pop', .5], [R['a3'] + .03, 'pop', .5], [R['i_etiquette'] + .15, 'tic', .9], [R['c4'] + .05, 'pop', .5], [R['d2'] + .05, 'cloche', .4, 2.5], [R['d2'], 'tenue', .35, 1.5], [R['e1'] + .02, 'toc', .8]]
B += [[T[10] - .05, 'carillon', .3], [T[10] + .1, 'applaudissements', .16, 1.0], [R['i_bague'] + .5, 'tenue', .5, 2.4], [R['i_bague'] + .55, 'piece', .35], [w(14, 'perdue') + .1, 'tenue', .45, 2.0], [R['i_recu'] + .2, 'tic', .8], [w(15, 'vendue'), 'cloche', .42, 3.0], [w(15, 'quatre'), 'piece', .7]]
B += [[t, 'pop', .6] for t in (w(17, 'faim') - .05, w(17, 'fatiguée') - .05, w(17, 'bien') - .05)] + [[R['v1'] + .25 + .25 * i, 'tic', .9] for i in range(11)] + [[w(18, 'quatre'), 'piece', .6], [w(19, 'A'), 'pop', .8], [w(19, 'B'), 'pop', .8], [w(20, 'quoi'), 'pop', .7]]
M = lambda k, a, b, v=.5: {'type': k, 'debut': a, 'fin': b, 'volume': v}
MUS = [M('marimba', 0, R['d2']), M('marimba_mineur', R['d2'], R['f2']), M('marimba', R['f2'], T[12]), M('marimba_mineur', T[12], T[20], .55), M('marimba', T[20], D)]
# sous-titres entre le chiffre et la tête dans les gros plans : jamais sur un visage
Y = {'a0': 1000, 'a0b': 930, 'a2': 905, 'a3': 960, 'a4': 790, 'b1': 835, 'b2': 780, 'b4': 912, 'c4': 1000, 'd2': 985, 'f1': 880, 'h1': 970, 'h2': 910, 'j2': 895, 'j3': 1035, 'm1': 740, 'n2': 830, 'n3': 1330, 'v1': 1620, 'm2': 800, 'p2': 815, 'p3': 863, 'q1': 990}
FS.assembler(*sys.argv[1:5], D, B, [[0, T[17], 'interieur', .22], [T[17], T[18], 'interieur', .3], [T[18], R['m2'], 'nuit', .25], [R['m2'], D, 'interieur', .22]], MUS,
             [(w(19, 'A') - .05, T[20], 'A', 'Racheter la bague', FS.ROUGE), (w(19, 'B') - .05, T[20], 'B', 'Partir au ski avec Léa', FS.BLEU)],
             'mensonges?|trente-sept|trente-huit|zéro|jamais|quatre|mille|huit|cents?|treize|toi|disparu|perdue|vendue|dix|minutes',
             hauteurs=[(R[n], FIN[n], y) for n, y in Y.items()], y_choix=(1470, 1600))
