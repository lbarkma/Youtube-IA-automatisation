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


# ------------------------------------------------------------------ ambiance
def ambiance_gare(duree):
    """Foule d'un grand hall : brouhaha (bruit rose filtré qui respire), éclats de voix lointains, pas, carillon d'annonce."""
    n = int(duree * SR)
    buf = np.zeros((n, 2))
    for c in range(2):
        w = RNG.standard_normal(n)
        rose = np.cumsum(w); rose -= np.convolve(rose, np.ones(4000) / 4000, mode='same')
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
