# Assemblage final : python 5_final.py <montage.mp4> <voix.wav> <captions.json> <sortie.mp4>
import json, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI), str(ICI.parents[1])]
import final_short as FS
from temps import D, DEB as R, FIN, T, w
B = [[.0, 'whoosh', .8], [.03, 'pop', .7], [.05, 'cloche', .22, 1.6]]
B += [[R[n] - .1, 'whoosh', .28] for n in ('a1', 'h1', 'b1', 'c1', 'd1', 'e1', 'f1', 'g1', 'i1', 'v1', 'v2', 'q1')]
B += [[w(1, 'OBLIGATOIRE') - .05, 'toc', .9], [R['b2'], 'pop', .6], [R['c2'], 'pop', .6], [R['d2'], 'pop', .6], [R['e2'], 'pop', .6], [R['e3'], 'carillon', .32], [R['e5'], 'toc', .6], [R['f2'], 'pop', .6], [R['f4'], 'pop', .5], [R['f6'], 'toc', .7]]
B += [[t + .17 * i, 'pas', .5] for t, n in ((R['d1'], 11), (R['d3'], 11), (R['g1'], 6)) for i in range(n)]   # Maman court sans pouvoir s'arrêter
B += [[T[14] + .1 + .5 * i, 'tic', .6] for i in range(4)] + [[T[14], 'cloche', .3, 2.4], [R['i2'], 'tenue', .4, 1.6], [w(15, 'A'), 'pop', .8], [w(15, 'B'), 'pop', .8], [R['q2'], 'cloche', .22, 1.6]]
M = lambda k, a, b, v=.5: {'type': k, 'debut': a, 'fin': b, 'volume': v}
H = json.load(open(ICI / 'hauteurs.json'))   # mesurées dans la scène (HAUT=…) : jamais sur un visage
FS.assembler(*sys.argv[1:5], D, B, [[0, T[4], 'interieur', .26], [T[4], T[8], 'interieur', .16], [T[8], D, 'interieur', .26]], [M('marimba', 0, T[13]), M('marimba_mineur', T[13], R['v1'], .5), M('marimba', R['v1'], D)],
             [(w(15, 'A') - .05, D, 'A', 'Libérer Maman', FS.ROUGE), (w(15, 'B') - .05, D, 'B', 'Te libérer, toi', FS.BLEU)],
             "secours|résolution|obligatoire|jamais|sucre|crier|sport|courir|vérité|aime|t'aime|non|console|oui|minuit|seule|maman|tienne", bpm=108,
             hauteurs=[(R[n], FIN[n], y) for n, y in H.items()], y_choix=(1500, 1630))
