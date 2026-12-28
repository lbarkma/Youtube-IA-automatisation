"""Son des scènes Blender façon TOI (21/12) : musique, ambiance et bruitages SYNTHÉTISÉS (aucun droit, aucun crédit).

Relevé TOI : il y a toujours du son. La musique suit la scène (ici, le piano qu'on VOIT jouer), une ambiance donne le lieu
(foule d'une gare), et chaque action a son bruit (applaudissements, pièce qui tombe, bip du téléphone, pas, passage de plan).

    python son_toi.py cues.json sortie.wav
    cues.json = {"duree": 15, "bpm": 104,
                 "musique": {"type": "piano_joyeux", "debut": 0, "fin": 10.6, "volume": 0.8},   # fin = accord final
                 "ambiance": {"type": "gare", "volume": 0.35},
                 "bruits": [[2.1, "applaudissements", 0.7, 3.0], [6.4, "piece", 0.8], [3.2, "bip_rec", 0.6], [0.0, "pas", 0.4, 2.0],
                            [4.8, "whoosh", 0.3]]}
    (chaque bruit : [instant s, nom, volume, durée s facultative])

Tout est en numpy, mixé en stéréo 48 kHz avec une petite réverbération de hall (salle de gare), puis normalisé à -1 dBFS.
"""
import json
import sys
import wave

import numpy as np

SR = 48000
RNG = np.random.default_rng(11)


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def _t(d):
    return np.arange(int(d * SR)) / SR


def _place(buf, sig, t0, vol=1.0, pan=0.0):
    """Ajoute sig (mono ou stéréo) dans buf (stéréo) à t0, panoramique pan ∈ [-1, 1]."""
    i0 = int(t0 * SR)
    if i0 >= len(buf) or len(sig) == 0:
        return
    if i0 < 0:
        sig = sig[-i0:]; i0 = 0
    k = min(len(buf) - i0, len(sig))
    if sig.ndim == 1:
        g = np.array([np.sqrt(0.5 * (1 - pan)), np.sqrt(0.5 * (1 + pan))])
        buf[i0:i0 + k] += vol * sig[:k, None] * g[None, :]
    else:
        buf[i0:i0 + k] += vol * sig[:k]


def moyenne(x, n):
    """Moyenne glissante sur n points (même résultat que np.convolve(x, ones(n)/n, 'same'), en temps constant par point)."""
    c = np.concatenate([[0.0], np.cumsum(x, dtype=float)]); k = np.arange(len(x)) + (n - 1) // 2 + 1
    return (c[np.minimum(k, len(x))] - c[np.clip(k - n, 0, len(x))]) / n


