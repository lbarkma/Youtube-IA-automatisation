"""Minutage d'un Short fait à la main : lit minutage.json (à côté de temps.py) et découpe en plans.

    # temps.py d'un Short
    from temps_main import Temps
    m = Temps(__file__); T, E, D, N, F, FPS, ICI, L, w, parle = m.T, m.E, m.D, m.N, m.F, m.FPS, m.ICI, m.L, m.w, m.parle
    PLANS, DEB, FIN = m.plans([(0, 'A', 'a0'), (w(0, 'pincer') - .1, 'A', 'a0b'), …])   # (début en s, décor, nom du plan)
    images = m.images

w(i, 'mot') = instant où le mot est dit dans la réplique i ; T / E = début / fin de chaque réplique ; F(t) = n° d'image.
"""
import json, os, re, unicodedata
_n = lambda s: re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFD', s.lower().replace('œ', 'oe')).encode('ascii', 'ignore').decode())


class Temps:
    def __init__(self, fichier, fps=24, ajouts=()):
        """ajouts = n° (dans minutage.json) des répliques ajoutées après coup : elles vont dans self.AJ, les autres gardent leur ancien numéro."""
        self.ICI = os.path.dirname(os.path.abspath(fichier)); self.FPS = fps; M = json.load(open(self.ICI + '/minutage.json')); self.L = [l for i, l in enumerate(M['lines']) if i not in ajouts]; self.AJ = [M['lines'][i] for i in ajouts]
        self.T = [l['start'] for l in self.L]; self.E = [l['end'] for l in self.L]; self.D = round(M['duration'] * fps) / fps; self.N = int(round(self.D * fps))

    def F(self, t): return int(round(t * self.FPS)) + 1

    def w(self, i, mot, k=0, fin=False):
        """Instant où le mot est dit dans la réplique i (k-ième fois)."""
        r = [x for x in self.L[i]['words'] if _n(x['word']) == _n(mot)] or [x for x in self.L[i]['words'] if _n(mot) in _n(x['word'])]
        assert len(r) > k, (i, mot, [x['word'] for x in self.L[i]['words']])
        return r[k]['end' if fin else 'start']

    def parle(self, *ii): return [[self.T[i] + .03, self.E[i] - .05] for i in ii]

    def plans(self, pl):
        self.PLANS = pl = [(round(t * self.FPS) / self.FPS, s, n) for t, s, n in pl]; D = [(a, b) for a, b in zip(pl, pl[1:]) if a[0] >= b[0]]; assert not D, ('plans dans le désordre', D)
        self.DEB = {n: t for t, _, n in pl}; self.FIN = {n: (pl[i + 1][0] if i + 1 < len(pl) else self.D) for i, (_, _, n) in enumerate(pl)}; return pl, self.DEB, self.FIN

    def images(self, dec):
        """Plages d'images à rendre pour un décor."""
        out = []
        for a, b in sorted((self.F(a), self.F(self.FIN[n]) - 1) for a, s, n in self.PLANS if s == dec):
            if out and a <= out[-1][1] + 1: out[-1][1] = max(b, out[-1][1])
            else: out.append([a, b])
        return out

    def liste(self):
        for t, s, n in self.PLANS: print(f'{t:6.2f} {self.FIN[n] - t:5.2f} {s} {n}')
        print('durée', self.D, {s: self.images(s) for s in sorted({p[1] for p in self.PLANS})})
