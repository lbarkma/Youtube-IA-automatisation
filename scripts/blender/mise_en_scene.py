"""Mise en scène compacte d'un chapitre de longue : UNE ligne par plan, tout le reste (minutage, dessins, places, regards, visibilité,
bouches, montage) en est déduit. Un chapitre = un dossier avec minutage.json et 3_scene.py :

    from mise_en_scene import Film, pres, duo, epaule, fixe, va, objet
    import roles as RO
    f = Film(__file__, RO)
    def place(s, f): …construit le décor (import des modules Blender ICI)…; return {'lampe': (2.3, .6, 0)}      # places nommées en plus
    f.decor('A', place, places={'toi': (0, 0, 0)}, cast={'papa_j': dict(jeune=True)})
    P = f.plan
    P('A', 0, va((0, -6, 1.6), (0, -5, 1.6), (0, 0, 1.4), 24), hero='repos /smile @toi >cam')
    P('A', '0:savoir', pres('hero', d=1.5), hero='hausse /nervous ; [0:pourquoi] repos /shock')
    f.jouer()

    python 3_scene.py A sortie        rendu (variables de scene_main.py : FR, PLAN, PCT, ECH, DEBRUIT)
    python 3_scene.py --liste         plans, durées, rythme
    python 3_scene.py --montage NOM   écrit montage.json et affiche la demande .github/blender_scene.json
    VERIF=1 python 3_scene.py A x     sans rendu : têtes hors cadre, cachées par le décor ou par un autre perso, ou coupées pendant le plan

INSTANT : 12 = début de la réplique 12 (numéro dans TOUT le script) ; '12:mot' = quand ce mot est dit (12:mot#1 = la 2e fois) ;
'E12' = fin de la réplique ; +0.3 / -0.2 à la suite. Un plan coupe un peu avant l'instant donné (l'image devance la voix).
PERSO (texte, l'ordre des morceaux est libre, ce qui n'est pas redit ne change pas) : geste ou gauche|droite, /expression, +objet ou
+gauche|droite (- = rien), ~posture (droit, choc, saute, assis…), @place ou @(x,y) (posé là à la coupe) ou @a->b (marche), @a=>b (court),
>cible (perso, place, (x,y,z), cam = le spectateur, voisin = son voisin de groupe, g / d = vers la gauche / droite de l'image, dos = on le voit de dos). « ; [instant] » = la suite, en plein plan.
None = il n'est plus là. Un perso reste dans le décor d'un plan à l'autre tant qu'on ne l'enlève pas. Il parle tout seul quand la réplique est à lui
(nom avant « _ » : papa_j dit les répliques de papa). Un groupe (f.groupe) reçoit un texte, ou une liste distribuée à tour de rôle.
"""
import json, math, os, re, sys
from pathlib import Path

ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI)]
from temps_main import Temps

YEUX = 1.48   # hauteur des yeux d'une carte d'échelle 1
YEUX_ENFANT = 1.11   # corps d'enfant (build kid) : grosse tête, plus basse
ASSIS = .245   # de combien la tête descend quand le perso est assis
HANCHE = .37   # assis : hauteur du siège au-dessus du bas de la carte (une place d'assis = le dessus du siège)
COUPE = .25   # part de la tête qui peut sortir de l’image avant d’être un défaut (en dessous : gros plan voulu, seuls des cheveux dépassent)
LARGE = 1.25   # Bryan : « des gros zooms où on voit rien » → toutes les distances de caméra sont un peu plus grandes que l'instinct


# ---------------------------------------------------------------- caméras : chaque fonction rend (p0, p1, vise0, vise1, options)
def _az(a): a = math.radians(a); return math.sin(a), -math.cos(a)   # azimut 0 : la caméra est du côté -Y et regarde vers +Y ; 90 : du côté +X