def _bande(x, f1, f2):
    """Filtre passe-bande par FFT (bruits)."""
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X[(f < f1) | (f > f2)] = 0
    y = np.fft.irfft(X, len(x))
    e = min(len(y) // 4, int(0.003 * SR))   # bords adoucis : un bruit court filtré par FFT ne doit jamais claquer
    if e > 1:
        r = np.linspace(0, 1, e); y[:e] *= r; y[-e:] *= r[::-1]
    return y


# ------------------------------------------------------------------ piano
def note_piano(m, vel=0.6, duree=2.5):
    """Note de piano : 2 cordes légèrement désaccordées, harmoniques un peu inharmoniques, attaque de marteau."""
    t = _t(duree); f = hz(m); B = 0.0004
    sig = np.zeros_like(t)
    for h in range(1, 9):
        fh = f * h * np.sqrt(1 + B * h * h)
        if fh > 16000:
            break
        a = (1.0 / h ** 1.1) * (0.55 + 0.45 * vel)
        dec = 1.2 + h * 0.55 + f / 900
        for det in (-0.6, 0.6):
            sig += a * 0.5 * np.sin(2 * np.pi * (fh + det * h * 0.15) * t + RNG.random() * 6.28) * np.exp(-t * dec)
    marteau = _bande(RNG.standard_normal(len(t)) * np.exp(-t * 180), 80, 2500) * 0.12 * vel   # coup de marteau feutré (pas un clic)
    sig = (sig + marteau) * np.minimum(1, t / 0.003)
    sig[-int(0.05 * SR):] *= np.linspace(1, 0, int(0.05 * SR))
    return sig * vel


def piano_joyeux(duree, bpm=104):
    """Petit air de piano joyeux (do majeur, main gauche « oum-pa », main droite syncopée) : un piano de gare qu'on joue."""
    buf = np.zeros((int((duree + 3) * SR), 2))
    b = 60.0 / bpm
    grille = [[48, 52, 55], [45, 48, 52], [41, 45, 48], [43, 47, 50]]   # C Am F G
    air = [[76, 0, 1], [79, 1, 0.5], [76, 1.5, 0.5], [74, 2, 1], [72, 3, 1],       # mi sol mi ré do
           [74, 4, 0.5], [76, 4.5, 0.5], [77, 5, 1], [76, 6, 0.5], [74, 6.5, 1.5],
           [72, 8, 1], [76, 9, 0.5], [79, 9.5, 0.5], [81, 10, 1], [79, 11, 1],
           [77, 12, 0.5], [76, 12.5, 0.5], [74, 13, 0.5], [71, 13.5, 0.5], [72, 14, 2]]
    t, mesure = 0.0, 0
    while t < duree + 1:
        ch = grille[mesure % 4]
        for k in range(4):   # oum-pa : basse sur 1 et 3, accord sur 2 et 4
            tk = t + k * b
            if k % 2 == 0:
                _place(buf, note_piano(ch[0] - 12 + (7 if k == 2 else 0), 0.55, 1.6), tk, 0.55, -0.3)
            else:
                for m in ch:
                    _place(buf, note_piano(m + 12, 0.35, 0.9), tk, 0.32, -0.1)
        t += 4 * b; mesure += 1
    nb = int(duree / (16 * b)) + 1
    for r in range(nb):
        for m, pos, lg in air:
            tk = r * 16 * b + pos * b
            if tk < duree + 1:
                _place(buf, note_piano(m, 0.7, max(0.8, lg * b * 2.2)), tk, 0.5, 0.25)
                if pos % 2 == 0:   # octave de renfort sur les temps forts (jeu de gare, un peu exubérant)
                    _place(buf, note_piano(m - 12, 0.45, 0.8), tk, 0.22, 0.2)
    return buf[:int(duree * SR)]


def note_marimba(m, vel=0.6, duree=1.2):
    """Lame de marimba : fondamentale + harmonique 4 (accord des lames) qui s'éteint vite, attaque de mailloche douce."""
    t = _t(duree); f = hz(m)
    s = np.sin(2 * np.pi * f * t) * np.exp(-t * (3.2 + f / 700)) + 0.35 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t * 14)
    s += 0.12 * np.sin(2 * np.pi * f * 9.2 * t) * np.exp(-t * 40)
    return s * np.minimum(1, t / 0.002) * vel


def marimba_leger(duree, bpm=96, mineur=False):
    """Fond léger majeur au marimba (validé par Bryan pour les longues, 14/12) : arpèges doux sur I-vi-IV-V, basse ronde,
    petite mélodie qui revient toutes les 4 mesures. mineur=True : même chose en la mineur (tension, tempête)."""
    buf = np.zeros((int((duree + 2) * SR), 2)); b = 60.0 / bpm
    grille = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [52, 55, 59]] if mineur else [[48, 52, 55], [45, 48, 52], [41, 45, 48], [43, 47, 50]]
    air = [[0, 4], [1.5, 2], [2, 0], [3, 2], [4, 4], [5.5, 5], [6, 4], [7, 2], [8, 0], [9.5, 2], [10, 4], [11, 7], [12, 5], [14, 4]]
    t, mes = 0.0, 0
    while t < duree + 1:
        ch = grille[mes % 4]
        _place(buf, note_marimba(ch[0] - 12, 0.7, 1.6), t, 0.5, -0.2)
        _place(buf, note_marimba(ch[0] - 12 + 7, 0.5, 1.2), t + 2 * b, 0.4, -0.2)
        for k, m in enumerate([ch[0], ch[1], ch[2], ch[1] + 12, ch[2], ch[1], ch[2] + 12, ch[1]]):   # arpège en croches
            _place(buf, note_marimba(m + 12, 0.45, 0.9), t + k * b / 2, 0.3, 0.15 * (1 if k % 2 else -1))
        t += 4 * b; mes += 1
    gamme = [72, 74, 76, 77, 79, 81, 83, 84] if not mineur else [69, 71, 72, 74, 76, 77, 79, 81]
    for r in range(int(duree / (16 * b)) + 1):
        for pos, deg in air:
            tk = r * 16 * b + pos * b
            if tk < duree:
                _place(buf, note_marimba(gamme[deg], 0.6, 1.0), tk, 0.33, 0.25)
    return buf[:int(duree * SR)]


