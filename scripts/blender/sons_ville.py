"""Bruits, ambiances et musique continue pour les longues (28/12), synthétisés : aucun droit, aucun crédit.

- `bruit(nom, duree)` et `ambiance(nom, duree)` complètent ceux de son_toi.py (même appel ; un nom inconnu ici est cherché là-bas).
- `musique(duree, humeurs, bpm)` : UN SEUL morceau pour toute la vidéo (demande de Bryan, 27/12 : « on a l'impression que c'est
  plusieurs vidéos assemblées »). Même thème, même tempo du début à la fin ; seule l'humeur change, toujours au début d'une mesure :
  leger, curieux, tension, tendre, action, triomphe. humeurs = [(seconde, nom), …]

    python sons_ville.py essai.wav      (toutes les humeurs à la suite, puis chaque bruit)
"""
import functools
import sys

import numpy as np

import son_toi as ST
from son_toi import SR, _bande, _place, _t, hz

G = np.random.default_rng(29)
_n = lambda x: x / (np.abs(x).max() + 1e-9)
_bords = lambda t, d, a=.02, b=.06: np.minimum(1, t / a) * np.minimum(1, np.maximum(d - t, 0) / b)


def _moteur(d, f0, f1, grave, souffle=.25):
    """Moteur à explosion : f0 → f1 = fréquence des explosions (Hz) ; chaque explosion est un petit choc grave, un peu irrégulier."""
    t = _t(d); f = f0 + (f1 - f0) * np.clip(t / d, 0, 1) + .8 * np.sin(2 * np.pi * 1.3 * t); ph = np.cumsum(f) / SR
    x = np.exp(-(ph % 1) * 5) * (1 + .25 * np.sin(2 * np.pi * ph / 4)); x -= ST.moyenne(x, 2400); y = _n(_bande(x, 30, grave)) + souffle * _n(_bande(G.standard_normal(len(t)), 90, 1400))
    return _n(y)


