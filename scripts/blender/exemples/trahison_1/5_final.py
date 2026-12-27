# Assemblage final : python 5_final.py <montage.mp4> <voix.wav> <captions.json> <sortie.mp4>
import json, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI), str(ICI.parents[1])]
import final_short as FS
from temps import D, DEB as R, FIN, T, w
B = [[.0, 'whoosh', .7], [.03, 'pop', .7], [.05, 'cloche', .2, 1.6]]
B += [[R[n] - .1, 'whoosh', .28] for n in ('h1', 'h3', 'a1', 'b1', 'c1', 'd1', 'e1', 'f1', 'g3', 'k1', 'm1', 'n1', 'v1', 'v3', 'q1')]
B += [[w(0, 'COMBIEN') - .05, 'pop', .6], [w(2, 'vingt') - .05, 'piece', .55], [R['b3'], 'toc', .5], [R['b4'], 'piece', .5], [w(4, 'un') - .05, 'pop', .6], [R['c3'], 'toc', .7], [w(6, 'zéro') - .05, 'toc', .8], [R['d4'], 'pop', .5]]
B += [[w(8, 'un') - .05, 'carillon', .32], [w(8, 'un') + .1, 'piece', .5], [R['f2'], 'chute', .5], [R['g3'], 'tenue', .5, 2.2], [w(12, 'quinze') - .05, 'piece', .45]]   # le million, puis le chiffre qui tombe
B += [[R['k3'], 'applaudissements', .22, 1.6], [R['k3'] + .05, 'carillon', .3], [w(13, 'quinze') - .05, 'piece', .45], [R['m2'], 'cloche', .25, 1.8], [R['n2'], 'pop', .5], [w(17, 'A'), 'pop', .8], [w(17, 'B'), 'pop', .8], [R['q2'], 'cloche', .22, 1.6]]
M = lambda k, a, b, v=.5: {'type': k, 'debut': a, 'fin': b, 'volume': v}
H = json.load(open(ICI / 'hauteurs.json'))   # mesurées dans la scène (HAUT=…) : jamais sur un visage
FS.assembler(*sys.argv[1:5], D, B, [[0, T[4], 'interieur', .24], [T[4], T[6], 'interieur', .16], [T[6], D, 'interieur', .24]], [M('marimba', 0, T[10]), M('marimba_mineur', T[10], R['k3'], .5), M('marimba', R['k3'], D)],
             [(w(17, 'A') - .05, D, 'A', 'Le ciné avec Léa', FS.ROUGE), (w(17, 'B') - .05, D, 'B', 'La fête de Théo', FS.BLEU)],
             'trahir|combien|trahirait|vingt|quinze|euros|espèces|bonbon|télé|zéro|gratuit|un|million|effondre|dos|console|surprise|jamais|ciné|prix', bpm=104,
             hauteurs=[(R[n], FIN[n], y) for n, y in H.items()], y_choix=(1500, 1630))