def berceuse(duree, bpm=66):
    """Moment tendre : piano doux en do majeur (arpège lent, trois notes de mélodie par mesure, marimba très léger dessus)."""
    buf = np.zeros((int((duree + 4) * SR), 2)); b = 60.0 / bpm; grille = [[48, 55, 64], [45, 52, 60], [41, 48, 57], [43, 50, 59]]
    air = [[0, 76], [2, 79], [3, 77], [4, 76], [6, 72], [8, 69], [10, 72], [11, 74], [12, 74], [14, 71]]; t, mes = 0.0, 0
    while t < duree + 1:
        c = grille[mes % 4]
        for k, m in enumerate([c[0], c[1], c[2], c[1] + 12]): _place(buf, note_piano(m, .4, 3.2), t + k * b, .42, -.15)
        t += 4 * b; mes += 1
    for r in range(int(duree / (16 * b)) + 1):
        for pos, m in air:
            tk = (r * 16 + pos) * b
            if tk < duree: _place(buf, note_piano(m, .5, 3.0), tk, .42, .2); _place(buf, note_marimba(m, .4, 1.4), tk, .16, .3)
    return buf[:int(duree * SR)] * 1.6


# ------------------------------------------------------------------ ambiance
def ambiance(nom, duree):
    """Ambiances de lieu (21/12) : 'nuit' (rue la nuit : grillons, vent doux, chien au loin), 'aube' (oiseaux, ville qui
    s'éveille), 'interieur' (pièce calme : frigo qui ronronne, horloge), 'pluie' (derrière une porte), 'gare'."""
    if nom == 'gare':
        return ambiance_gare(duree)
    if nom == 'pluie':   # 28/12 pluie derrière une porte : souffle régulier, sourd, et des gouttes sur l'auvent
        n = int(duree * SR); buf = np.zeros((n, 2)); resp = 0.88 + 0.12 * np.sin(2 * np.pi * 0.11 * _t(duree))
        for c in range(2):
            w = _bande(RNG.standard_normal(n), 350, 5200); w /= np.abs(w).max() + 1e-9; g = _bande(RNG.standard_normal(n), 90, 420); g /= np.abs(g).max() + 1e-9; buf[:, c] += (w * 0.20 + g * 0.14) * resp[:n]
        for _ in range(int(duree * 16)):
            d = 0.012 + RNG.random() * 0.02; tt = _t(d); f = 700 + RNG.random() * 1900; _place(buf, np.sin(2 * np.pi * f * tt) * np.exp(-tt / d * 4), RNG.random() * max(0.05, duree - 0.1), 0.05 + 0.06 * RNG.random(), RNG.uniform(-0.8, 0.8))
        return buf
    n = int(duree * SR); buf = np.zeros((n, 2)); t = _t(duree)
    for c in range(2):   # fond : bruit rose très doux (air, ville lointaine)
        w = np.cumsum(RNG.standard_normal(n)); w -= moyenne(w, 6000)
        w = _bande(w, 60, 900 if nom != 'interieur' else 300); w /= np.abs(w).max() + 1e-9
        buf[:, c] += w * (0.25 if nom == 'nuit' else 0.18 if nom == 'aube' else 0.08)
    if nom == 'nuit':
        for _ in range(int(duree * 3)):   # grillons : trilles aigus courts
            t0 = RNG.random() * duree; tt = _t(0.18); f = 4200 + RNG.random() * 600
            g = np.sin(2 * np.pi * f * tt) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 38 * tt))) * np.sin(np.pi * tt / 0.18)
            _place(buf, g, t0, 0.05, RNG.uniform(-0.9, 0.9))
    if nom == 'aube':
        for _ in range(int(duree * 1.2)):   # oiseaux : glissandos rapides
            t0 = RNG.random() * duree; d = 0.08 + RNG.random() * 0.12; tt = _t(d); f0 = 2600 + RNG.random() * 1800
            g = np.sin(2 * np.pi * (f0 * tt + (RNG.random() - 0.3) * 9000 * tt ** 2)) * np.sin(np.pi * tt / d) ** 2
            for k in range(RNG.integers(1, 4)):
                _place(buf, g, t0 + k * (d + 0.04), 0.07, RNG.uniform(-0.9, 0.9))
    if nom == 'interieur':
        hum = np.sin(2 * np.pi * 50 * t) * 0.05 + np.sin(2 * np.pi * 100 * t) * 0.03
        buf += hum[:, None]
        for k in range(int(duree)):   # horloge de la cuisine
            _place(buf, bruit('tic'), k + 0.0, 0.08, -0.5)
    return buf


