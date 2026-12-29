"""Assemblage final d'un Short fait à la main (9:16) : images montées + voix + musique + bruitages + sous-titres + choix A/B.

    import final_short as FS
    FS.assembler(src, voix, captions, sortie, D, bruits=[[t, 'pop', .8], …], ambiances=[[t0, t1, 'interieur', .3]],
                 musiques=[{'type': 'marimba', 'debut': 0, 'fin': 12, 'volume': .5}, …], choix=[(t0, t1, 'A', 'Rester', FS.ROUGE), …], jaune='jamais|zéro')

Voix devant, musique baissée sous la voix, −14 LUFS, qualité YouTube (≈ 8 Mb/s, < 100 Mo pour la branche shorts), sans métadonnées.
La 1re image a déjà son chiffre en place : au rendu il grossit pendant 6 images, on joue donc les images 11 → 6 puis 6 → 11.
"""
import json, math, os, re, subprocess, tempfile
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import son_toi as ST

SR = ST.SR; W, H = 1080, 1920; ROUGE, BLEU, ENCRE = '#ff4f6a', '#3f8cff', '#2b2470'
FT = lambda n: ImageFont.truetype(str(Path(__file__).resolve().parents[2] / 'assets/fonts/Fredoka-Bold.ttf'), n)


def mixer(voix, D, bruits, ambiances, musiques, bpm=100):
    """Voix + musique (qui s'efface sous la voix) + bruitages → signal stéréo."""
    fx = ST.mixer({'duree': D, 'bpm': bpm, 'reverb': .1, 'bruits': [[x if isinstance(x, str) else float(x) for x in b] for b in sorted(bruits, key=lambda b: b[0])], 'ambiances': ambiances})
    mus = ST.mixer({'duree': D, 'bpm': bpm, 'reverb': .15, 'musiques': musiques}); n = int(D * SR); fx, mus = fx[:n], mus[:n]
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', voix, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    v = np.frombuffer(raw, np.float32).astype(float); v = np.pad(v, (0, max(0, n - len(v))))[:n]; v /= np.abs(v).max() + 1e-9
    pas = SR // 50; e = np.sqrt(np.maximum(ST.moyenne(v ** 2, pas), 0)); a = np.clip(ST.moyenne((e > .02).astype(float), SR // 4) * 1.5, 0, 1)   # voix présente (lissée)
    s = v[:, None] * .95 + mus * (.24 - .12 * a)[:, None] + fx * (.62 - .2 * a)[:, None]
    return s / (np.abs(s).max() + 1e-9) * .89


def sous_titre(im, txt, dt, jaune, y0=1500):
    d = ImageDraw.Draw(im); n = 96; f = FT(n); lignes, cur = [], []
    while n > 84 and 900 < d.textlength(txt, font=f): n -= 4; f = FT(n)   # un peu plus petit plutôt qu'un mot seul sur sa ligne
    if d.textlength(txt, font=f) > 900: n = 96; f = FT(n)
    for m in re.split(r'[ \n]+', txt.strip(' \n')):   # l'espace insécable de « argent ? » ne coupe pas la ligne
        if cur and d.textlength(' '.join(cur + [m]), font=f) > 900: lignes.append(cur); cur = []
        cur.append(m)
    lignes.append(cur)
    while max(d.textlength(' '.join(l), font=f) for l in lignes) > 960: n -= 4; f = FT(n)
    k = 1 + .10 * max(0, 1 - dt / .12); f = FT(int(n * k)); y = y0 - 56 * (len(lignes) - 1)
    for l in lignes:
        x = 540 - d.textlength(' '.join(l), font=f) / 2
        for m in l:
            c = '#ffdc28' if jaune.match(m) else '#ffffff'
            for dy, col, s in ((7, ENCRE, 17), (0, ENCRE, 14), (0, c, 0)): d.text((x, y + dy), m, font=f, fill=col, stroke_width=s, stroke_fill=ENCRE, anchor='lm')
            x += d.textlength(m + ' ', font=f)
        y += 118


def cartouches(im, t, choix, ys=(1325, 1455)):
    d = ImageDraw.Draw(im)
    vus = [c for c in choix if c[0] <= t < c[1]]
    for (t0, t1, lettre, txt, col), y in zip(vus, ys[len(ys) - len(vus):]):   # A seul : en bas (sous le visage) ; il monte quand B arrive
        k = max(.4, min(1, (t - t0) / .16)); k = k + .12 * math.sin(math.pi * k); ww, h = 880 * k, 122 * k; x0, y0 = 540 - ww / 2, y - h / 2
        d.rounded_rectangle([x0, y0 + 9, x0 + ww, y0 + h + 9], h / 2, fill=ENCRE); d.rounded_rectangle([x0, y0, x0 + ww, y0 + h], h / 2, fill=col, outline=ENCRE, width=8)
        r = h / 2 - 14; cx, cy = x0 + h / 2 + 4, y0 + h / 2; d.ellipse([cx - r, cy - r, cx + r, cy + r], fill='#ffffff'); d.text((cx, cy), lettre, font=FT(int(72 * k)), fill=col, anchor='mm'); gx = cx + r + 30; f = FT(int(66 * k)); f = FT(int(66 * k * min(1, (x0 + ww - 48 * k - gx) / d.textlength(txt, font=f)))); d.text((gx, cy), txt, font=f, fill='#ffffff', anchor='lm')   # un texte long rétrécit au lieu de dépasser


