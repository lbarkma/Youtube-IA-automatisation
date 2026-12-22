"""Assemblage final : images montées (NAME.mp4 du workflow) + voix + musique + bruitages + sous-titres + choix A/B.

  python 5_final.py <montage.mp4> <voix.m4a|-> <captions.json|-> <sortie.mp4>      (tout est calé sur temps.py)
Son : voix devant, musique baissée sous la voix, −14 LUFS. TikTok : < 25 Mo, sans métadonnées.
"""
import json, math, os, re, subprocess, sys, tempfile
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI), str(ICI.parents[1])]
import son_toi as ST
from temps import D, DEB, E, F, FIN, L, T, w
SR = ST.SR; R = DEB

def sonnerie(d):
    """Sonnerie d'appel vidéo générique : quatre notes claires qui se répètent."""
    b = np.zeros((int((d + 1) * SR), 2))
    for k in range(int(d / .62)):
        for j, m in enumerate((76, 81, 83, 88)): ST._place(b, ST.note_marimba(m, .8, .5), k * .62 + j * .11, .8)
    return b
def son():
    k1, kd, k2 = w(18, 'Cent'), w(18, 'Dix'), w(18, 'UN'); c1, c2 = w(14, 'Cent'), w(14, 'CINQ')
    un4, un7, unm = w(4, 'deux'), w(7, 'un'), w(7, 'un', 1)
    P = [[.02, 'pop', .8], [.05, 'cloche', .22, 2.0]] + [[R[n] - .1, 'whoosh', .28] for n in ('a1', 'a2', 'a3', 'k1', 'g1', 'm1', 'm7', 'm10', 'g12', 'm14b', 'g14', 'g13')]
    P += [[R['a3'] + .03, 'pop', .4], [T[1] + .05, 'pop', .6], [T[3] + .55, 'tic', 1.0], [T[3] + .58, 'pop', .35], [R['k5'] + .5, 'pas_suite', .3, .8], [R['g4'] + .02, 'pop', .8], [R['g9'] + .1, 'pas_suite', .3, 1.2], [un7, 'cloche', .30, 2.0], [un7, 'pop', .7]]
    P += [[t, 'tic', .55] for t in np.arange(R['g3'] + .1, un4, .09)] + [[unm, 'cloche', .4, 3.0], [unm - .05, 'tenue', .5, 3.0]]
    P += [[R['m1'], 'pas_suite', .7, FIN['m1'] - R['m1']], [R['m3'], 'pop', .4], [w(12, 'TOI'), 'cloche', .22, 2.5]]
    P += [[w(14, 'Dix'), 'piece', .5], [c1, 'piece', .6], [c2 + .05, 'piece', .7], [c2 + .1, 'ouah', .5, 1.3], [c2 + .15, 'applaudissements', .25, 1.4]] + [[t, 'tic', .5] for t in np.arange(c1 - .2, c2 + .35, .055)]
    P += [[R['ph4'] + .05, 'bip_rec', .7], [R['ph5'], 'pop', .5], [R['ph4'] + .1, 'tenue', .4, 3.0]] + [[t, 'tic', .8] for t in np.arange(R['ph5'] + .4, T[17], .5)] + [[R['m14b'] + .05, 'pas_suite', .4, .6]]
    P += [[w(18, 'Mamie') + .1, 'chute', .3, .7], [w(18, 'cinq'), 'piece', .7], [k1, 'pop', .6], [kd, 'pop', .6], [k2, 'cloche', .5, 3.0], [w(19, 'A'), 'pop', .8], [w(19, 'B'), 'pop', .8], [w(20, 'combien'), 'pop', .6]]
    cues = {'duree': D, 'bpm': 100, 'reverb': .1, 'bruits': [[float(x) if not isinstance(x, str) else x for x in b] for b in P],
            'ambiances': [[0, T[1], 'aube', .1], [T[1], T[4], 'interieur', .3], [T[4], R['m1'], 'gare', .22], [R['m1'], D, 'aube', .28]]}
    fx = ST.mixer(cues); s = sonnerie(R['ph2'] - R['g9b'] - .35); s = s[:int((unm - R['g9b'] - .1) * SR)]; f = int(.1 * SR); s[-f:] *= np.linspace(1, 0, f)[:, None]; ST._place(fx, s, R['g9b'] + .05, .35)
    mus = ST.mixer({'duree': D, 'bpm': 100, 'reverb': .15, 'musiques': [{'type': 'marimba', 'debut': 0, 'fin': unm, 'volume': .5}, {'type': 'marimba_mineur', 'debut': unm, 'fin': T[11] + .3, 'volume': .5},
        {'type': 'marimba', 'debut': T[11] + .3, 'fin': R['ph4'], 'volume': .5}, {'type': 'marimba_mineur', 'debut': R['ph4'], 'fin': T[20], 'volume': .55}, {'type': 'marimba', 'debut': T[20], 'fin': D, 'volume': .5}]})
    return fx, mus
def mixer_voix(voix, tmp):
    fx, mus = son(); n = int(D * SR); fx, mus = fx[:n], mus[:n]
    if voix == '-': return fx * .8 + mus * .35
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', voix, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    v = np.frombuffer(raw, np.float32).astype(float); v = np.pad(v, (0, max(0, n - len(v))))[:n]; v /= np.abs(v).max() + 1e-9
    pas = SR // 50; e = np.sqrt(np.convolve(v ** 2, np.ones(pas) / pas, 'same')); a = np.convolve((e > .02).astype(float), np.ones(SR // 4) / (SR // 4), 'same')   # voix présente (lissée)
    return v[:, None] * .95 + mus * (.24 - .12 * np.clip(a * 1.5, 0, 1))[:, None] + fx * (.62 - .2 * np.clip(a * 1.5, 0, 1))[:, None]