def ambiance_gare(duree):
    """Foule d'un grand hall : brouhaha (bruit rose filtré qui respire), éclats de voix lointains, pas, carillon d'annonce."""
    n = int(duree * SR)
    buf = np.zeros((n, 2))
    for c in range(2):
        w = RNG.standard_normal(n)
        rose = np.cumsum(w); rose -= moyenne(rose, 4000)
        rose = _bande(rose, 180, 2600); rose /= np.abs(rose).max() + 1e-9
        resp = 0.75 + 0.25 * np.sin(2 * np.pi * (0.13 + 0.05 * c) * _t(duree) + c)
        buf[:, c] += rose * resp * 0.5
    for _ in range(int(duree * 2.2)):   # voix lointaines : petites syllabes formantiques
        t0 = RNG.random() * duree; d = 0.15 + RNG.random() * 0.35; t = _t(d)
        f0 = 110 + RNG.random() * 160
        v = sum(np.sin(2 * np.pi * f0 * h * t) / h for h in range(1, 7)) * np.sin(np.pi * t / d) ** 2
        v = _bande(v, 300 + RNG.random() * 300, 1800 + RNG.random() * 800)
        _place(buf, v / (np.abs(v).max() + 1e-9), t0, 0.12, RNG.uniform(-0.8, 0.8))
    for k in range(int(duree * 1.6)):   # talons et semelles sur le carrelage, loin
        t0 = RNG.random() * duree
        _place(buf, bruit('pas', 0.3), t0, 0.18, RNG.uniform(-0.9, 0.9))
    return buf


