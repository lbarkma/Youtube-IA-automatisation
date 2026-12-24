# Assemblage final : python 5_final.py <montage.mp4> <voix.wav> <captions.json> <sortie.mp4>
import json, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI), str(ICI.parents[1])]
import final_short as FS
from temps import D, DEB as R, FIN, T, w
def coeur(a, b, bpm):   # poum-poum : le même cœur pour deux
    t, out = a, []
    while t < b - .15: out += [[t, 'toc', .42], [t + .13, 'toc', .26]]; t += 60 / bpm
    return out
B = [[.02, 'pop', .8], [.05, 'cloche', .2, 1.6]] + coeur(R['x2'], R['x4'], 130) + coeur(R['x6'], T[10], 140) + coeur(R['x9'] + .5, R['y1'], 160)
B += [[R[n] - .1, 'whoosh', .28] for n in ('a0b', 'a2', 'a3', 'b1', 'k1', 'k3', 'k5', 'x1', 'x4', 'x8', 'y3')]
B += [[R['a1'], 'pop', .5], [R['a4'], 'cloche', .3, 1.8], [T[2], 'toc', .7], [w(3, 'faim'), 'pop', .5], [w(4, 'piment') - .05, 'tic', .9], [w(4, 'piment') + .15, 'tenue', .4, 1.2], [T[5], 'cloche', .3, 1.6], [R['k4'] + .25, 'eau', .5], [R['k6'], 'eau', .4]]
B += [[T[7], 'pop', .4], [T[8] + .1, 'pop', .5], [R['x5'], 'toc', .7], [T[10], 'carillon', .22], [w(10, 'dans') - .1, 'carillon', .3], [w(11, 'A'), 'pop', .8], [w(11, 'B'), 'pop', .8], [R['y2'] + .1, 'cloche', .35, 2.0], [R['y3'], 'pop', .7]]
M = lambda k, a, b, v=.5: {'type': k, 'debut': a, 'fin': b, 'volume': v}
FS.assembler(*sys.argv[1:5], D, B, [[0, T[4], 'interieur', .22], [T[4], T[7], 'interieur', .32], [T[7], D, 'nuit', .26]], [M('marimba', 0, T[7]), M('marimba_mineur', T[7], T[10], .5), M('marimba', T[10], D)],
             [(w(11, 'A') - .05, D, 'A', 'Garder ce lien', FS.ROUGE), (w(11, 'B') - .05, D, 'B', "L'effacer", FS.BLEU)],
             "crush|ressentait|ressens|tout|pincer|faim|loup|piment|brûle|l'eau|pleure|cœur|toi|surprise|deux|sens|toujours|l'effacer",
             hauteurs=[(R[n], FIN[n], y) for n, y in json.load(open(ICI / 'hauteurs.json')).items()], y_choix=(1500, 1630))   # hauteurs mesurées dans la scène (HAUT=…)