def pres(qui, d=1.6, az=0, h=0.0, v=0.0, dx=0.0, av=.10, lens=35, tour=0.0, **k):
    """Un perso (ou un point) de face : caméra à d mètres, à la hauteur de ses yeux + h, visant ses yeux + v, qui s'approche de av et tourne de « tour » degrés."""
    def cam(f):
        P = isinstance(qui, str) and (f.dec, qui) in f.pistes; D, A = (d * LARGE, av * LARGE) if P else (d, av); x, y, z = f.oeil(qui); (a, b), (c, e) = _az(az), _az(az + tour); r = _az(az + 90); s = lambda u, w, q: (x + u * q + r[0] * dx, y + w * q + r[1] * dx, z + h); t = (x + r[0] * dx * .6, y + r[1] * dx * .6, z + v - (.10 if P else .06))
        return s(a, b, D), s(c, e, D - A), t, t, dict(lens=lens, qui=qui, **k)
    return cam


def duo(a, b, d=2.4, az=0, h=0.0, v=-.12, dx=0.0, av=.14, lens=32, tour=0.0, **k):
    """Deux persos (ou plus : a peut être une liste) ensemble, vus de l'azimut az."""
    def cam(f):
        P = [f.oeil(q) for q in ([a, b] if b else a)]; n = len(P); x, y, z = (sum(p[i] for p in P) / n for i in range(3)); (u, w), (c, e) = _az(az), _az(az + tour); r = _az(az + 90); k0 = max((p[0] - x) * u + (p[1] - y) * w for p in P)
        s = lambda g, i, q: (x + g * (q + k0) + r[0] * dx, y + i * (q + k0) + r[1] * dx, z + h); t = (x + r[0] * dx * .6, y + r[1] * dx * .6, z + v); return s(u, w, d * 1.12), s(c, e, d * 1.12 - av), t, t, dict(lens=lens, fstop=5.6, **k)
    return cam


def epaule(dos, sujet, cote=1, recul=1.55, ecart=1.0, h=.12, lens=32, v=-.05, av=.06, **k):
    """Par-dessus l'épaule de « dos » (en amorce, à droite si cote=1), « sujet » de face."""
    def cam(f):
        a, b = f.oeil(dos), f.oeil(sujet); ux, uy = b[0] - a[0], b[1] - a[1]; l = math.hypot(ux, uy); ux, uy = ux / l, uy / l; p = lambda q: (a[0] - ux * q - uy * ecart * cote, a[1] - uy * q + ux * ecart * cote, max(a[2], b[2]) + h)
        return p(recul), p(recul - av), (b[0], b[1], b[2] + v), (b[0], b[1], b[2] + v), dict(lens=lens, qui=sujet, amorce=dos, **k)
    return cam


def fixe(p, vise, lens=30, **k): return lambda f: (f.pt(p), f.pt(p), f.pt(vise), f.pt(vise), dict(dict(lens=lens, fstop=5.6), **k))
def va(p0, p1, vise, lens=28, vise2=None, **k): return lambda f: (f.pt(p0), f.pt(p1), f.pt(vise), f.pt(vise2 or vise), dict(dict(lens=lens, fstop=5.6), **k))


def objet(p, d=.8, az=0, el=20, lens=45, av=.08, h=0.0, tour=0.0, **k):
    """Gros plan d'un objet : vu de l'azimut az et de el degrés au-dessus."""
    def cam(f):
        x, y, z = f.pt(p); z += h; c, s = math.cos(math.radians(el)), math.sin(math.radians(el)); q = lambda a, r: (x + a[0] * r * c, y + a[1] * r * c, z + r * s); return q(_az(az), d), q(_az(az + tour), d - av), (x, y, z), (x, y, z), dict(dict(lens=lens, fstop=4), **k)
    return cam