def bruit(nom, duree=None):
    d = duree
    if nom == 'guepe':   # bourdonnement qui tourne autour de l'oreille
        d = d or 1.2; t = _t(d); f = 215 + 22 * np.sin(2 * np.pi * 2.1 * t) + 9 * np.sin(2 * np.pi * 7.3 * t + 1); ph = np.cumsum(f) / SR
        x = sum(np.sin(2 * np.pi * ph * h) / h ** .8 for h in range(1, 9)); return _n(x) * (.55 + .45 * np.sin(2 * np.pi * 1.7 * t + .5)) * _bords(t, d, .08, .12) * .8
    if nom == 'papier':   # enveloppe qu'on prend, qu'on ouvre
        d = d or .28; t = _t(d); x = _bande(G.standard_normal(len(t)), 1800, 9000); m = _bande(G.standard_normal(len(t)), 6, 60); return _n(x * np.clip(_n(m) + .25, 0, 1)) * _bords(t, d, .01, .1) * .7
    if nom == 'craie':   # trait de craie au tableau : le petit choc de la pose, puis le frottement
        d = d or .24; t = _t(d); x = _bande(G.standard_normal(len(t)), 2200, 6500) * (.6 + .4 * np.sin(2 * np.pi * 38 * t)); k = np.sin(2 * np.pi * 1150 * t) * np.exp(-t * 130); return (_n(x) * _bords(t, d, .012, .07) * .55 + k * .8) * .8
    if nom == 'mijote':   # une poêle qui grésille doucement
        d = d or 2.0; t = _t(d); x = _n(_bande(G.standard_normal(len(t)), 3000, 11000)) * .35; g = np.zeros(len(t)); q = G.integers(0, len(t) - 400, int(38 * d)); g[q] = G.random(len(q)); return _n(x + _n(_bande(np.convolve(g, np.exp(-np.arange(300) / 45.), 'same'), 900, 8000)) * .9) * _bords(t, d, .15, .3) * .7
    if nom == 'papiers':   # avalanche d'enveloppes
        d = d or 2.0; x = np.zeros(int((d + .4) * SR))
        for t0 in np.sort(G.random(int(26 * d))) * d: g = bruit('papier', .1 + .14 * G.random()); i = int(t0 * SR); x[i:i + len(g)] += g * (.3 + .7 * G.random())
        return _n(x) * .8
    if nom == 'coin':   # canard : deux coin-coin nasillards
        d = d or .42; t = _t(d); o = np.zeros(len(t))
        for t0, f in ((0, 270), (.21, 245)):
            i = t >= t0; u = t[i] - t0; f0 = f * (1 - .22 * np.clip(u / .16, 0, 1)); v = np.sign(np.sin(2 * np.pi * np.cumsum(f0) / SR)) * np.clip(u / .008, 0, 1) * np.exp(-np.maximum(u - .07, 0) * 34); o[i] += v
        return _n(_bande(o, 850, 1500) + .6 * _bande(o, 2300, 3300)) * .75
    if nom == 'chevre':   # bêlement court et têtu
        d = d or .7; t = _t(d); f0 = 430 + 40 * np.sin(np.pi * t / d); v = sum(np.sin(2 * np.pi * np.cumsum(f0) / SR * h) / h ** .7 for h in range(1, 9)) * (.45 + .55 * (.5 + .5 * np.sin(2 * np.pi * 11 * t)))
        return _n(_bande(v, 600, 3000)) * _bords(t, d, .03, .16) * .6
    if nom == 'grille':   # ampoule qui grésille
        d = d or .8; t = _t(d); m = (_bande(G.standard_normal(len(t)), 4, 40) > 0).astype(float); return _n(_bande((np.sign(np.sin(2 * np.pi * 100 * t)) + .6 * G.standard_normal(len(t))) * m, 700, 7000)) * _bords(t, d, .004, .02) * .6
    if nom == 'ampoule':   # l'ampoule claque : petit choc de verre, puis plus rien
        t = _t(.5); return (sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, a, k in ((2900, .4, 22), (4700, .3, 30), (7100, .2, 40))) + .8 * _bande(G.standard_normal(len(t)) * np.exp(-t * 120), 400, 9000)) * .7
    if nom == 'verre':   # tasse, bocal qu'on pose
        t = _t(.35); return sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, a, k in ((1980, .5, 18), (3420, .3, 26), (5210, .15, 34))) * np.minimum(1, t / .001) * .6
    if nom == 'poteau':   # tête ou épaule dans un lampadaire : gong creux et court
        t = _t(1.1); return (sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, a, k in ((196, .6, 4.2), (523, .35, 6), (871, .3, 8), (1420, .15, 12))) + .5 * _bande(G.standard_normal(len(t)) * np.exp(-t * 60), 80, 1200)) * np.minimum(1, t / .001) * .8
    if nom == 'bois':   # choc mou dans un meuble, une table
        t = _t(.3); return (.9 * np.sin(2 * np.pi * 135 * t) * np.exp(-t * 26) + .4 * np.sin(2 * np.pi * 310 * t) * np.exp(-t * 40) + .5 * _bande(G.standard_normal(len(t)) * np.exp(-t * 90), 200, 2500))
    if nom == 'clochette':   # porte de boutique
        t = _t(.9); r = lambda t0, f: np.where(t >= t0, sum(np.sin(2 * np.pi * f * h * np.maximum(t - t0, 0)) * a for h, a in ((1, .6), (2.41, .3), (4.1, .12))) * np.exp(-np.maximum(t - t0, 0) * 7), 0); return (r(0, 1870) + .7 * r(.13, 2090) + .4 * r(.29, 1870)) * .45
    if nom == 'serrure':   # clé, verrou
        t = _t(.32); c = lambda t0, f: np.where(t >= t0, np.sin(2 * np.pi * f * (t - t0)) * np.exp(-np.maximum(t - t0, 0) * 90), 0); return (c(0, 1300) + c(.09, 900) + 1.2 * c(.2, 520)) * .7 + .5 * _bande(G.standard_normal(len(t)) * (np.exp(-t * 80) + np.where(t > .2, np.exp(-np.maximum(t - .2, 0) * 70), 0)), 700, 6000)
    if nom == 'verrous':   # fermeture centralisée d'une voiture
        t = _t(.4); return sum(np.where(t >= t0, np.sin(2 * np.pi * 240 * (t - t0)) * np.exp(-np.maximum(t - t0, 0) * 55), 0) for t0 in (0, .05, .11, .16)) * .7
    if nom == 'ciseaux':   # un coup de ciseaux
        t = _t(.16); x = _bande(G.standard_normal(len(t)), 3000, 11000); return _n(x) * (np.exp(-((t - .03) / .018) ** 2) + 1.2 * np.exp(-((t - .10) / .010) ** 2)) * .6 + .25 * np.sin(2 * np.pi * 3900 * t) * np.exp(-np.maximum(t - .1, 0) * 60) * (t > .1)
    if nom == 'fermeture':   # fermeture éclair d'un sac
        d = d or .6; t = _t(d); return _n(_bande(G.standard_normal(len(t)), 1500, 8000) * (.4 + .6 * (np.sin(2 * np.pi * (70 * t + 45 * t ** 2 / d)) > 0))) * _bords(t, d) * .5
    if nom == 'demarre':   # démarreur puis moteur qui s'emballe
        d = max(1.0, d or 1.6); a = _t(.45); x = _n(_bande(np.sign(np.sin(2 * np.pi * 11 * a)) * G.standard_normal(len(a)), 200, 1800)) * .45 * _bords(a, .45); return np.concatenate([x, _moteur(d - .45, 34, 78, 700) * _bords(_t(d - .45), d - .45, .05, .25) * .85])
    if nom == 'voiture': d = d or 2.0; return _moteur(d, 36, 62, 650) * _bords(_t(d), d, .25, .4) * .7
    if nom == 'ralenti': d = d or 2.0; return _moteur(d, 26, 26, 420, .15) * _bords(_t(d), d, .3, .4) * .5
    if nom == 'camion': d = d or 3.0; return _moteur(d, 17, 24, 260, .35) * _bords(_t(d), d, .6, .7)
    if nom == 'klaxon':   # trompe de camion, deux notes graves
        d = d or 1.1; t = _t(d); x = sum(np.sum([np.sin(2 * np.pi * f * h * t) / h for h in range(1, 9)], 0) for f in (185, 233)); return _n(_bande(x, 120, 2600)) * _bords(t, d, .03, .12)
    if nom == 'freins':   # pneus qui crissent
        d = d or 1.1; t = _t(d); f = 1150 - 260 * t / d + 25 * np.sin(2 * np.pi * 31 * t); ph = np.cumsum(f) / SR; return _n(np.sin(2 * np.pi * ph) + .5 * np.sin(2 * np.pi * ph * 1.51) + .8 * _n(_bande(G.standard_normal(len(t)), 700, 3500))) * _bords(t, d, .03, .3) * .6
    if nom == 'pchit':   # freins à air d'un camion
        d = d or .8; t = _t(d); return _n(_bande(G.standard_normal(len(t)), 1200, 9000)) * np.exp(-t * 4.5 / d) * np.minimum(1, t / .01) * .7
    if nom == 'fracas':   # remorque qui se renverse : bois, ferraille, planches qui rebondissent
        d = 1.7; x = np.zeros(int(d * SR)); t = _t(d); x += 1.1 * np.sin(2 * np.pi * 52 * t) * np.exp(-t * 7) + .9 * _n(_bande(G.standard_normal(len(t)) * np.exp(-t * 9), 60, 3000))
        for t0, n, v in ((.02, 'metal', .6), (.10, 'bois', .8), (.26, 'bois', .6), (.31, 'metal', .4), (.48, 'bois', .45), (.7, 'bois', .3), (.86, 'metal', .2)): g = bruit(n); i = int(t0 * SR); g = g[:len(x) - i]; x[i:i + len(g)] += v * g
        return _n(x)
    if nom == 'boum':   # porte enfoncée
        t = _t(.9); return _n(1.2 * np.sin(2 * np.pi * (70 - 25 * t) * t) * np.exp(-t * 8) + .9 * _n(_bande(G.standard_normal(len(t)) * np.exp(-t * 14), 60, 2600)))
    if nom == 'feu':   # crépitement
        d = d or 3.0; t = _t(d); x = .30 * _n(_bande(G.standard_normal(len(t)), 60, 700)) * (.7 + .3 * np.sin(2 * np.pi * .9 * t))
        for t0 in G.random(int(20 * d)) * (d - .03): k = _t(.02); i = int(t0 * SR); x[i:i + len(k)] += _bande(G.standard_normal(len(k)), 900, 8000) * np.exp(-k * 260) * G.random() * .35
        return _n(x) * _bords(t, d, .3, .4) * .8
    if nom == 'fuite':   # quarante personnes qui détalent : pluie de pas qui s'éloigne
        d = d or 1.4; x = np.zeros(int((d + .2) * SR))
        for t0 in np.sort(G.random(int(38 * d))) * d: k = _t(.05); i = int(t0 * SR); x[i:i + len(k)] += _bande(G.standard_normal(len(k)), 120, 1500) * np.exp(-k * 75) * (1 - .75 * t0 / d) * (.4 + .6 * G.random())
        return _n(x) * .8
    if nom == 'croc': t = _t(.12); return _n(_bande(G.standard_normal(len(t)) * np.exp(-t * 55), 300, 4500)) * .9   # mâchoires qui se ferment
    if nom == 'mouchoir':   # il se mouche dans son écharpe : trompette mouillée, jamais une voix
        d = d or .7; t = _t(d); f = 148 + 40 * np.sin(np.pi * t / d); ph = np.cumsum(f) / SR; return _n(_bande(np.sign(np.sin(2 * np.pi * ph)) + .8 * G.standard_normal(len(t)), 200, 1800)) * (.6 + .4 * np.sin(2 * np.pi * 27 * t)) * _bords(t, d, .04, .15) * .55
    if nom == 'sonne':   # sonnerie d'attente au téléphone
        d = d or 1.0; t = _t(d); return np.sin(2 * np.pi * 440 * t) * _bords(t, d, .01, .02) * .4
    if nom == 'timbre':   # sonnette de vélo
        t = _t(.8); r = lambda t0: np.where(t >= t0, np.sin(2 * np.pi * 2350 * (t - t0)) * np.exp(-np.maximum(t - t0, 0) * 9) + .4 * np.sin(2 * np.pi * 5870 * (t - t0)) * np.exp(-np.maximum(t - t0, 0) * 16), 0); return (r(0) + r(.11)) * .4
    if nom == 'velo':   # roue libre
        d = d or 1.2; x = np.zeros(int((d + .05) * SR)); t0 = 0.
        while t0 < d: k = _t(.012); i = int(t0 * SR); x[i:i + len(k)] += np.sin(2 * np.pi * 3100 * k) * np.exp(-k * 320); t0 += .055
        return x * _bords(_t(d + .05)[:len(x)], d + .05, .1, .2) * .4
    if nom == 'pneu_bus':   # portes du bus qui se ferment
        return np.concatenate([bruit('pchit', .5), bruit('bois') * .6])
    if nom == 'four':   # four en fonte poussé sur le carrelage
        d = d or 1.6; t = _t(d); return _n(_bande(G.standard_normal(len(t)), 70, 900) * (.5 + .5 * np.abs(np.sin(2 * np.pi * 5.5 * t)))) * _bords(t, d, .1, .2) * .7
    if nom == 'tocs':   # il tapote le dos
        x = np.zeros(int(.6 * SR)); k = _t(.09)
        for i in (0, .21, .42): j = int(i * SR); x[j:j + len(k)] += np.sin(2 * np.pi * 120 * k) * np.exp(-k * 45)
        return x
    if nom == 'grincement':   # volet, vieux portail
        d = d or .7; t = _t(d); f = 520 + 170 * np.sin(2 * np.pi * 1.1 * t) + 40 * np.sin(2 * np.pi * 9 * t); ph = np.cumsum(f) / SR; return _n(_bande(np.sign(np.sin(2 * np.pi * ph)) * (.5 + .5 * np.sin(2 * np.pi * 31 * t)), 400, 4000)) * _bords(t, d, .05, .15) * .35
    if nom == 'melon': t = _t(.2); return np.sin(2 * np.pi * (170 - 200 * t) * t) * np.exp(-t * 22)
    if nom == 'gliss':   # chute comique : note qui descend
        d = d or .55; t = _t(d); f = 900 * np.exp(-2.2 * t / d); return np.sin(2 * np.pi * np.cumsum(f) / SR) * _bords(t, d, .01, .1) * .35
    if nom == 'revele':   # révélation : accord de marimba et de piano, sans roulement grave
        x = np.zeros(int(2.2 * SR))
        for k, m in enumerate((57, 64, 69, 72, 76)): g = ST.note_marimba(m, .7, 1.8) + .5 * ST.note_piano(m, .5, 1.8); i = int(.035 * k * SR); g = g[:len(x) - i]; x[i:i + len(g)] += g
        return _n(x) * .8
    return ST.bruit(nom, duree)