# ------------------------------------------------------------------ bruitages
def bruit(nom, duree=None):
    if nom == 'clap':
        t = _t(0.06); x = RNG.standard_normal(len(t)) * np.exp(-t * 90)
        return _bande(x, 700 + RNG.random() * 500, 4500)
    if nom == 'applaudissements':
        d = duree or 2.5; out = np.zeros(int((d + 0.2) * SR))
        for _ in range(int(d * 26)):   # ~26 claps/s : un petit groupe de spectateurs, qui monte puis retombe
            t0 = RNG.random() * d
            if RNG.random() < np.sin(np.pi * min(1, t0 / d)) ** 0.5:
                c = bruit('clap'); i = int(t0 * SR); out[i:i + len(c)] += c * (0.5 + RNG.random() * 0.5)
        return out / (np.abs(out).max() + 1e-9)
    if nom == 'piece':   # pièce qui tombe dans un bocal : tintement métallique inharmonique + petits rebonds
        out = np.zeros(int(1.2 * SR))
        for j, (t0, a) in enumerate([(0, 1), (0.16, 0.55), (0.27, 0.35), (0.34, 0.2), (0.39, 0.12)]):
            t = _t(0.6); s = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * (6 + i * 3)) for i, f in enumerate([2350, 3920, 5480, 6910]))
            i0 = int(t0 * SR); out[i0:i0 + len(t)] += a * s * np.minimum(1, t / 0.001)
        return out / (np.abs(out).max() + 1e-9)
    if nom == 'tonalite':   # « ça sonne » dans l'oreille : la note continue du téléphone français (440 Hz)
        t = _t(duree or 1.2); return (np.sin(2 * np.pi * 440 * t) + .12 * np.sin(2 * np.pi * 880 * t)) * np.clip(np.minimum(t / .02, (t[-1] - t) / .03), 0, 1) * .7
    if nom == 'sonnerie':   # sonnerie d'appel générique : quatre notes claires qui se répètent
        n = int((duree or 1.2) * SR); b = np.zeros(n + 2 * SR)
        for k in range(int(n / SR / .62) + 1):
            for j, m in enumerate((76, 81, 83, 88)):
                x = np.asarray(note_marimba(m, .8, .5), float); x = x.mean(1) if x.ndim > 1 else x; i0 = int((k * .62 + j * .11) * SR)
                if i0 < n: b[i0:i0 + len(x)] += x[:len(b) - i0]
        b = b[:n]; f = min(n // 4, int(.08 * SR)); b[-f:] *= np.linspace(1, 0, f); return b / (np.abs(b).max() + 1e-9)
    if nom == 'vibreur':   # téléphone qui vibre sur la table : bourdonnement grave haché
        t = _t(duree or .5); return np.sign(np.sin(2 * np.pi * 155 * t)) * .25 * (.6 + .4 * np.sin(2 * np.pi * 27 * t)) + .5 * np.sin(2 * np.pi * 155 * t)
    if nom == 'bip_rec':   # début d'enregistrement du téléphone : deux bips doux
        t = _t(0.32); env = np.zeros_like(t)
        for a, b in ((0.0, 0.1), (0.16, 0.26)):   # deux bips avec attaque et relâche douces (pas de clic)
            env += np.clip(np.minimum((t - a) / 0.008, (b - t) / 0.015), 0, 1)
        return np.sin(2 * np.pi * 1320 * t) * env * 0.8
    if nom == 'pas':
        t = _t(duree or 0.3); x = RNG.standard_normal(len(t)) * np.exp(-t * 60)
        return _bande(x, 200, 3000) * 0.9 + np.sin(2 * np.pi * 90 * t) * np.exp(-t * 40) * 0.5
    if nom == 'pas_suite':
        d = duree or 2.0; out = np.zeros(int((d + 0.3) * SR))
        for k in range(int(d / 0.42)):
            s = bruit('pas'); i = int(k * 0.42 * SR); out[i:i + len(s)] += s * (0.7 + 0.3 * RNG.random())
        return out
    if nom == 'whoosh':   # passage de plan (léger, comme TOI)
        d = duree or 0.35; t = _t(d); x = RNG.standard_normal(len(t)) * np.sin(np.pi * t / d) ** 2
        return _bande(x, 400, 5000) * 0.7
    if nom == 'pop':
        t = _t(0.12); return np.sin(2 * np.pi * (900 - 5000 * t) * t) * np.exp(-t * 40)
    if nom == 'carillon':   # annonce de gare générique (3 notes montantes, pas un jingle existant)
        out = np.zeros(int(2.6 * SR))
        for j, m in enumerate([67, 71, 74]):
            t = _t(1.6); s = (np.sin(2 * np.pi * hz(m) * t) + 0.3 * np.sin(4 * np.pi * hz(m) * t)) * np.exp(-t * 2.2) * np.minimum(1, t / 0.004)
            i = int(j * 0.38 * SR); out[i:i + len(t)] += s
        return out * 0.6
    if nom == 'ouah':   # « ooh » de foule émerveillée : chœur de voyelles qui monte
        d = duree or 1.2; t = _t(d); out = np.zeros(len(t))
        for _ in range(10):
            f0 = 140 + RNG.random() * 140
            out += sum(np.sin(2 * np.pi * f0 * (1 + 0.08 * t / d) * h * t) / h ** 1.3 for h in range(1, 6))
        out = _bande(out * np.sin(np.pi * t / d) ** 1.5, 200, 1400)
        return out / (np.abs(out).max() + 1e-9)
    if nom == 'tic':   # trotteuse : petit clic de bois
        t = _t(0.03); return _bande(RNG.standard_normal(len(t)) * np.exp(-t * 400), 1500, 7000) * 0.8
    if nom == 'cloche':   # grosse cloche de la tour (minuit, 6 h) : partiels inharmoniques graves, longue tenue
        t = _t(duree or 3.5); f = 196
        out = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * dk) for r, a, dk in
                  [(0.5, 0.6, 0.6), (1, 1, 0.9), (1.19, 0.5, 1.2), (1.5, 0.4, 1.4), (2, 0.35, 1.8), (2.74, 0.2, 2.5)])
        return out * np.minimum(1, t / 0.004) / 2.2
    if nom == 'bascule':   # la gravité s'inverse : glissando montant « tchouiiiip » + souffle
        d = duree or 0.9; t = _t(d); f = 180 * (1 + 7 * (t / d) ** 2)
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d) ** 0.7
        return x * 0.7 + _bande(RNG.standard_normal(len(t)), 500, 5000) * np.sin(np.pi * t / d) ** 2 * 0.3
    if nom == 'eau':   # jet d'eau + éclaboussure dans la figure
        d = duree or 1.2; t = _t(d); x = _bande(RNG.standard_normal(len(t)), 900, 7000) * np.minimum(1, t / 0.05) * np.exp(-t * 1.5)
        sp = _bande(RNG.standard_normal(len(t)), 300, 5000) * np.exp(-np.maximum(0, t - d * 0.6) * 9) * (t > d * 0.6)
        return x * 0.6 + sp * 0.8
    if nom == 'chute':   # sifflet de chute (objet qui tombe) : glissando descendant
        d = duree or 0.8; t = _t(d); f = 2400 * (1 - 0.7 * t / d)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t / 0.05) * np.minimum(1, (d - t) / 0.05) * 0.5
    if nom == 'plop':   # glace qui s'écrase / objet mou qui atterrit
        t = _t(0.25); return (np.sin(2 * np.pi * (320 - 700 * t) * t) * np.exp(-t * 18) + _bande(RNG.standard_normal(len(t)), 200, 2500) * np.exp(-t * 30) * 0.5)
    if nom == 'boing':   # trampoline
        t = _t(0.7); return np.sin(2 * np.pi * (140 + 60 * np.sin(2 * np.pi * 9 * t)) * t) * np.exp(-t * 5)
    if nom == 'miaou':   # chat surpris (synthèse formantique, court)
        d = 0.5; t = _t(d); f0 = 520 + 260 * np.sin(np.pi * t / d)
        v = sum(np.sin(2 * np.pi * np.cumsum(f0 * h) / SR) / h for h in range(1, 7)) * np.sin(np.pi * t / d) ** 1.5
        return _bande(v, 400, 3600)
    if nom in ('ouaf', 'gemit'):   # petit chien : « ouaf ! ouaf ! » (attaque sèche, la hauteur monte puis retombe, souffle rauque) ; « gemit » = petite plainte triste
        cris = [(0, .15, 430, 420, 1.0), (.24, .17, 450, 380, .9)] if nom == 'ouaf' else [(0, .42, 900, 260, .55), (.5, .34, 820, 200, .4)]
        out = np.zeros(int(1.0 * SR))
        for t0, d, f0, df, a in cris:
            t = _t(d); u = t / d; f = f0 + df * np.sin(np.pi * u ** .6) if nom == 'ouaf' else f0 + df * np.sin(np.pi * u) + 14 * np.sin(2 * np.pi * 9 * t); ph = 2 * np.pi * np.cumsum(f) / SR
            v = sum(np.sin(ph * h) / h ** (.8 if nom == 'ouaf' else 1.8) for h in range(1, 9)); env = np.minimum(1, t / .008) * (1 - u) ** .7 if nom == 'ouaf' else np.sin(np.pi * u) ** .8
            x = np.tanh(1.6 * v) * env + (RNG.standard_normal(len(t)) * env * .35 if nom == 'ouaf' else 0)
            x = _bande(x, 350, 2600) + .5 * _bande(x, 1000, 1700); i = int(t0 * SR); out[i:i + len(x)] += a * x / (np.abs(x).max() + 1e-9)
        return out
    if nom == 'porte':   # porte qui s'ouvre (grincement court + clenche)
        t = _t(0.7); g = np.sin(2 * np.pi * np.cumsum(300 + 80 * np.sin(2 * np.pi * 7 * t)) / SR) * np.exp(-t * 3) * 0.4
        c = _bande(RNG.standard_normal(len(t)) * np.exp(-t * 120), 800, 6000)
        return g + c
    if nom == 'toc':   # un coup de poing sur la table en bois
        t = _t(0.18); return np.sin(2 * np.pi * 190 * t) * np.exp(-t * 35) + _bande(RNG.standard_normal(len(t)) * np.exp(-t * 90), 300, 3000) * 0.6
    if nom == 'radio':   # radio : petit grésillement + bip d'annonce
        d = duree or 1.0; t = _t(d); g = _bande(RNG.standard_normal(len(t)), 1000, 6000) * 0.25 * np.exp(-t * 3)
        bip = np.sin(2 * np.pi * 880 * t) * ((t > 0.15) & (t < 0.35)) + np.sin(2 * np.pi * 660 * t) * ((t > 0.4) & (t < 0.6))
        return g + bip * 0.5
    if nom == 'tonnerre':   # grondement lointain (tempête annoncée)
        d = duree or 3.0; t = _t(d); x = np.cumsum(RNG.standard_normal(len(t))); x -= moyenne(x, 2000)
        x = _bande(x, 25, 400); x /= np.abs(x).max() + 1e-9
        return x * np.minimum(1, t / 0.3) * np.exp(-t * 0.9)
    if nom == 'tenue':   # note de tension (cordes graves synthétiques) sous une révélation
        d = duree or 2.5; t = _t(d)
        x = sum(np.sin(2 * np.pi * f * t + RNG.random() * 6) for f in (55, 55.4, 82.4, 110.3)) / 4
        return x * np.minimum(1, t / 0.6) * np.minimum(1, (d - t) / 0.4)
    if nom == 'gargouille':   # ventre qui gargouille : bulles graves qui montent et redescendent (23/12)
        d = duree or 1.0; t = _t(d); f = 95 + 45 * np.sin(2 * np.pi * 1.7 * t) + 28 * np.sin(2 * np.pi * 5.3 * t + 1); x = sum(np.sin(2 * np.pi * np.cumsum(f * h) / SR) / h for h in range(1, 6))
        g = np.clip(np.sin(2 * np.pi * (9 + 5 * np.sin(2 * np.pi * 1.1 * t)) * t), 0, 1) ** .6; x = _bande(x * (.25 + g) * np.sin(np.pi * t / d) ** .5, 60, 1200); return x / (np.abs(x).max() + 1e-9)
    if nom == 'pouet':   # klaxon à poire : « TUT »
        d = duree or .32; t = _t(d); x = sum(np.sign(np.sin(2 * np.pi * f * t)) * a for f, a in ((392, .5), (494, .4), (784, .15))); return _bande(x * np.minimum(1, t / .01) * np.minimum(1, (d - t) / .05), 250, 3200) * .7
    if nom == 'alarme':   # portique qui passe au rouge : deux tons qui alternent
        d = duree or 1.2; t = _t(d); f = np.where((t * 5).astype(int) % 2, 660, 990); x = np.sin(2 * np.pi * np.cumsum(f) / SR); return _bande(x + .35 * np.sign(x), 300, 5000) * np.minimum(1, t / .005) * np.minimum(1, (d - t) / .1) * .7
    if nom == 'bip':   # bip de robot, une note ronde
        d = duree or .13; t = _t(d); return np.sin(2 * np.pi * 1175 * t) * np.minimum(1, t / .006) * np.minimum(1, (d - t) / .03) * .7
    if nom == 'allume':   # une machine qui s'allume : accord qui monte
        d = duree or .7; t = _t(d); f = 180 + 520 * np.minimum(1, t / (d * .7)) ** 1.5; x = np.sin(2 * np.pi * np.cumsum(f) / SR) + .4 * np.sin(4 * np.pi * np.cumsum(f) / SR); return x * np.sin(np.pi * t / d) ** .6 * .5
    if nom == 'fusee':   # grondement de fusée au loin
        d = duree or 2.0; t = _t(d); x = _bande(np.cumsum(RNG.standard_normal(len(t))), 40, 900); return x / (np.abs(x).max() + 1e-9) * np.minimum(1, t / .3) * np.minimum(1, (d - t) / .5)
    if nom == 'coeur':   # un battement « poum poum »
        d = duree or .5; t = _t(d); c = lambda t0, f: np.where(t >= t0, np.sin(2 * np.pi * f * (t - t0) * (1 - .5 * np.clip(t - t0, 0, .3))) * np.exp(-np.maximum(t - t0, 0) * 19), 0); return (c(0, 78) + .75 * c(.19, 66)) * .9
    if nom == 'metal':   # objet creux en métal (passoire, casserole) qui tape : partiels inharmoniques courts
        d = duree or .5; t = _t(d); return sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, a, k in ((620, .5, 9), (1490, .4, 13), (2370, .28, 18), (3810, .16, 26))) * np.minimum(1, t / .001) * .7
    if nom == 'roule':   # objet en métal qui roule par terre et ralentit
        d = duree or 2.0; t = _t(d); ph = 2 * np.pi * (9 * t - 3.2 * t ** 2 / d); x = _bande(RNG.standard_normal(len(t)), 500, 3600); x /= np.abs(x).max() + 1e-9
        return (x * .5 + .3 * np.sin(2 * np.pi * 1490 * t)) * (.25 + .75 * np.clip(np.sin(ph), 0, 1) ** 2) * (1 - t / d) ** .5 * .6
    if nom == 'billes':   # petits pois gelés qui tombent et rebondissent (duree = longueur de la pluie)
        d = duree or 1.0; x = np.zeros(int((d + .1) * SR)); n = max(3, int(16 * d))
        for t0 in np.sort(RNG.random(n)) * d:
            tt = _t(.05); g = np.sin(2 * np.pi * (1900 + 900 * RNG.random()) * tt) * np.exp(-tt * 90); i = int(t0 * SR); x[i:i + len(g)] += g * (.4 + .6 * RNG.random())
        return x * .7
    if nom == 'train':   # un train passe ou démarre : roulement + « tac-tac » des rails qui s'accélère
        d = duree or 2.5; t = _t(d); x = _bande(np.cumsum(RNG.standard_normal(len(t))), 50, 700); x /= np.abs(x).max() + 1e-9; pos, k = .1, .42
        while pos < d - .2:
            for dt in (0, .09): tt = _t(.07); i = int((pos + dt) * SR); g = np.sin(2 * np.pi * 170 * tt) * np.exp(-tt * 55); g = g[:len(x) - i]; x[i:i + len(g)] += g * .8
            pos += k; k = max(.24, k * .93)
        return x * np.minimum(1, t / .4) * np.minimum(1, (d - t) / .5) * .7
    if nom == 'souffle':   # climatisation, bouffée d'air froid
        d = duree or 1.4; t = _t(d); x = _bande(RNG.standard_normal(len(t)), 300, 2600); return x / (np.abs(x).max() + 1e-9) * np.sin(np.pi * t / d) ** .7 * .6
    if nom == 'tampon':   # coup de tampon sur une feuille : choc mou + ressort
        d = duree or .22; t = _t(d); x = _bande(RNG.standard_normal(len(t)) * np.exp(-t * 70), 80, 1500); return x / (np.abs(x).max() + 1e-9) * .8 + .35 * np.sin(2 * np.pi * 110 * t) * np.exp(-t * 30)
    if nom == 'tchi':   # éternuement mal imité par un robot : souffle court + bip (jamais une voix)
        d = duree or .26; t = _t(d); x = _bande(RNG.standard_normal(len(t)), 1400, 7000); x /= np.abs(x).max() + 1e-9; f = RNG.choice([523, 587, 659, 784, 880]); return x * np.exp(-((t - .06) / .035) ** 2) * .7 + .35 * np.sign(np.sin(2 * np.pi * f * t)) * np.exp(-((t - .10) / .05) ** 2) * .5
    if nom == 'gel':   # quelque chose qui gèle : petits cristaux aigus qui montent
        d = duree or .8; t = _t(d); x = np.zeros_like(t)
        for k in range(9): t0 = k * d / 11; x += np.where(t >= t0, np.sin(2 * np.pi * (1700 + 260 * k) * (t - t0)) * np.exp(-np.maximum(t - t0, 0) * 24), 0) * .4
        return x
    if nom == 'chuchotis':   # foule qui murmure, au loin (souffle modulé, aucun mot)
        d = duree or 1.5; t = _t(d); x = _bande(RNG.standard_normal(len(t)), 300, 1900); m = _bande(RNG.standard_normal(len(t)), 2, 9); x *= .4 + .6 * np.clip(m / (np.abs(m).max() + 1e-9) + .3, 0, 1); return x / (np.abs(x).max() + 1e-9) * np.sin(np.pi * t / d) ** .5 * .5
    raise KeyError(nom)