def pendule(im, t, heures, y=235):
    """L'heure en haut de l'image, toujours visible : heures = [(t0, '23:12'), …] ; elle saute quand elle change, bat en rouge à 23:59."""
    p = [h for h in heures if h[0] <= t]
    if not p: return
    t0, h = p[-1]; dt = t - t0; k = 1 + (.30 * max(0, 1 - dt / .22) if len(p) > 1 else 0) + (.05 * max(0, math.sin(t * 2 * math.pi)) if h == '23:59' else 0); d = ImageDraw.Draw(im); w, e = 196 * k, 74 * k
    d.rounded_rectangle([540 - w, y - e + 9, 540 + w, y + e + 9], 40 * k, fill=ENCRE); d.rounded_rectangle([540 - w, y - e, 540 + w, y + e], 40 * k, fill='#1c1440', outline='#ffffff', width=8); d.text((540, y - 2), h, font=FT(int(118 * k)), fill='#ff3b4e', anchor='mm')


def assembler(src, voix, captions, sortie, D, bruits, ambiances, musiques, choix=(), jaune='', bpm=100, fps=24, hauteurs=(), y_choix=(1325, 1455), heures=()):
    """hauteurs = [(t0, t1, y)] : sous-titres placés ailleurs pendant ces plans (jamais sur un visage : souvent entre le chiffre et la tête) ; y = 0 : pas de sous-titre."""
    tmp = tempfile.mkdtemp(); ST.ecrire(mixer(voix, D, bruits, ambiances, musiques, bpm), tmp + '/s.wav'); caps = json.load(open(captions))
    for c, d in zip(caps, caps[1:]):    # un « ouvrant en fin de légende appartient à la suivante
        if c['w'].rstrip().endswith('«'): c['w'] = c['w'].rstrip()[:-1].rstrip(); d['w'] = '« ' + d['w']
    J = re.compile(rf"^(\d+|{jaune})[!?.…,:»\s]*$" if jaune else r'^\d+$', re.I); vote = (choix[0][0], choix[0][1]) if choix else (1e9, 1e9)
    i = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-'], stdout=subprocess.PIPE)
    o = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-', '-i', tmp + '/s.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000,alimiter=limit=.80:attack=2:release=60:level=disabled:latency=1', '-ar', '48000', '-c:a', 'aac', '-b:a', '320k', '-aac_pns', '0', '-aac_tns', '0',   # limiteur + ces réglages : sans eux l'AAC ajoute des pointes au-dessus de 0 dB
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-maxrate', '8M', '-bufsize', '16M', '-pix_fmt', 'yuv420p', '-map_metadata', '-1', '-movflags', '+faststart', '-shortest', sortie], stdin=subprocess.PIPE)
    lire = lambda: i.stdout.read(W * H * 3); tete = [lire() for _ in range(12)]; tete = tete[:5:-1] + tete[6:]; n = 0
    while True:
        b = tete.pop(0) if tete else lire()
        if len(b) < W * H * 3: break
        t = (n + .5) / fps; im = Image.frombytes('RGB', (W, H), b); c = [c for c in caps if c['s'] - .02 <= t < c['e'] + .10]
        if c:
            y = next((y for a, b, y in hauteurs if a - 1e-6 <= t < b), 1605 if vote[0] - .05 <= t < vote[1] else 1500); nb = sum(k[0] <= t < k[1] for k in choix); haut = min(y_choix[len(y_choix) - nb:], default=9e9)
            if not y: pendule(im, t, heures); cartouches(im, t, choix, y_choix); o.stdin.write(im.tobytes()); n += 1; continue   # hauteur 0 : pas de sous-titre (la bulle à l'image dit déjà la phrase)
            if nb and abs(y - haut) < 125 or nb and haut < y < max(y_choix) + 125: y = haut - 140   # jamais derrière un bouton de vote
            sous_titre(im, c[-1]['w'], t - c[-1]['s'], J, y)
        pendule(im, t, heures); cartouches(im, t, choix, y_choix); o.stdin.write(im.tobytes()); n += 1
    o.stdin.close(); assert o.wait() == 0; print(n, 'images', round(n / fps, 2), 's', os.path.getsize(sortie) // 1000, 'ko')