def ambiance(nom, d):
    """'village' (oiseaux, fontaine au loin), 'fontaine_soir' (grillons, fontaine), 'cabine' (moteur du camion étouffé), 'feu', 'classe' (maternelle), 'poste' et 'cuisine' (pièces calmes), sinon celles de son_toi."""
    n = int(d * SR); t = _t(d)
    eau = lambda v: v * np.stack([_n(_bande(G.standard_normal(n), 500, 4200)) for _ in (0, 1)], 1) * (.8 + .2 * np.sin(2 * np.pi * .31 * t))[:, None]
    if nom == 'village': return ST.ambiance('aube', d)[:n] + eau(.06)
    if nom == 'fontaine_soir': return ST.ambiance('nuit', d)[:n] * .8 + eau(.05)
    if nom == 'cabine': return np.stack([_n(_bande(np.cumsum(G.standard_normal(n)), 35, 240))] * 2, 1) * .5
    if nom == 'feu': return np.stack([bruit('feu', d)[:n]] * 2, 1) * .8
    if nom == 'classe':   # maternelle : oiseaux par la fenêtre, crayons et cubes posés sur les tables (aucune voix)
        x = ST.ambiance('interieur', d)[:n] * .8 + ST.ambiance('aube', d)[:n] * .45
        for q in np.arange(.4, max(.5, d - .6), .9): b = bruit(('toc', 'tic', 'bois')[int(G.integers(3))]) * float(.05 + .07 * G.random()); i = int((q + .5 * G.random()) * SR); b = np.asarray(b, float)[:max(0, n - i)]; b = b if b.ndim == 2 else np.stack([b * .8, b], 1); x[i:i + len(b)] += b
        return x
    return ST.ambiance({'poste': 'interieur', 'cuisine': 'interieur'}.get(nom, nom), d)[:n]


