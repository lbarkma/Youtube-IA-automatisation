# Son final de la 1re minute : python 5_final.py <montage muet.mp4> <voix.wav> <sortie.mp4>   (voix.wav vient de 1_assembler.py)
import subprocess, sys, tempfile
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI), str(ICI.parents[2])]
import final_short as FS, son_toi as ST
from temps import D, DEB as R, FIN, T, E, w
B = [[0, 'whoosh', .5], [w(0, 'HUMAIN') - .32, 'whoosh', .3], [w(1, '412') - .1, 'pop', .4], [w(1, 'passoire') - .02, 'toc', .45], [w(1, 'passe'), 'pop', .35], [T[2] - .12, 'bip', .7],
     [R['d1'], 'whoosh', .25], [w(3, 'sonne'), 'bip', .55], [R['d3'], 'whoosh', .25], [w(3, 'bulle'), 'plop', .45],
     [w(4, 'pas'), 'pas', .9], [w(4, 'pas', 1), 'pas', .9], [w(4, 'vert') - .02, 'bip', .6],
     [E[5] + .02, 'gargouille', 1.0, 1.0], [T[6] - .1, 'tic', .5], [E[7] + .08, 'tic', .5], [E[7] + .30, 'tic', .5],
     [R['i1'] + .05, 'alarme', .8, 1.05], [R['i1'], 'whoosh', .5],
     [R['j1'] - .05, 'bascule', .30], [w(9, '7'), 'cloche', .28, 1.6]] + [[w(9, "s'allume") - .15 + .13 * k, 'allume', .42] for k in range(5)]
B += [[R['l2'] - .06, 'toc', .5], [R['l4'] - .06, 'plop', .5], [R['l8'] + .1, 'bip', .5], [R['l8'] + .8, 'pop', .3], [w(19, 'soupe') - .05, 'pop', .4], [w(19, 'câlins') - .05, 'pop', .4], [w(19, 'mentir') - .05, 'pop', .4],
      [w(20, 'coule'), 'plop', .45], [w(20, 'coule') + .45, 'plop', .35], [R['o1'], 'whoosh', .25], [w(22, 'répète'), 'bip', .4],
      [R['p1'] + .15, 'fusee', .6, 2.4], [R['p2'], 'whoosh', .25], [w(23, 'On') - .1, 'toc', .3], [R['r1'], 'whoosh', .22], [R['r2'] + .15, 'eau', .22, 1.3]]
B += [[R['s1'], 'pop', .3], [R['s3'], 'pop', .3], [T[29] - .02, 'pouet', .8], [R['u1'], 'whoosh', .25], [w(30, 'détecteur'), 'bip', .5], [w(30, 'détecteur') + .25, 'bip', .5], [E[30] + .06, 'pouet', .35, .2], [E[30] + .26, 'chute', .22, .35],
      [R['y2'], 'cloche', .45, 1.6]] + [[R['y2'] - .9 + .45 * k, 'tic', .7] for k in range(5)]
M = lambda k, a, b, v=.5: {'type': k, 'debut': a, 'fin': b, 'volume': v}
MUS = [M('marimba', 0, E[5] - .75), M('marimba', T[9], R['y1'] - .1)]   # fond léger majeur (validé pour les longues) ; silence sur le gargouillis et avant 8 h 12
AMB = [[0, R['j1'], 'aube', .20], [R['j1'], R['k1'], 'aube', .35], [R['k1'], R['p1'], 'interieur', .24], [R['p1'], D, 'aube', .30]]
src, voix, sortie = sys.argv[1:4]; son = tempfile.mkdtemp() + '/s.wav'
ST.ecrire(FS.mixer(voix, D, B, AMB, MUS, 104), son)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', src, '-i', son, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=9', '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', '-map_metadata', '-1', '-movflags', '+faststart', '-shortest', sortie], check=True)
print('son', len(B), 'bruits', D, 's')
