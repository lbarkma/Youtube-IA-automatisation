"""Assemblage final : python 5_final.py <montage.mp4> <voix.wav> <captions.json> <sortie.mp4>
Remet les pages d'album (décor I, dessinées par ecrans.py) à leur place entre les plans rendus, puis son et sous-titres. Pas de vote : la vidéo finit sur la question."""
import json, subprocess, sys, tempfile
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI), str(ICI.parents[1])]
import numpy as np
import final_short as FS
from ecrans import Pages
from temps import D, DEB as R, E, FIN, PLANS, T, w
src, voix, caps, sortie = sys.argv[1:5]; tmp = tempfile.mkdtemp()
# mots écrits : rien après x = 930, là où TikTok pose ses boutons
L1, L2 = ['Celle-là,', 'je lui ai racontée.', 'Elle est sauvée.'], ['Celle-là, je la garde', 'pour moi.']; A = Pages(); doux = lambda k: (lambda k: k * k * (3 - 2 * k))(min(1, max(0, k)))
interp = lambda t, *c: float(np.interp(t, *zip(*c)))
def page(n, t):
    """L'image de la page n à l'instant t de la vidéo."""
    u, k = t - R[n], (t - R[n]) / (FIN[n] - R[n])
    if n == 'o2': return A.image(2, z=1 + .10 * k, vise=(548, 700), dx=1080 * (1 - doux(u / .24)))
    if n == 'o3': return A.image(2, L1, interp(t, (w(16, 'Celle'), 0), (w(16, 'Celle', fin=True), 1), (w(16, 'je'), 1), (w(16, 'racontée', fin=True), 2), (w(16, 'Elle'), 2), (E[16], 3)), z=1.10 + .06 * k, vise=(540, 1010))
    if n == 'p3': i = min(3, int(k * 4)); return A.image((0, 1, 4, 7)[i], L1, 3, z=1.10, vise=(540, 1050), dx=1080 * (1 - doux((k * 4 - i) * 2.6)))
    if n == 'q1': return A.image('naissance', L2, interp(t, (w(18, 'Celle'), 0), (w(18, 'garde', fin=True), 1), (w(18, 'pour'), 1), (E[18], 2)), z=1.08 + .05 * k, vise=(540, 1010), calque=1, dx=1080 * (1 - doux(u / .2)))
    if n == 'q2': return A.image('naissance', L2, 2, z=1.04 + .14 * doux(k), vise=(540, 780), calque=1 - doux((u - .05) / .5))
    if n == 'q4': return A.image('naissance', z=2.1 + .45 * doux(k), vise=(500, 860))
# image : les plans du montage, dans l'ordre, et les pages entre eux
i = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
o = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1080x1920', '-r', '24', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '10', '-pix_fmt', 'yuv420p', tmp + '/image.mp4'], stdin=subprocess.PIPE)
for t, s, n in PLANS:
    for f in range(round((FIN[n] - t) * 24)):
        b = page(n, t + (f + .5) / 24).tobytes() if s == 'I' else i.stdout.read(1080 * 1920 * 3); assert len(b) == 1080 * 1920 * 3, (n, f, 'montage trop court'); o.stdin.write(b)