# ------------------------------------------------------------------ musique
@functools.lru_cache(None)
def _note(ins, m, vel, d):
    t = _t(d); f = hz(m)
    if ins == 'marimba': return ST.note_marimba(m, vel, d)
    if ins == 'piano': return ST.note_piano(m, vel, d)
    if ins == 'pizz':   # corde pincée, basse ronde
        return sum(np.sin(2 * np.pi * f * h * t) / h ** 1.4 * np.exp(-t * (5 + 2.5 * h)) for h in range(1, 6)) * np.minimum(1, t / .003) * vel
    if ins == 'corde':  # nappe claire et douce (jamais grave)
        x = sum(np.sin(2 * np.pi * f * (1 + e) * h * t + h * e * 900) / h ** 1.9 for h in range(1, 6) for e in (-.0016, 0, .0019)) / 3; return x * np.minimum(1, t / (.3 * d)) * np.minimum(1, (d - t) / (.3 * d)) * vel
    if ins == 'cloch': return (np.sin(2 * np.pi * f * t) + .35 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 5)) * np.exp(-t * 3.2) * np.minimum(1, t / .002) * vel
    if ins == 'shaker': g = np.random.default_rng(3).standard_normal(len(t)); return _n(_bande(g, 5000, 12000)) * np.exp(-t * 55) * vel
    if ins == 'caisse': g = np.random.default_rng(4).standard_normal(len(t)); return (np.sin(2 * np.pi * 165 * t) * np.exp(-t * 32) + .5 * _n(_bande(g, 1200, 7000)) * np.exp(-t * 42)) * vel
    if ins == 'pied': return np.sin(2 * np.pi * (58 * t + 3.2 * (1 - np.exp(-t * 32)))) * np.exp(-t * 13) * vel