# ---------------------------------------------------------------- texte d'un perso
def lire(txt):
    """'coucou /smile +pen @a->b >ines ~droit' → dict."""
    r = {}
    for m in txt.split():
        c, q = m[0], m[1:]
        if c == '/': r['expr'] = q
        elif c == '+': r['tient'] = [None if x in ('-', '') else x for x in (q.split('|') if '|' in q else ('-', q))]
        elif c == '~': r['jambes'] = q
        elif c == '@': g = re.match(r'(.+?)(->|=>)(.+)', q); r['place'] = (g[1], g[3], 1.9 if g[2] == '->' else 3.0) if g else q
        elif c == '>': r['vise'] = q
        elif '|' in m: r['geste'] = m.split('|')
        else: r['geste'] = m
    return r


class Film:
    def __init__(self, fichier, roles, avance=.06):
        self.dossier = Path(fichier).resolve().parent; self.m = Temps(fichier); M = json.load(open(self.dossier / 'minutage.json')); self.n0 = M.get('premiere', 0); self.RO = roles; self.av = avance; self.D = self.m.D; self.fps = self.m.FPS
        self.decors, self.plans, self.groupes, self.P, self.secousses, self.teintes = {}, [], {}, {}, {}, {}; self.inserts = []

    # ------------------------------------------------ temps
    def t(self, q, avance=0.0):
        """Instant d'un plan, d'un geste, d'un objet."""
        if isinstance(q, float): return q
        q = str(q); g = re.match(r'^(E?)(\d+)(?::(.+?))?(?:#(\d+))?([+-]\d*\.?\d+)?$', q); assert g, f'instant illisible : {q}'
        i = int(g[2]) - self.n0
        if i == len(self.m.L) and not g[1]: return self.D + self.av   # juste après la dernière réplique
        assert 0 <= i < len(self.m.L), f'{q} : réplique hors du chapitre'
        return max(0.0, (self.m.E[i] if g[1] else self.m.w(i, g[3], int(g[4] or 0)) if g[3] else self.m.T[i]) + float(g[5] or 0) - avance)

    # ------------------------------------------------ définition
    def decor(self, lettre, construire, places=None, cast=None, **rendu): self.decors[lettre] = dict(faire=construire, places=places or {}, cast=cast or {}, rendu=rendu)
    def teinte(self, dec, nom, cles):
        """La tête change de couleur : cles = [(instant, 'red' | 'pink' | 'pale' | 'green' | 'violet', force 0 à 1)…]."""
        self.teintes[(dec, nom)] = cles

    def insert(self, nom, a, b, fond=None):
        """Mains géantes de inserts_toi.js (chN/inserts/<nom>.json) entre deux instants, sur l'image floutée du plan en cours (ou de l'instant « fond », alors tenu : rien n'y bouge)."""
        self.inserts.append((nom, a, b, fond))

    def groupe(self, nom, membres, lettres=None): self.groupes[nom] = list(membres)

    def plan(self, dec, quand, cam, nom=None, secousse=None, **persos):
        t = 0.0 if not self.plans else round(self.t(quand, self.av) * self.fps) / self.fps; g = re.match(r'E?(\d+)', str(quand))[1]
        if not nom: k = sum(p['ligne'] == g for p in self.plans); nom = g + (chr(97 + k) if k < 26 else 'z' + chr(71 + k))
        if secousse: self.secousses[nom] = secousse
        self.plans.append(dict(t=t, dec=dec, nom=nom, ligne=g, cam=cam, persos=persos)); return nom

    # ------------------------------------------------ déroulé : états par perso
    def derouler(self):
        self.PLANS, self.DEB, self.FIN = self.m.plans([(p['t'], p['dec'], p['nom']) for p in self.plans])
        self.pistes = {}   # (décor, perso) → dict(geste, expr, tient, jambes, place, vise : listes [t, valeur], vu : [[a, b]])
        for p in self.plans:
            a, b, d = self.DEB[p['nom']], self.FIN[p['nom']], p['dec']; ordres = {}
            for q, txt in p['persos'].items():
                if q in self.groupes:
                    for i, n in enumerate(self.groupes[q]): ordres[n] = txt[i % len(txt)] if isinstance(txt, (list, tuple)) else txt
                else: ordres[q] = txt
            for n, txt in ordres.items():
                K = self.pistes.setdefault((d, n), dict(geste=[], expr=[], tient=[], jambes=[], place=[], vise=[], vu=[], la=False))
                if txt is None: K['la'] = False; continue
                K['la'] = True; M = re.split(r'\s*;\s*\[(.+?)\]\s*', txt); L = [(a, M[0])] + [(self.t(M[i]), M[i + 1]) for i in range(1, len(M), 2)]; assert all(a - .01 <= u < b for u, _ in L), (p['nom'], n, 'moment hors du plan', a, b, [u for u, _ in L])
                for i, (u, tx) in enumerate(L):
                    r = lire(tx); fin = L[i + 1][0] if i + 1 < len(L) else b
                    for c in ('geste', 'expr', 'tient', 'jambes', 'vise'):
                        if c in r: K[c].append([u, r[c]])
                    if 'place' in r: K['place'].append([u, r['place'] + (fin,) if isinstance(r['place'], tuple) else r['place']])
            for (dd, n), K in self.pistes.items():
                if dd == d and K['la']:
                    if K['vu'] and abs(K['vu'][-1][1] - a) < .001: K['vu'][-1][1] = b
                    else: K['vu'].append([a, b])
        return self

    def persos_json(self, dec, tmp):
        """Écrit les fichiers de cartes_toi.js : [json des persos, json de la foule (dessinée plus petit)]."""
        petits = {n for g in self.groupes.values() for n in g}; lots = ([], []); cast = self.decors[dec]['cast']
        for (d, n), K in self.pistes.items():
            if d != dec: continue
            k = dict(geste=[[0, 'repos']] + K['geste'], expr=[[0, 'neutral']] + K['expr'], tient_t=[[0, [None, None]]] + K['tient'], marche_t=[[u, v[3], v[2]] for u, v in K['place'] if isinstance(v, tuple)])
            J = [e for e in K['jambes'] if e[1] != 'assis']; k['mode_t'] = [[0, 'stand']] + [[u, 'sit' if v == 'assis' else 'stand'] for u, v in K['jambes']]
            if J: k['jambes'] = [[0, 'droit']] + J
            if not k['marche_t']: k['marche_t'] = [[-2, -1, 1]]
            if (d, n) in self.teintes: k['teinte'] = [[self.t(q), c, v] for q, c, v in self.teintes[(d, n)]]
            qui = n.split('_')[0]; k['parle'] = [[self.m.T[i] + .03, self.m.E[i] - .05] for i, l in enumerate(self.m.L) if l['who'] == qui and any(a - .5 < self.m.T[i] < b for a, b in K['vu'])]
            g = re.match(r'h(\d+)$', n); base = n.split('_')[0]; P = self.RO.habitant(int(g[1]), n, **k) if g else getattr(self.RO, base)(n, **{**cast.get(n, {}), **k}); lots[n in petits].append(P)
        out = []
        for i, l in enumerate(lots):
            if l: js = f'{tmp}/p_{dec}{"f" * i}.json'; self.RO.ecrire(js, l, self.D, echelle=1 if i else 2); out.append(js)
        return out

    # ------------------------------------------------ positions pendant la construction des caméras
    def pt(self, p):
        """Un point (x, y, z), une place nommée, ou un objet Blender."""
        if isinstance(p, str) and p[0] == '(': p = tuple(float(q) for q in p[1:-1].split(','))
        if isinstance(p, (tuple, list)): return tuple(p) if len(p) == 3 else (p[0], p[1], 0.0)
        if (self.dec, p) in self.pistes: return self.oeil(p)
        if p in self.lieux: return self.pt(self.lieux[p])
        g = re.match(r'(.+)\[(\d+)\]$', p); assert g and g[1] in self.lieux, f'place inconnue : {p}'; return self.pt(self.lieux[g[1]][int(g[2])])

    def echelle(self, n): g = re.match(r'h(\d+)$', n); return self.RO.TAILLE.get(n.split('_')[0], 1.0) if not g else self.RO.taille_habitant(int(g[1])) if hasattr(self.RO, 'taille_habitant') else 1.2

    def _lieu(self, n, v): return self.pt(self.lieux[v][self.rang.get(n, 0) % len(self.lieux[v])]) if isinstance(v, str) and v in self.lieux and self.lieux[v] and isinstance(self.lieux[v][0], (tuple, list)) else self.pt(self.lieux[v] if isinstance(v, str) and v in self.lieux else v)

    def pieds(self, n, t):
        """Bas de la carte à l'instant t ; assis : descendu pour que les hanches touchent le siège."""
        r = (0, 0, 0)
        for u, v in self.pistes[(self.dec, n)]['place']:
            if u > t + .001: break
            if isinstance(v, tuple): a, b = self._lieu(n, v[0]), self._lieu(n, v[1]); k = min(1, max(0, (t - u) / max(.01, v[3] - u))); r = tuple(a[i] + (b[i] - a[i]) * k for i in range(3))
            else: r = self._lieu(n, v)
        return (r[0], r[1], r[2] - HANCHE * self.echelle(n)) if self.assis(n, t) else r

    def assis(self, n, t): r = [v for u, v in self.pistes[(self.dec, n)]['jambes'] if u <= t + .001]; return bool(r) and r[-1] == 'assis'

    def yeux(self, n): return YEUX_ENFANT if getattr(self.RO, 'enfant', lambda _: False)(n) else YEUX

    def oeil(self, q):
        if isinstance(q, str) and (self.dec, q) in self.pistes:
            x, y, z = self.pieds(q, self.tc); return x, y, z + (self.yeux(q) - (ASSIS if self.assis(q, self.tc) else 0)) * self.echelle(q)
        return self.pt(q)

    # ------------------------------------------------ exécution
    def jouer(self):
        self.derouler(); a = sys.argv[1:]
        if a[:1] == ['--liste']: return self.liste()
        if a[:1] == ['--montage']: return self.montage(a[1])
        import bpy, cartes_toi, effets_toi as FX
        from scene_main import Scene
        cartes_toi.INCLINE_MAX = 14.0; m = self.m; m.plans([(p['t'], p['dec'], p['nom']) for p in self.plans]); tmp = f'/tmp/film_{self.dossier.parent.name}_{self.dossier.name}'; s = self.s = Scene(m, tmp, format=(1920, 1080)); self.dec = d = s.dec; D = self.decors[d]
        self.lieux = dict(D['places']); self.rang = {n: i for g in self.groupes.values() for i, n in enumerate(g)}; self.lieux.update(D['faire'](s, self) or {}); apres = self.lieux.pop('apres', None)
        noms = [n for (dd, n) in self.pistes if dd == d]
        for js in self.persos_json(d, tmp): s.cartes(js, {p['nom']: self.pieds(p['nom'], 0) for p in json.load(open(js))['persos']})
        for n in noms:
            ob = s.co(n); e = self.echelle(n); ob.scale = (e, e, e); K = self.pistes[(d, n)]; s.visible(n, K['vu'])
            inst = {u for u, _ in K['place']} | {v[3] - 1 / self.fps for _, v in K['place'] if isinstance(v, tuple)} | {u for u, _ in K['jambes']}
            for t in sorted(inst or {0}): ob.location = self.pieds(n, t); ob.keyframe_insert('location', frame=m.F(t))
            for fc in s.C._fcs(ob):   # à la coupe on se pose d'un coup ; en marche on avance à vitesse constante
                if fc.data_path != 'location': continue
                M = [m.F(u) for u, v in K['place'] if isinstance(v, tuple)]
                for kp in fc.keyframe_points: kp.interpolation = 'LINEAR' if round(kp.co.x) in M else 'CONSTANT'
        cams, self.infos = {}, {}
        for p in self.plans:
            if p['dec'] != d: continue
            self.tc = self.DEB[p['nom']] + .02; p0, p1, v0, v1, o = p['cam'](self); qui, am = o.pop('qui', None), o.pop('amorce', None); foc = s.co(qui) if isinstance(qui, str) and (d, qui) in self.pistes else None; cams[p['nom']] = (p0, v0); self.infos[p['nom']] = am
            if foc: o['focus'] = foc
            s.plan(p['nom'], p0, p1, v0, v1, **o)
        s.C.installer(); vise = {}
        for n in noms:
            V = []; K = self.pistes[(d, n)]; dernier = 'cam'
            for p in self.plans:
                if p['dec'] != d: continue
                a, b = self.DEB[p['nom']], self.FIN[p['nom']]; avant = [v for u, v in K['vise'] if u <= a + .001]; dernier = avant[-1] if avant else 'cam'
                V += [[u, self._cible(n, v, cams[p['nom']], u)] for u, v in [[a, dernier]] + [e for e in K['vise'] if a + .001 < e[0] < b]]
                V += [[u, 'marche'] for u, v in K['place'] if isinstance(v, tuple) and a - .001 <= u < b and not any(abs(e[0] - u) < .001 for e in K['vise'])]
            V.sort(key=lambda e: e[0]); vise[n] = [e for i, e in enumerate(V) if i + 1 == len(V) or V[i + 1][0] > e[0] + .001]
        if apres: apres()
        if os.environ.get('VERIF'): return self.verifier()
        s.rendre(vise, None)

    def _cible(self, n, v, cam, t):
        (px, py, pz), (vx, vy, vz) = cam
        if v == 'cam': return (px, py, pz)
        if (self.dec, v) in self.pistes: return v
        if v == 'voisin': i = self.rang[n] ^ 1; L = [m for g in self.groupes.values() if n in g for m in g]; return L[i] if i < len(L) else L[i - 2]
        if v in ('g', 'd', 'dos', 'gg', 'dd'):   # par rapport à l'image du plan
            x, y, z = self.pieds(n, t); ux, uy = px - x, py - y; l = math.hypot(ux, uy) or 1; ux, uy = ux / l, uy / l; h = z + self.yeux(n) * self.echelle(n)
            if v == 'dos': return (x - 9 * ux, y - 9 * uy, h)
            k = 1 if v[0] == 'd' else -1; f = .9 if len(v) == 1 else .1; return (x + 6 * (-uy * k + f * ux), y + 6 * (ux * k + f * uy), h)
        return self.pt(v)

    # ------------------------------------------------ contrôles et montage
    def verifier(self):
        """Avant tout rendu : chaque perso nommé dans un plan a la tête dans l'image, et rien ne la cache."""
        import bpy
        from bpy_extras.object_utils import world_to_camera_view as vue
        from mathutils import Vector
        sc = self.s.sc; faux = 0
        for p in self.plans:
            if p['dec'] != self.dec: continue
            a, b = self.DEB[p['nom']], self.FIN[p['nom']]; dits = {l['who'] for i, l in enumerate(self.m.L) if a < self.m.E[i] - .2 and b > self.m.T[i] + .2}; nommes = [n for n, x in p['persos'].items() if x is not None and n not in self.groupes and '*' not in x]
            for k in (.05, .5, .95):
                t = a + k * (b - a); sc.frame_set(self.m.F(t)); self.s.C.tourner(sc); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); cam = sc.camera; O = cam.matrix_world.translation; T = {}
                for n in [n for (d, n) in self.pistes if d == self.dec]:
                    ob = self.s.co(n)
                    if ob.hide_render: continue
                    c = ob.matrix_world @ Vector((0, 0, (self.yeux(n) - (ASSIS if self.assis(n, t) else 0)))); q = vue(sc, cam, c); T[n] = (q, c, (c - O).length)
                for n in nommes:
                    if n not in T: print('VERIF', p['nom'], n, 'absent'); faux += 1; continue
                    q, c, l = T[n]; e = self.echelle(n); r = .16 * e * cam.data.lens / 36 / max(.1, q.z); dos = n == self.infos.get(p['nom'])
                    if dos: continue
                    if q.z <= 0 or not (.02 < q.x < .98 and .03 < q.y < .99): print('VERIF', p['nom'], f'{k:.2f}', n, 'hors cadre', round(q.x, 2), round(q.y, 2), round(q.z, 1)); faux += 1; continue
                    v = (c - O).normalized(); o2 = O.copy(); reste = l - .25
                    for _ in range(30):
                        ok, h, _, _, ob, _ = sc.ray_cast(dg, o2, v, distance=max(.01, reste))
                        if not ok: break
                        if ob.name[:2] in ('c_', 'o_') or ob.hide_render or 'verre' in ob.name or 'vitre' in ob.name or 'vh_v' in ob.name: reste -= (h - o2).length + .01; o2 = h + v * .01; continue
                        print('VERIF', p['nom'], f'{k:.2f}', n, 'caché par', ob.name, round((h - O).length, 2)); faux += 1; break
                    for n2, (q2, c2, l2) in T.items():
                        if n2 != n and l2 < l - .02 and q2.z > 0:
                            r2 = .17 * self.echelle(n2) * cam.data.lens / 36 / max(.1, q2.z); dx, dy = abs(q2.x - q.x), (q.y - q2.y) * 9 / 16
                            if (math.hypot(dx, dy) < .75 * (r + r2)) or (dx < .6 * r2 and dy < 0 and n in dits): print('VERIF', p['nom'], f'{k:.2f}', n, 'derrière', n2); faux += 1
        faux += self.tetes_coupees()
        print('VERIF', self.dec, faux, 'défauts')

    def tetes_coupees(self, pas=3):
        """La tête reste dans l'image pendant TOUT le plan (1 image sur 3), pas seulement son centre à 3 instants. La place de la tête vient du
        dessin lui-même (posture, inclinaison). Idée du skill blender-camera-framing ; son outil prend la carte vide autour du dessin."""
        import bpy, subprocess
        from bpy_extras.object_utils import world_to_camera_view as vue
        from mathutils import Vector
        from scene_main import sans_decor
        sc, px = self.s.sc, self.s.C.px; faux = 0; L = []
        for p in self.plans:
            if p['dec'] != self.dec: continue
            noms = [n for n, x in p['persos'].items() if x is not None and n not in self.groupes and '*' not in x and n != self.infos.get(p['nom'])]; a, b = self.m.F(self.DEB[p['nom']]) + 1, self.m.F(self.FIN[p['nom']]) - 1
            if noms: L.append((p['nom'], noms, sorted({*range(a, b, pas), b})))
        T = {}
        for i, js in enumerate(self.s.js):
            o = f'{self.s.tmp}/tetes_{self.dec}{i}.json'; subprocess.run(['node', str(ICI / 'cartes_toi.js'), js, o], env=dict(os.environ, TETES='1', IMAGES=','.join(str(f) for f in sorted({f for _, _, F in L for f in F}))), check=True); T.update(json.load(open(o)))
        with sans_decor(sc, {}):
            for nom, noms, F in L:
                pire = {}
                for f in F:
                    sc.frame_set(f); self.s.C.tourner(sc); bpy.context.view_layer.update()
                    for n in noms:
                        ob, h = self.s.co(n), T.get(n, {}).get(str(f))
                        if ob.hide_render or not h: continue
                        q = [vue(sc, sc.camera, ob.matrix_world @ Vector((x * px, 0, (975 - y) * px))) for x in (-h[2], h[2]) for y in (h[1] - h[3], h[1] + h[3])]   # centrée : le côté où elle penche dépend du regard, pas encore connu
                        if min(v.z for v in q) < .05: continue
                        x0, x1, y0, y1 = min(v.x for v in q), max(v.x for v in q), min(v.y for v in q), max(v.y for v in q)
                        c = max((('en haut', (y1 - 1) / (y1 - y0)), ('en bas', -y0 / (y1 - y0)), ('à gauche', -x0 / (x1 - x0)), ('à droite', (x1 - 1) / (x1 - x0))), key=lambda e: e[1])
                        if c[1] > COUPE: d = pire.setdefault(n, [c, f, f]); d[0] = max(d[0], c, key=lambda e: e[1]); d[2] = f
                for n, (c, f0, f1) in pire.items():
                    print('VERIF', nom, n, f'tête coupée {c[0]}', f'{min(1, c[1]) * 100:.0f} %', f'de {(f0 - 1) / self.fps:.1f} à {(f1 - 1) / self.fps:.1f} s'); faux += 1
        return faux

    def liste(self):
        for t, s, n in self.PLANS: print(f'{t:7.2f} {self.FIN[n] - t:5.2f} {s} {n}')
        d = [self.FIN[n] - t for t, s, n in self.PLANS]; print(f'{len(d)} plans, {self.D:.0f} s, {60 * len(d) / self.D:.0f} plans/min, le plus long {max(d):.1f}, le plus court {min(d):.2f}')

    def montage(self, nom):
        plans, rendus = [], {}; fps = self.fps
        for t0, s, n in self.PLANS:
            p = {'src': 'rendus/' + s, 'de': round(t0, 5), 'duree': round(self.FIN[n] - t0, 5)}
            if n in self.secousses: p['secousse'] = self.secousses[n]
            plans.append(p); a, b = int(t0 * fps + 1e-6) + 1, int((self.FIN[n] - 1e-4) * fps) + 1; v = rendus.setdefault(s, [])
            if v and a <= v[-1][1] + 1: v[-1][1] = max(b, v[-1][1])
            else: v.append([a, b])
        for q, a, b, fond in self.inserts:   # le plan couvert est coupé en deux, le gros plan de main passe au milieu
            im = lambda t: round((self.t(t) - self.av) * fps) / fps
            a, b = im(a), im(b); u = 0.; out = []; assert (self.dossier / f'inserts/{q}.json').exists(), q
            for p in plans:
                v = u + p['duree']; x, y = max(a, u), min(b, v)
                if y - x < .02: out.append(p)
                else:
                    if x - u > .02: out.append({**p, 'duree': round(x - u, 5)})
                    if abs(x - a) < .02: de = p['de'] + x - u; out.append({'src': p['src'], 'de': round(de, 5), 'duree': round(b - a, 5), 'insert': 'rendus/inserts/' + q, 'flou': 26, **({'src': 'rendus/' + max((z for z in self.PLANS if z[0] <= im(fond) + 1e-6), key=lambda z: z[0])[1], 'de': round(im(fond), 5), 'fige': True} if fond else {})})
                    if v - y > .02: out.append({**p, 'de': round(p['de'] + y - u, 5), 'duree': round(v - y, 5)})
                u = v
            plans = out
        json.dump({'fps': fps, 'taille': [1920, 1080], 'finition': {'halo': .05, 'sat': 1.08, 'contraste': .12, 'net': .4}, 'plans': plans, 'habillage': []}, open(self.dossier / 'montage.json', 'w'), ensure_ascii=False, indent=1)
        print(json.dumps({'name': nom, 'dossier': str(self.dossier.relative_to(ICI.parents[1])), 'rendus': rendus, 'chunks': 20, 'montage': 'montage.json', 'ech': 5, 'debruit': 'FAST'}))