assert not i.stdout.read(1), 'montage trop long'; o.stdin.close(); assert o.wait() == 0
# sous-titres : rien pendant que Papi « écrit » (les mots sont déjà sur la page)
C = [c for c in json.load(open(caps)) if not any(a - .1 <= c['s'] < b for a, b in ((T[16], E[16]), (T[18], E[18])))]; json.dump(C, open(tmp + '/c.json', 'w'))
TICS = lambda a, b, v=.45: [[float(t), 'tic', v] for t in np.arange(a, b, .06)]   # le chiffre qui défile
ECRIT = lambda a, b: [[float(t), 'souffle', .10, .10] for t in np.arange(a, b, .22)]     # le stylo sur le papier
pl, pm = w(3, 'plouf') - .02, w(20, 'plouf') - .02
B = [[.02, 'pop', .8], [.05, 'cloche', .22, 2.0]] + [[R[n] - .1, 'whoosh', .24] for n in ('a1', 'a2', 'a3', 'b1', 'c1', 'd1', 'd3', 'e1', 'f1', 'h1', 'j1', 'k1', 'n1', 'o2', 'p1', 'q1', 'r1', 'r3', 's1', 'u2')]
B += [[R['a2'] + .08 * k, 'pop', .28] for k in range(9)] + [[R['b1'], 'carillon', .3], [R['b2'], 'pop', .6], [R['b3'] + .05, 'miaou', .30]]
B += [[pl - .75, 'chute', .30], [pl, 'eau', .8], [pl, 'plop', .6], [R['d5'], 'pop', .6], [R['e3'] + .1, 'toc', .35]] + ECRIT(R['e1'] + .1, R['e3'] - .1) + TICS(R['f1'] + .3, R['f3'] - .1)
B += [[R['f3'], 'pop', .7], [R['f4'], 'pop', .75], [R['f5'], 'pop', .9], [R['f5'] + .02, 'cloche', .36, 1.8], [R['g2'], 'tenue', .26, 1.2], [R['g4'] + .3, 'pop', .8], [R['h5'], 'tenue', .30, 1.0]]
B += [[R['i2'], 'porte', .9], [R['i4'], 'tenue', .22, 1.4], [R['j2'] + .4, 'tic', .7], [R['j2'] + .75, 'tic', .7], [R['j3'], 'pop', .5], [R['j3'] + .35, 'pop', .5], [R['j3'] + .8, 'pop', .6]]
B += [[R['k1'], 'toc', .5], [R['k1'] + .14, 'toc', .45], [R['k4'], 'pop', .9], [R['k4'] + .02, 'cloche', .44, 2.4], [R['l3'], 'coeur', .5, 1.2], [R['n4'] + .75, 'toc', .3]] + ECRIT(w(16, 'Celle'), E[16]) + ECRIT(R['p1'] + .1, FIN['p1'] - .3)
B += [[R['p3'] + (FIN['p3'] - R['p3']) * k / 4, 'whoosh', .22] for k in range(4)] + [[R['p4'] + .02, 'carillon', .26]] + ECRIT(w(18, 'Celle'), E[18]) + [[R['q2'] + .05, 'souffle', .22, .4], [R['q2'] + .45, 'carillon', .36], [R['q4'], 'coeur', .40, 1.0]]
B += [[pm, 'eau', .7], [pm, 'plop', .5], [R['u1'] + .3, 'pop', .9], [R['u1'] + .32, 'carillon', .38], [R['u2'] + .12, 'pop', .6]]
M = lambda k, a, b, v=.5: {'type': k, 'debut': a, 'fin': b, 'volume': v}
haut = [(R[n], FIN[n], 215) for n in ('o2', 'q2')] + [(0, D + 1, 1490)]
FS.assembler(tmp + '/image.mp4', voix, tmp + '/c.json', sortie, D, B, [[0, R['d1'], 'interieur', .16], [R['d1'], R['e1'], 'aube', .20], [R['e1'], R['i4'], 'interieur', .16], [R['i4'], R['j1'], 'nuit', .22], [R['j1'], D, 'interieur', .16]],
             [M('marimba', 0, R['f2']), M('marimba_mineur', R['f2'], R['h5'], .5), M('berceuse', R['i3'], R['k1'], .45), M('marimba_mineur', R['k1'], R['l3'], .42), M('berceuse', R['m1'], R['q1'], .55), M('berceuse', R['q2'], R['t3'], .6), M('berceuse', R['t3'], D, .65)],
             [], "souvenirs?|papi|mille|zéro|dimanche|étang|vélo|plouf|cache|cents|cent|dix|faute|oublie|histoires?|porte|sauver|album|un(?=\\.)|petit-fils|écriture|oublier|donnait|naissance|bébé|meilleur", hauteurs=haut)