# accords en do majeur / la mineur : fondamentale, tierce, quinte (MIDI)
C, AM, F_, G_, EM, DM, E7 = (48, 52, 55), (45, 48, 52), (41, 45, 48), (43, 47, 50), (40, 43, 47), (38, 41, 45), (40, 44, 47)
GRILLES = {'leger': (C, AM, F_, G_), 'curieux': (AM, DM, AM, E7), 'tension': (AM, AM, F_, E7), 'tendre': (C, EM, F_, G_), 'action': (AM, F_, C, G_), 'triomphe': (C, G_, AM, F_)}
THEME = ((0, 76), (1.5, 74), (2, 72), (3, 74), (4, 76), (5.5, 77), (6, 76), (7, 74), (8, 72), (9.5, 74), (10, 76), (11, 79), (12, 77), (14, 76))   # l'air de la vidéo : toujours le même


def musique(duree, humeurs, bpm=100):
    buf = np.zeros((int((duree + 3) * SR), 2), np.float32); b = 60 / bpm; mes = 4 * b; H = sorted(humeurs); pose = lambda ins, m, t, vel, d, v, p=0.: _place(buf, _note(ins, m, vel, d), t, v, p)
    k = 0; prec = None; depuis = 0
    while k * mes < duree:
        t0 = k * mes; h = [n for s, n in H if s <= t0 + mes * .5][-1]
        if h != prec:
            if prec and h in ('action', 'triomphe'): pose('cloch', 84, t0, .5, 2., .25)
            prec, depuis = h, k
        r = (k - depuis) % 4; a = GRILLES[h][r]; mel = [(q - 4 * r, m) for q, m in THEME if 4 * r <= q < 4 * r + 4]
        # la fin du changement précédent sonne encore (résonance) : aucune coupure entre deux humeurs
        if h == 'leger':
            pose('pizz', a[0], t0, .8, 1.2, .50, -.15); pose('pizz', a[2] - 12 if a[2] > 50 else a[2], t0 + 2 * b, .7, 1.0, .38, -.15)
            for i, m in enumerate((a[0], a[1], a[2], a[1] + 12, a[2], a[1], a[2] + 12, a[1])): pose('marimba', m + 12, t0 + i * b / 2, .45, .9, .26, .2 if i % 2 else -.2)
            for q, m in mel: pose('marimba', m, t0 + q * b, .6, 1., .30, .25)
        elif h == 'curieux':   # à pas de loup : basse pincée, contretemps, bribes du thème
            for i, m in enumerate((a[0], a[2], a[0] + 12, a[2])): pose('pizz', m, t0 + i * b, .8, .7, .48, -.2)
            for i in (1, 3, 5, 7): pose('marimba', a[1] + 12, t0 + i * b / 2, .4, .5, .22, .3)
            if r % 2 == 0:
                for q, m in mel: pose('pizz', m - 3 if m % 12 in (4, 11) and a is E7 else m, t0 + q * b, .6, .6, .24, .25)
        elif h == 'tension':   # le cœur bat : notes répétées, thème étiré en haut
            for i in range(8): pose('pizz', a[0], t0 + i * b / 2, .7 if i % 2 == 0 else .5, .6, .40, -.1)
            for m in a: pose('corde', m + 24, t0, .5, mes * 1.25, .11, .2 if m % 2 else -.2)
            if r in (0, 2): pose('piano', a[2] + 24, t0 + 2 * b, .5, 2.2, .24, .25); pose('piano', a[1] + 24, t0 + 3 * b, .45, 2.2, .22, .25)
        elif h == 'tendre':   # le thème à demi-vitesse, au piano
            for i, m in enumerate((a[0], a[2], a[1] + 12, a[2])): pose('piano', m, t0 + i * b, .4, 3., .34, -.15)
            for m in a: pose('corde', m + 24, t0, .5, mes * 1.3, .10, .3 if m % 2 else -.3)
            r2 = (k - depuis) % 8
            for q, m in THEME:
                if 4 * r2 <= 2 * q < 4 * r2 + 4: pose('piano', m, t0 + (2 * q - 4 * r2) * b, .55, 3., .40, .15)
        elif h == 'action':
            for i in range(8): pose('pizz', a[0] + (12 if i % 4 == 3 else 0), t0 + i * b / 2, .8, .5, .46, -.1); pose('shaker', 0, t0 + i * b / 2 + b / 4, .5, .12, .10, .4)
            for i in (0, 2): pose('pied', 0, t0 + i * b, .8, .35, .42)
            for i in (1, 3): pose('caisse', 0, t0 + i * b, .5, .25, .24)
            for i, j in enumerate((0, 1, 2, 1, 2, 1, 0, 2)): pose('marimba', a[j] + 24, t0 + i * b / 2, .55, .6, .27, .25 if i % 2 else -.25)
        elif h == 'triomphe':
            pose('pizz', a[0], t0, .9, 1.2, .52); pose('pizz', a[0], t0 + 1.5 * b, .7, .8, .36); pose('pizz', a[2], t0 + 2 * b, .8, 1., .42)
            for i in (0, 2): pose('pied', 0, t0 + i * b, .7, .35, .32)
            for i in (1, 3): pose('caisse', 0, t0 + i * b, .4, .25, .16); [pose('piano', m + 12, t0 + i * b, .5, 1.2, .20, -.2) for m in a]
            for m in a: pose('corde', m + 24, t0, .5, mes * 1.25, .12, .3 if m % 2 else -.3)
            for q, m in mel: pose('marimba', m, t0 + q * b, .7, 1., .32, .2); pose('cloch', m + 12, t0 + q * b, .4, 1., .10, -.2)
        k += 1
    n = int(duree * SR); f = int(1.5 * SR); buf = buf[:n]; buf[-f:] *= np.linspace(1, 0, f, dtype=np.float32)[:, None]
    return buf


BRUITS = 'guepe papier papiers grille ampoule verre poteau bois clochette serrure verrous ciseaux fermeture demarre voiture ralenti camion klaxon freins pchit fracas boum feu fuite croc mouchoir sonne timbre velo pneu_bus four tocs grincement melon gliss revele'.split()
if __name__ == '__main__':
    H = list(GRILLES); L = 9.6 * 1.5; mus = musique(L * len(H), [(i * L, h) for i, h in enumerate(H)]); x = np.zeros((len(mus) + int(1.8 * SR * len(BRUITS)), 2)); x[:len(mus)] = mus
    for i, n in enumerate(BRUITS): _place(x, bruit(n), len(mus) / SR + 1.8 * i, .6)
    ST.ecrire(x / np.abs(x).max() * .9, sys.argv[1])
    for i, h in enumerate(H): s = mus[int(i * L * SR):int((i + 1) * L * SR)]; print(h, 'rms', round(float(np.sqrt((s ** 2).mean())), 4), 'max', round(float(np.abs(s).max()), 2))
    for n in BRUITS: s = bruit(n); print(n, round(len(s) / SR, 2), 's rms', round(float(np.sqrt((s ** 2).mean())), 3), 'max', round(float(np.abs(s).max()), 2))
