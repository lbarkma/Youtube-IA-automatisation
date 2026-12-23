# Assemblage final : python 5_final.py <montage.mp4> <voix.wav> <captions.json> <sortie.mp4>
import json, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI), str(ICI.parents[1])]
import final_short as FS
from temps import D, DEB as R, FIN, T, w
B = [[.0, 'whoosh', .6], [.03, 'pop', .7], [.05, 'cloche', .2, 1.6]]
B += [[R[n] - .1, 'whoosh', .28] for n in ('h1', 'h3', 'a1', 'd1', 'k1', 's1', 'm1', 'u1', 'u6', 'b0', 'b4', 'v1', 'v3', 'q1')]
B += [[R['a1'], 'toc', .9], [w(0, 'MENTAL') - .05, 'pop', .6], [w(2, 'six') - .05, 'pop', .65], [w(4, 'quatre') - .05, 'pop', .65], [R['k5'], 'boing', .4], [w(6, 'quarante') - .05, 'cloche', .22, 1.5], [w(8, 'dix') - .05, 'carillon', .32], [R['m4'], 'pop', .5]]
B += [[R['u2'], 'chute', .5], [R['u5'], 'pop', .5], [R['u6'], 'carillon', .28], [T[13], 'tenue', .45, 2.4], [w(13, 'quatre') - .05, 'cloche', .3, 2.0]]   # ton âge s'écroule, puis Mamie prend 63 ans d'un coup
B += [[w(15, 'A'), 'pop', .8], [w(15, 'B'), 'pop', .8], [R['q2'], 'cloche', .22, 1.6]]
M = lambda k, a, b, v=.5: {'type': k, 'debut': a, 'fin': b, 'volume': v}
H = json.load(open(ICI / 'hauteurs.json'))   # mesurées dans la scène (HAUT=…) : jamais sur un visage
FS.assembler(*sys.argv[1:5], D, B, [[0, T[4], 'interieur', .24], [T[4], T[10], 'interieur', .14], [T[10], T[13], 'nuit', .18], [T[13], D, 'interieur', .24]], [M('marimba', 0, T[13]), M('marimba_mineur', T[13], R['v1'], .5), M('marimba', R['v1'], D)],
             [(w(15, 'A') - .05, D, 'A', 'Le ciné avec Léa', FS.ROUGE), (w(15, 'B') - .05, D, 'B', 'Danser avec Mamie', FS.BLEU)],
             "goûter|âge|mental|six|quatre|dinosaure|cabane|quarante-sept|loyer|dix-neuf|danser|écroule|s'écroule|ciné|quatre-vingt-deux|personne|léa|mamie", bpm=104,
             hauteurs=[(R[n], FIN[n], y) for n, y in H.items()], y_choix=(1500, 1630))