FT = lambda n: ImageFont.truetype(str(ICI.parents[3] / 'assets/fonts/Fredoka-Bold.ttf'), n)
JAUNE = re.compile(r"^(\d+|un|deux|dix|cent|cents|cinq|mille|jamais|toi|demain|promis|fois)[!?.…,:»]*$", re.I)
def sous_titre(im, txt, dt, y0=1500):
    d = ImageDraw.Draw(im); mots = txt.split(); n = 96; f = FT(n)
    lignes, cur = [], []
    for m in mots:
        if cur and d.textlength(' '.join(cur + [m]), font=f) > 900: lignes.append(cur); cur = []
        cur.append(m)
    lignes.append(cur)
    while max(d.textlength(' '.join(l), font=f) for l in lignes) > 960: n -= 4; f = FT(n)
    k = 1 + .10 * max(0, 1 - dt / .12); f = FT(int(n * k)); y = y0 - 56 * (len(lignes) - 1)
    for l in lignes:
        x = 540 - d.textlength(' '.join(l), font=f) / 2
        for m in l:
            c = '#ffdc28' if JAUNE.match(m) else '#ffffff'
            d.text((x, y + 7), m, font=f, fill='#2b2470', stroke_width=17, stroke_fill='#2b2470', anchor='lm'); d.text((x, y), m, font=f, fill=c, stroke_width=14, stroke_fill='#2b2470', anchor='lm'); d.text((x, y), m, font=f, fill=c, anchor='lm'); x += d.textlength(m + ' ', font=f)
        y += 118
def choix(im, t):
    d = ImageDraw.Draw(im); tA, tB = w(19, 'A') - .05, w(19, 'B') - .05
    for t0, lettre, txt, col, y in ((tA, 'A', 'Rester avec Mamie', '#ff4f6a', 1325), (tB, 'B', 'Partir avec Léa', '#3f8cff', 1455)):
        if not t0 <= t < T[20]: continue
        k = max(.4, min(1, (t - t0) / .16)); k = k + .12 * math.sin(math.pi * k); ww, h = 840 * k, 122 * k; x0, y0 = 540 - ww / 2, y - h / 2
        d.rounded_rectangle([x0, y0 + 9, x0 + ww, y0 + h + 9], h / 2, fill='#2b2470'); d.rounded_rectangle([x0, y0, x0 + ww, y0 + h], h / 2, fill=col, outline='#2b2470', width=8)
        r = h / 2 - 14; cx, cy = x0 + h / 2 + 4, y0 + h / 2; d.ellipse([cx - r, cy - r, cx + r, cy + r], fill='#ffffff'); d.text((cx, cy), lettre, font=FT(int(72 * k)), fill=col, anchor='mm'); d.text((cx + r + 30, cy), txt, font=FT(int(66 * k)), fill='#ffffff', anchor='lm')
def main(src, voix, caps, sortie):
    tmp = tempfile.mkdtemp(); W, H = 1080, 1920
    a = mixer_voix(voix, tmp); a = a / (np.abs(a).max() + 1e-9) * .89; ST.ecrire(a, tmp + '/s.wav')
    caps = json.load(open(caps)) if caps != '-' else []
    i = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-'], stdout=subprocess.PIPE)
    o = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-i', tmp + '/s.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=9', '-ar', '48000', '-c:a', 'aac', '-b:a', '160k', '-c:v', 'libx264', '-preset', 'medium', '-crf', '21', '-maxrate', '2250k', '-bufsize', '4500k', '-pix_fmt', 'yuv420p', '-map_metadata', '-1', '-movflags', '+faststart', '-shortest', sortie], stdin=subprocess.PIPE)
    n, garde = 0, None; tete = [i.stdout.read(W * H * 3) for _ in range(12)]
    tete = tete[:5:-1] + tete[6:]   # 1re image de la vidéo = chiffre déjà en place (au rendu il grossit pendant 6 images) : on joue 11 → 6 puis 6 → 11
    while True:
        b, garde = garde or (tete.pop(0) if tete else i.stdout.read(W * H * 3)), None
        if len(b) < W * H * 3: break
        t = (n + .5) / 24
        if n + 1 == F(DEB['m17']): b = garde = i.stdout.read(W * H * 3)   # 1re image du dernier plan : le chiffre y est encore à 500 → on montre deux fois la suivante
        im = Image.frombytes('RGB', (W, H), b)
        c = [c for c in caps if c['s'] - .02 <= t < c['e'] + .10]
        if c and not (c[-1]['w'].rstrip('. ') in ('deux', 'Cent', 'Dix', 'UN') and any(DEB[p] <= t < FIN[p] for p in ('g4', 'm15'))): sous_titre(im, c[-1]['w'], t - c[-1]['s'], 1580 if w(19, 'A') - .1 <= t < T[20] else 1500)
        choix(im, t); o.stdin.write(im.tobytes()); n += 1
    o.stdin.close(); o.wait(); print(n, 'images', round(n / 24, 2), 's', os.path.getsize(sortie) // 1000, 'ko')
if __name__ == '__main__': main(*sys.argv[1:5])
