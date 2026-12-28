"""Cadrages communs à tous les chapitres de la longue « dernier humain » (repris de la 1re minute validée le 24/12).

    from cadres import Cadres
    k = Cadres(s); k.pres('b1', TU, d=1.1); k.epaule('c2', HE, IN, cote=-1); k.aller('hero', [(t, p), …]); k.tomber(ob, t0, t1, p0, p1)
"""
import math

import bpy

import effets_toi as FX

HT = 1.45   # hauteur des yeux d'un adulte


class Cadres:
    def __init__(self, s): self.s = s; self.S, self.co, self.F = s.plan, s.co, s.t.F

    def pres(self, n, p, d=1.35, dx=0.0, vise=HT + .06, lens=33, av=.10, z=1.46, vers=-1, **k):
        """Un perso de face, taille : la caméra s'approche de « av ». vers = -1 : caméra du côté -Y ; 1 : du côté +Y."""
        x, y = p[:2]; z0 = p[2] if len(p) > 2 else 0; self.S(n, (x + dx, y + vers * d, z + z0), (x + dx * .88, y + vers * (d - av), z + z0), (x, y, vise + z0), lens=lens, **k)

    def fixe(self, n, p, vise, lens=30, fstop=5.6, **k): self.S(n, p, p, vise, lens=lens, fstop=fstop, **k)   # caméra posée : seuls les persos bougent

    def duo(self, n, a, b, d=2.1, lens=30, vise=1.38, av=.14, dx=0, z=1.45, vers=-1, **k):
        m = (a[0] + b[0]) / 2; y = (min if vers < 0 else max)(a[1], b[1]); self.S(n, (m + dx, y + vers * d, z), (m + dx * .85, y + vers * (d - av), z), (m, y, vise), lens=lens, fstop=5.6, **k)

    def epaule(self, n, dos, sujet, cote=1, recul=.70, ecart=.75, z=1.62, vise=1.40, lens=28, **k):
        """Par-dessus l'épaule : « dos » en amorce au bord du cadre (cote = 1 à droite, -1 à gauche), « sujet » de face au milieu, jamais caché."""
        ux, uy = sujet[0] - dos[0], sujet[1] - dos[1]; l = math.hypot(ux, uy); ux, uy = ux / l, uy / l; self.fixe(n, (dos[0] - ux * recul - uy * ecart * cote, dos[1] - uy * recul + ux * ecart * cote, z), (sujet[0], sujet[1], vise), lens=lens, **k)

    def aller(self, nom, cles):
        ob = self.co(nom)
        for t, p in cles: ob.location = p; ob.keyframe_insert('location', frame=self.F(t))
        FX._lineaire(ob)

    def seulement(self, noms, *plans):
        """Ces persos ne sont là que pendant ces plans (noms de plans, ou couples début-fin)."""
        R, E = self.s.t.DEB, self.s.t.FIN; pl = [(R[p], E[p]) if isinstance(p, str) else (R[p[0]], E[p[1]]) for p in plans]
        for n in noms.split(): self.s.visible(n, pl)

    def groupe(self, nom, *debuts):
        """Réunit des objets (par début de nom) sous un repère qu'on peut animer."""
        r = bpy.data.objects.new(nom, None); self.s.sc.collection.objects.link(r)
        for o in list(bpy.data.objects):
            if o.name.split('.')[0] in debuts: o.parent = r
        return r

    def bouger(self, ob, cles, mode='LINEAR'):
        """cles = [(t, (dx, dy, dz)), …] sur un objet ou un groupe."""
        for t, p in cles: ob.location = p; ob.keyframe_insert('location', frame=self.F(t))
        FX._lineaire(ob, mode)

    def voir(self, obs, *plages):
        import decor_ville_robots as V
        [V._voir(o, self.s.t.FPS, plages) for o in obs]
