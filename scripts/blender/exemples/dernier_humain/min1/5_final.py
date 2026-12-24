# Son final de la 1re minute : python 5_final.py <montage muet.mp4> <voix.wav> <sortie.mp4>   (voix.wav vient de 1_assembler.py)
import subprocess, sys, tempfile
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI), str(ICI.parents[2])]
import final_short as FS, son_toi as ST
from temps import D, DEB as R, FIN, T, E, w
B = [[0, 'whoosh', .5], [w(0, 'HUMAIN') - .32, 'whoosh', .3], [R['a1'], 'whoosh', .3], [w(1, '412') - .1, 'pop', .4], [w(1, 'passoire') - .02, 'toc', .5], [w(1, 'passe'), 'pop', .35], [T[2] - .12, 'bip', .7],
     [w(3, 'sonne'), 'bip', .55], [R['d3'], 'whoosh', .25], [w(3, 'bulle'), 'plop', .45],
     [w(4, 'pas'), 'pas', .9], [w(4, 'pas', 1), 'pas', .9], [w(4, 'vert') - .02, 'bip', .6],
     [E[5] + .02, 'gargouille', 1.0, .9], [R['g1'], 'tic', .4], [E[7] + .30, 'tic', .5], [E[7] + .60, 'tic', .5],
     [R['i1'] + .05, 'alarme', .8, 1.05], [R['i1'], 'whoosh', .5],
     [R['j1'] - .05, 'bascule', .30], [w(9, '7'), 'cloche', .28, 1.6]] + [[w(9, "s'allume") - .15 + .13 * k, 'allume', .42] for k in range(5)]
B += [[R['r1'], 'whoosh', .2], [R['r2'] + .15, 'eau', .22, 1.4], [T[14] - .04, 'toc', .6], [T[16] - .04, 'plop', .6], [R['l8'] + .1, 'bip', .5], [E[20] + .12, 'pop', .3],
      [w(21, 'soupe') - .05, 'pop', .4], [w(21, 'câlins') - .05, 'pop', .4], [w(21, 'mentir') - .05, 'pop', .4], [w(22, 'coule'), 'plop', .45], [w(22, 'coule') + .45, 'plop', .35], [R['o1'], 'whoosh', .25], [w(24, 'répète'), 'bip', .4]]
B += [[R['s1'], 'pop', .3], [E[27] + .22, 'tic', .4], [T[28] - .02, 'pouet', .8], [R['u1'], 'whoosh', .25], [w(29, 'détecteur'), 'bip', .5], [w(29, 'détecteur') + .25, 'bip', .5], [E[29] + .06, 'pouet', .35, .2], [E[29] + .26, 'chute', .22, .35],
      [R['x1'] + .1, 'pop', .3], [R['y2'], 'cloche', .45, 1.6]] + [[R['y2'] - .9 + .45 * k, 'tic', .7] for k in range(5)]
M = lambda a, b, v=.5: {'type': 'marimba', 'debut': a, 'fin': b, 'volume': v}
# fond léger majeur (validé pour les longues), coupé net sur chaque chute : le silence fait rire (TOI : six à quatorze silences par minute)
MUS = [M(0, w(5, 'gargouille') - .15), M(T[9], T[13] - .1), M(T[13], E[19]), M(T[21] - .1, E[23] - .35), M(T[24] - .05, E[27] - .5), M(T[29], E[29]), M(T[31], E[31] - .3)]
AMB = [[0, w(5, 'gargouille'), 'aube', .14], [R['i1'], R['j1'], 'aube', .12], [R['j1'], R['k1'], 'aube', .22], [R['k1'], R['s1'], 'interieur', .10], [R['s1'], E[27], 'aube', .18], [R['u1'], R['y1'], 'aube', .16]]
src, voix, sortie = sys.argv[1:4]; son = tempfile.mkdtemp() + '/s.wav'
ST.ecrire(FS.mixer(voix, D, B, AMB, MUS, 104), son)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', src, '-i', son, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=9', '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', '-map_metadata', '-1', '-movflags', '+faststart', '-shortest', sortie], check=True)
print('son', len(B), 'bruits', D, 's')
