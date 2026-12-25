"""Version TikTok : le Short « appel » jusqu'à « C'est au cas où », la scène des messages, la question au spectateur, le dernier train, puis le vote (coupe nette).
  python 5_final.py <short_appel.mp4 sans texte> <dossier voix du Short> <suite.mp4> <dossier voix de la suite> <sortie.mp4>
(dossiers voix = sorties de 1_assembler.py : voix.wav, captions.json). Tout est recalé par la table SEG.
Besoin de exemples/appel_1/temps.py (minutage du Short d'origine). Sortie d'environ 65 Mo : la réencoder à 2 700 kb/s pour TikTok (moins de 25 Mo)."""
import importlib.util, json, os, subprocess, sys, tempfile
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI), str(ICI.parents[1])]
import numpy as np
import final_short as FS
from voix_main import SR, lire
def module(p): s = importlib.util.spec_from_file_location(p.parent.name + '_temps', p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
A, S = module(ICI.parent / 'appel_1/temps.py'), module(ICI / 'temps.py'); R, FIN, T, w = A.DEB, A.FIN, A.T, A.w; r, sw = S.DEB, S.w
src1, voix1, src2, voix2, sortie = sys.argv[1:6]; tmp = tempfile.mkdtemp()
q24 = lambda t: round(t * 24) / 24
SEG = [('a', 0, R['g1']), ('s', 0, S.D), ('a', R['q1'], q24(A.E[17] + .18)), ('a', R['g1'], R['v0']), ('a', R['v0'], q24(A.E[16] + .10))]   # (source, début, fin)
DEC, t = [], 0
for k, a, b in SEG: DEC.append(t - a); t += b - a
D = round(t, 5); print('durée', D, [(k, round(a + d, 2)) for (k, a, b), d in zip(SEG, DEC)])
def n(src, t0):   # instant dans la source → instant dans la vidéo (None : coupé)
    return next((t0 + d for (k, a, b), d in zip(SEG, DEC) if k == src and a - 1e-6 <= t0 < b), None)
a, s = lambda x: n('a', x), lambda x: n('s', x)
# image
flt = ''.join(f"[{0 if k == 'a' else 1}:v]trim=start_frame={round(a0 * 24)}:end_frame={round(b0 * 24)},setpts=PTS-STARTPTS[v{i}];" for i, (k, a0, b0) in enumerate(SEG))
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', src1, '-i', src2, '-filter_complex', flt + ''.join(f'[v{i}]' for i in range(len(SEG))) + f'concat=n={len(SEG)}[v]', '-map', '[v]', '-r', '24', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '10', tmp + '/image.mp4'], check=True)
# voix et sous-titres
V, C = np.zeros(int(D * SR) + SR, np.float32), []
for (k, a0, b0), d in zip(SEG, DEC):
    dos = voix1 if k == 'a' else voix2; v = lire(dos + '/voix.wav'); L = (A if k == 'a' else S).L
    for l in L:
        if a0 - .1 <= l['start'] < b0 - .1: i, j = int(max(0, l['start'] - .005) * SR), int((l['end'] + .06) * SR); x = v[i:j]; p = int((max(0, l['start'] - .005) + d) * SR); p = max(p, 0); V[p:p + len(x)] += x
    C += [dict(w=c['w'], s=c['s'] + d, e=min(c['e'], b0) + d) for c in json.load(open(dos + '/captions.json')) if a0 - .1 <= c['s'] < b0 - .1]
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', tmp + '/voix.wav'], input=V.tobytes(), check=True); json.dump(sorted(C, key=lambda c: c['s']), open(tmp + '/c.json', 'w'))
# bruitages du Short (5_final.py de appel_1), recalés, puis ceux de la scène en plus
B = [[.02, 'pop', .8], [.05, 'cloche', .22, 2.0]] + [[R[x] - .1, 'whoosh', .26] for x in ('a1', 'a2', 'a3', 't1', 'l1', 'l4', 'g0', 'p1', 'h2', 'p2', 'h7', 'd1', 'h8', 'v0', 'v1', 'v2')] + [[R['g1'] + .01, 'whoosh', .26], [R['q1'] + .01, 'whoosh', .22]]
B += [[w(1, 'zéro') - .05, 'pop', .7], [w(2, 'pigeon') - .05, 'carillon', .28], [w(3, 'trois') - .05, 'pop', .7], [R['i_lea'], 'sonnerie', .4, FIN['i_lea'] - R['i_lea']], [R['l5'], 'applaudissements', .16, 1.1], [R['h1'], 'pop', .5]]
B += [[R['i_liste'] + .1, 'tic', .8], [R['i_liste'] + .45, 'tic', .8], [R['i_papa'] + .02, 'cloche', .4, 2.6], [R['i_papa'], 'pop', .6], [R['p1'], 'tenue', .4, 1.6]]
B += [[R['i_sonne'] + .05, 'tonalite', .28, FIN['i_sonne'] - R['i_sonne'] - .1], [R['p2'] + .02, 'pop', .7]] + [[float(x), 'tic', .45] for x in np.arange(R['p2'] + .1, R['p3'] - .1, .06)]
B += [[R['s1'], 'tic', .8], [R['s2'], 'tic', .8], [R['i_grand'] + .1, 'tic', .7], [R['s3'], 'cloche', .22, 2.4], [w(11, 'reposé') + .15, 'toc', .35], [R['d2'], 'tenue', .32, 2.2]]
B += [[R['g1'] + .02, 'carillon', .34], [w(15, 'dix'), 'tic', .9], [w(15, 'minutes'), 'tic', .9], [R['v0'] + .02, 'pop', .8], [R['v1'], 'carillon', .22], [w(16, 'B'), 'pop', .8]] + [[float(x), 'tic', .45] for x in np.arange(R['v3'] + .08, FIN['v3'] - .1, .06)] + [[w(17, 'qui'), 'cloche', .26, 2.4]]
B = [[a(b[0])] + b[1:] for b in B if a(b[0]) is not None]
Z = [[.35, 'tonalite', .22, .4], [r['k1'], 'whoosh', .24], [r['k2'], 'pop', .6], [r['i_notif'], 'cloche', .4, 2.2], [r['i_notif'], 'pop', .7]] + [[float(x), 'tic', .5] for x in np.arange(r['i_liste'] + .06, S.FIN['i_liste'] - .08, .07)]
Z += [[r['k4'], 'tenue', .34, 2.0], [r['m1'], 'pop', .55], [r['m3'], 'pop', .55], [r['m5'], 'pop', .55], [r['m1'] - .1, 'whoosh', .22], [r['m3'] - .1, 'whoosh', .22], [r['m5'] - .1, 'whoosh', .22], [r['m6'], 'tenue', .30, 2.4], [r['i_mot'] + .05, 'cloche', .24, 2.4], [r['k5'], 'whoosh', .18]]
B += [[s(b[0])] + b[1:] for b in Z if s(b[0]) is not None]
G = DEC[3]; Q = DEC[2]; M = lambda k, x, y, v=.5: {'type': k, 'debut': x, 'fin': y, 'volume': v}
FS.assembler(tmp + '/image.mp4', tmp + '/voix.wav', tmp + '/c.json', sortie, D, B,
             [[0, R['a2'], 'interieur', .16], [R['a2'], T[6], 'nuit', .16], [T[6] - .1, R['p1'], 'gare', .22], [R['p1'], T[13], 'interieur', .16], [T[13], T[14], 'gare', .16], [T[14], DEC[1], 'interieur', .16], [DEC[1], s(r['k1']), 'gare', .18], [s(r['k1']), R['q1'] + Q, 'interieur', .14], [R['g1'] + G, D, 'gare', .2]],
             [M('marimba', 0, R['i_papa']), M('marimba_mineur', R['i_papa'], R['p2'], .5), M('marimba', R['p2'], R['p6'], .42), M('marimba_mineur', R['p6'], R['g1'] + G, .52), M('marimba', R['g1'] + G, D)],
             [(R['v0'] + DEC[4], D + 1, 'A', 'Monter dans le train', FS.ROUGE), (R['v0'] + DEC[4] + .12, D + 1, 'B', 'Partir avec Léa', FS.BLEU)],
             'jours|zéro|trois|pigeon|papa|deux|cent|douze|furieux|jamais|déranger|prénom|assiettes|dernier|train|dix|minutes|léa|appel|messages|onze|manques|gâteau|mauvais|bouton', hauteurs=[(0, D + 1, 1490)], y_choix=(1215, 1350))
