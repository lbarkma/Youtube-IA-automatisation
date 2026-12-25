"""Début resserré de « MENSONGES » sans nouveau rendu ni nouvelle voix : la question d'abord, la réplique de Maman ensuite.

    python 6_debut_rapide.py <montage.mp4 sans sous-titres> <voix.wav> <captions.json> <sortie.mp4>

Avant : réplique 0 → 3,07 s, « Et si » à 3,11 s, 1re coupe à 2,0 s. Après : « Et si » dès 0 s sur Maman et son 4 812, 1re coupe à 0,5 s.
La durée ne change pas : seuls les 5,68 premières secondes sont remontées, le reste est identique.
"""
import json, runpy, subprocess, sys, tempfile, wave
from pathlib import Path
import numpy as np
from PIL import Image
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI), str(ICI.parents[1])]
import final_short as FS
import temps
W, H, FPS = 1080, 1920, 24; src, voix, caps, sortie = sys.argv[1:5]; tmp = tempfile.mkdtemp()
A, B = 3.07, 5.68   # fin de la réplique de Maman, fin de la question (dans la voix d'origine)
f = {n: round(temps.DEB[n] * FPS) for n in ('a0b', 'a1', 'a2', 'a3', 'a4', 'b1')}
OUV = 12; Q = OUV + f['b1'] - f['a2']; dq = Q / FPS   # la question dure Q images, puis la réplique garde sa synchro des lèvres
# --- images : (n° d'image d'origine, zoom). L'ouverture prend les images 11 à 16, bouche fermée (final_short les joue en aller-retour)
ordre = [(i, 1) for i in [11] * (OUV - 6) + list(range(11, 17))] + [(i, 1) for i in range(f['a2'], f['b1'])] + [(i, 1 if not 24 <= i < f['a0b'] else 1.12) for i in range(f['a1'])]
assert len(ordre) == f['b1'], (len(ordre), f['b1'])
lit = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
ecrit = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'fast', '-crf', '8', '-pix_fmt', 'yuv420p', tmp + '/m.mp4'], stdin=subprocess.PIPE)
lire = lambda: lit.stdout.read(W * H * 3); tete = [lire() for _ in range(f['b1'])]
for i, z in ordre:
    b = tete[i]
    if z != 1:   # recadrage serré sur « mentir ? » : une coupe de plus dans la réplique
        im = Image.frombytes('RGB', (W, H), b); w, h = W / z, H / z; x, y = (W - w) / 2, (H - h) * .45; b = im.resize((W, H), Image.LANCZOS, (x, y, x + w, y + h)).tobytes()
    ecrit.stdin.write(b)
del tete
while len(b := lire()) == W * H * 3: ecrit.stdin.write(b)
ecrit.stdin.close(); assert ecrit.wait() == 0
# --- voix : question, réplique, puis la suite à sa place
with wave.open(voix) as v: par = v.getparams(); s = np.frombuffer(v.readframes(par.nframes), np.int16).reshape(-1, par.nchannels)
k = lambda t: int(round(t * par.framerate)); n = s.copy(); n[:k(B)] = 0; n[:k(dq)] = s[k(A):k(A) + k(dq)]; n[k(dq):k(dq) + k(A)] = s[:k(A)]
with wave.open(tmp + '/v.wav', 'w') as v: v.setparams(par); v.writeframes(n.tobytes())
# --- minutage : mots, sous-titres et plans suivent
g = lambda t: t if t >= B - 1e-6 else t + dq if t < A else max(0., t - A)
json.dump(sorted([dict(c, s=g(c['s']), e=g(c['e'] - 1e-3)) for c in json.load(open(caps))], key=lambda c: c['s']), open(tmp + '/c.json', 'w'), ensure_ascii=False)
w0 = temps.w; temps.w = lambda *a, **q: g(w0(*a, **q)); temps.T[:] = [g(t) for t in temps.T]; ouv = OUV / FPS - f['a2'] / FPS
for n_, a, b in (('a1', 0, OUV / FPS), ('a2', temps.DEB['a2'] + ouv, temps.FIN['a2'] + ouv), ('a3', temps.DEB['a3'] + ouv, temps.FIN['a3'] + ouv), ('a4', temps.DEB['a4'] + ouv, dq), ('a0', dq, dq + f['a0b'] / FPS), ('a0b', dq + f['a0b'] / FPS, f['b1'] / FPS)): temps.DEB[n_], temps.FIN[n_] = a, b
ass = FS.assembler
def assembler(*a, hauteurs=(), **q):
    a = list(a); a[5] = [[max(0., b[0]), *b[1:]] for b in a[5]] + [[dq + 1 - .05, 'whoosh', .25]]   # a[5] = bruitages
    return ass(*a, hauteurs=[(0, OUV / FPS, 1000)] + list(hauteurs), **q)
FS.assembler = assembler; sys.argv = ['5_final.py', tmp + '/m.mp4', tmp + '/v.wav', tmp + '/c.json', sortie]
runpy.run_path(str(ICI / '5_final.py'), run_name='__main__')