def reverb_hall(x, mix=0.22):
    """Réverbération de grand hall (réponse impulsionnelle synthétique, 1,8 s), stéréo."""
    d = 1.8; t = _t(d)
    out = np.empty_like(x)
    for c in range(2):
        ir = RNG.standard_normal(len(t)) * np.exp(-t * 3.6); ir[:int(0.02 * SR)] = 0; ir = _bande(ir, 120, 7000)
        ir /= np.sqrt((ir ** 2).sum())
        n = len(x[:, c]) + len(ir) - 1; N = 1 << (n - 1).bit_length()
        wet = np.fft.irfft(np.fft.rfft(x[:, c], N) * np.fft.rfft(ir, N), N)[:len(x)]
        out[:, c] = x[:, c] * (1 - mix) + wet * mix * 2.2
    return out


def mixer(cues):
    D = cues['duree']; buf = np.zeros((int(D * SR), 2))
    for m in cues.get('musiques', []):   # [{type: marimba|marimba_mineur|berceuse, debut, fin, volume}] : fondu de 0,3 s aux bords
        d0, d1 = m['debut'], m.get('fin', D); x = berceuse(d1 - d0 + 0.3) if m['type'] == 'berceuse' else marimba_leger(d1 - d0 + 0.3, cues.get('bpm', 96), m['type'] == 'marimba_mineur')
        g = int(0.3 * SR); x[:g] *= np.linspace(0, 1, g)[:, None]; x[-g:] *= np.linspace(1, 0, g)[:, None]
        _place(buf, x, d0, m.get('volume', 0.5))
    for a in cues.get('ambiances', []):   # [[t0, t1, nom, volume]]
        t0, t1, nom, vol = a; x = ambiance(nom, t1 - t0 + 0.3); g = int(0.25 * SR)
        x[:g] *= np.linspace(0, 1, g)[:, None]; x[-g:] *= np.linspace(1, 0, g)[:, None]
        _place(buf, x, t0, vol)
    m = cues.get('musique')
    if m:
        d0 = m.get('debut', 0); fin = m.get('fin')   # fin : le pianiste s'arrête sur un grand accord final (do majeur)
        mus = piano_joyeux((fin if fin else D) - d0 + 0.1, cues.get('bpm', 104))
        if fin:
            g = int(0.12 * SR); mus[-g:] *= np.linspace(1, 0, g)[:, None]
            acc = np.zeros((int(3.5 * SR), 2))
            for k, mm in enumerate([36, 48, 55, 60, 64, 67, 72]):
                _place(acc, note_piano(mm, 0.9, 3.4), 0.012 * k, 0.5, -0.3 + 0.1 * k)
            _place(buf, acc, fin, m.get('volume', 0.8))
        _place(buf, mus, d0, m.get('volume', 0.8))
    a = cues.get('ambiance')
    if a:
        _place(buf, ambiance_gare(D), 0, a.get('volume', 0.35))
    for c in cues.get('bruits', []):
        t0, nom, vol = c[0], c[1], c[2]; d = c[3] if len(c) > 3 else None
        pan = c[4] if len(c) > 4 else 0.0
        b = np.array(bruit(nom, d), dtype=float); e = min(len(b) // 4, int(0.004 * SR))   # RÈGLE : tout bruitage entre et sort
        if e > 1:                                                                            # en 4 ms (sinon clic)
            r = np.linspace(0, 1, e); b[:e] = (b[:e].T * r).T; b[-e:] = (b[-e:].T * r[::-1]).T
        _place(buf, b, t0, vol, pan)
    buf = reverb_hall(buf, cues.get('reverb', 0.2))
    f = int(0.4 * SR); buf[-f:] *= np.linspace(1, 0, f)[:, None]
    buf /= np.abs(buf).max() / 0.89 + 1e-9
    return buf


def ecrire(buf, out):
    with wave.open(out, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(buf, -1, 1) * 32767).astype('<i2').tobytes())


if __name__ == '__main__':
    ecrire(mixer(json.load(open(sys.argv[1]))), sys.argv[2])
