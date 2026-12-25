"""« Et si… » dès 0 s, sans nouveau rendu ni nouvelle voix : la question passe avant la 1re réplique d'un Short déjà monté.

    python debut_rapide.py <exemple> <montage.mp4 sans sous-titres> <voix.wav> <captions.json> <sortie.mp4>

Pourquoi (25/12) : SECRET ouvre sur une réplique, 60 % des gens restent ; MAMIE et MENSONGES ouvrent sur la question, 77 et 72 %.
La durée ne change pas : la réplique [0, T1[ et la question [T1, T2[ échangent leur place, tout le reste est identique.
RECETTES[exemple](f) = liste des images du nouveau début : (n° d'image d'origine, zoom, centre x, centre y), et les bruitages de l'ouverture.
"""
import json, runpy, subprocess, sys, tempfile, wave
from pathlib import Path
import numpy as np
from PIL import Image
ICI = Path(__file__).resolve().parent; W, H, FPS = 1080, 1920, 24
P = lambda a, b, z=1, x=.5, y=.5: [(i, z, x, y) for i in range(a, b)]


def ressent(d, q, r):   # Léa « pincée » en gros plan, puis toi qui te pinces ; le chiffre reste à 128 jusqu'à « Aïe ! »
    ouv = [(4, 1, .5, .4), (5, 1, .5, .4), (6, 1, .5, .4)] + [(7, 1 + .012 * k, .45, .5) for k in range(9)]
    return ouv + P(d['a2'] + 4, d['a4']) + P(d['a4'], 88) + [(i, 1, .5, .5) for i in range(87, 82, -1)] + P(0, q), [[.0, 'pop', .8], [.02, 'cloche', .2, 1.6], [.42, 'whoosh', .28]]


def sous_eau(d, q, r):   # toi sous l'eau avec « 20 minutes », resserré sur « respirer », puis la piscine entière ; la réplique démarre serrée sur ceux qui paniquent
    return P(q + 1, q + 13) + P(q + 13, d['h2'], 1.35, .5, .52) + P(d['h2'], r) + P(0, d['p2'], 1.45, .42, .42) + P(d['p2'], q), [[.0, 'eau', .6], [.02, 'cloche', .22, 1.6], [.40, 'whoosh', .28]]


def vitesse(d, q, r):   # le départ éclair à 900 km/h d'abord, puis 5 km/h, puis la vitesse choisie
    return P(2, 14) + P(q + 13, d['h3']) + P(d['h3'], r, 1.3, .44, .53) + P(0, q), [[.0, 'whoosh', .8], [.02, 'pop', .7], [.05, 'cloche', .2, 1.6]]


RECETTES = {'ressent_1': ressent, 'sous_eau_1': sous_eau, 'vitesse_1': vitesse}


def main(ex, src, voix, caps, sortie):
    dos = ICI / 'exemples' / ex; sys.path[:0] = [str(dos), str(ICI)]
    import final_short as FS, temps
    tmp = tempfile.mkdtemp(); T1, T2 = temps.T[1], temps.T[2]; d = {n: round(t * FPS) for n, t in temps.DEB.items()}; q, r = round(T1 * FPS), round(T2 * FPS); q = min((v for v in d.values() if v >= q - 1), key=lambda v: abs(v - q)); r = min(d.values(), key=lambda v: abs(v - r))
    ordre, ouverture = RECETTES[ex](d, q, r)
    while len(ordre) < r: ordre.insert(12, ordre[12])   # arrondi : une image tenue après l'ouverture
    assert len(ordre) == r, (len(ordre), r)
    lit = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    ecrit = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'fast', '-crf', '8', '-pix_fmt', 'yuv420p', tmp + '/m.mp4'], stdin=subprocess.PIPE)
    lire = lambda: lit.stdout.read(W * H * 3); tete = [lire() for _ in range(r)]
    for i, z, cx, cy in ordre:
        b = tete[i]
        if z != 1: w, h = W / z, H / z; x, y = min(max(0, cx * W - w / 2), W - w), min(max(0, cy * H - h / 2), H - h); b = Image.frombytes('RGB', (W, H), b).resize((W, H), Image.LANCZOS, (x, y, x + w, y + h)).tobytes()
        ecrit.stdin.write(b)
    del tete
    while len(b := lire()) == W * H * 3: ecrit.stdin.write(b)
    ecrit.stdin.close(); assert ecrit.wait() == 0
    Q = T2 - T1; g = lambda t: t if t >= T2 - 1e-6 else t - T1 if t >= T1 - 1e-6 else t + Q   # ancien temps → nouveau temps
    with wave.open(voix) as v: par = v.getparams(); s = np.frombuffer(v.readframes(par.nframes), np.int16).reshape(-1, par.nchannels)
    k = lambda t: int(round(t * par.framerate)); n = np.concatenate([s[k(T1):k(T2)], s[:k(T1)], s[k(T2):]]); assert len(n) == len(s)
    with wave.open(tmp + '/v.wav', 'w') as v: v.setparams(par); v.writeframes(n.tobytes())
    json.dump(sorted([dict(c, s=round(g(c['s']), 3), e=round(g(c['e'] - 1e-3), 3)) for c in json.load(open(caps))], key=lambda c: c['s']), open(tmp + '/c.json', 'w'), ensure_ascii=False)
    ass = FS.assembler
    def assembler(*a, hauteurs=(), **kw):   # a[5] = bruitages : ils suivent leur image ; ceux de la 1re demi-seconde sont remplacés par l'ouverture
        a = list(a); a[5] = ouverture + [[g(b[0]), *b[1:]] for b in a[5] if not T1 - 1e-6 <= b[0] < T1 + .5]
        for b in sorted(a[5], key=lambda b: b[0]):
            if b[0] < T2: print('bruit', [round(x, 2) if isinstance(x, float) else x for x in b])
        return ass(*a, hauteurs=[h for h in hauteurs if h[0] >= T2 - .02], miroir=False, **kw)
    FS.assembler = assembler; sys.argv = ['5_final.py', tmp + '/m.mp4', tmp + '/v.wav', tmp + '/c.json', sortie]; print(ex, 'question', round(Q, 2), 's, réplique', round(T1, 2), 's')
    runpy.run_path(str(dos / '5_final.py'), run_name='__main__')


if __name__ == '__main__': main(*sys.argv[1:6])
