# Short « Combien de SOUVENIRS de toi il reste à ton PAPI ? » (9:16) : S = salon, P = salon, porte ouverte sur Léa, G = l'étang du souvenir.
# L'idée se voit sans le son : « 3 souvenirs » en rouge au-dessus de Papi, et derrière lui les photos du mur qui s'effacent.
# Usage : FR=1,2,… python 3_scene.py S|P|G <sortie>   (essais : PLAN=a0,e3:.9 PCT=50)
import os, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI.parents[1]), str(ICI)]
import temps
from temps import D, DEB as R, E, F, FIN, FPS, T, w
import cartes_toi
import decor_papi as DP
import effets_toi as FX
from chiffres_toi import ORANGE, ROUGE, VERT, Chiffres, roule
from scene_main import Scene
s = Scene(temps, '/tmp/pap'); S, co = s.plan, s.co; JS = f'/tmp/pap/p_{s.dec}.json'; F0, TA = 1.42, 1.16   # hauteur des visages : debout, assis
CH = lambda: Chiffres(s.sc, s.C, s.repo, dossier=f'/tmp/pap/ch_{s.dec}', couleur=lambda n: ROUGE if n < 10 else ORANGE if n < 100 else VERT, avance=.3)
PA, HD, HC, HA = (0, 1.24, 0), (-.74, .90, 0), (-1.06, .90, 0), (-.86, .92, 0); TROIS = (4, 6, 9); cartes_toi.INCLINE_MAX = 12.0
def pres(n, ob, p, dx, d0, d1, dz=0., z=None, lens=28, vx=0.):
    """Gros plan : caméra devant p, décalée de dx, qui avance de d0 à d1 ; dz = hauteur visée au-dessus du visage."""
    h = z or F0; S(n, (p[0] + dx, p[1] - d0, h + .02), (p[0] + dx * .85, p[1] - d1, h + .02), (p[0] + vx, p[1], h + dz), lens=lens, focus=co(ob))
class Mur:
    """Les photos du mur : allume(t, quelles) change d'un coup (à une coupe), part(t, i) / vient(t, i) en fondu."""
    def __init__(self, P): self.P = P; self.v = {i: None for i in range(10)}
    def met(self, t, i, v, dure):
        if self.v[i] != v: DP.efface(self.P, FPS, i, t, v, dure); self.v[i] = v
    def allume(self, t, quelles):   # change pile à la 1re image du plan : une image trop tôt, on voit un éclair juste avant la coupe
        for i in range(10):
            v = int(i in quelles)
            if self.v[i] is None: self.P['photos'][i].default_value = v; self.P['photos'][i].keyframe_insert('default_value', frame=1); self.v[i] = v
            else: self.met(t - 1 / FPS, i, v, .01)
    def part(self, t, *ii, pas=.12, dure=.3): [self.met(t + pas * k, i, 0, dure) for k, i in enumerate(ii)]
    def vient(self, t, *ii, pas=.08, dure=.2): [self.met(t + pas * k, i, 1, dure) for k, i in enumerate(ii)]

if s.dec == 'S':
    P = DP.salon(s.sc); DP.lumiere(s.sc); DP.pouf((-.86, 1.36, 0)); M = Mur(P); TOUT = range(10)
    s.cartes(JS, {'papi': PA, 'hero': HD, 'assis': HA})
    s.placer('hero', [(0, HC), (R['b1'], HD), (R['e3'], HC)])   # en gros plan il est plus à gauche : Papi ne dépasse pas dans l'image
    s.visible('hero', [(R['a1'], R['a2']), (R['c3'], R['c4']), (R['e1'], R['h1'])]); s.visible('assis', [(R['h1'], R['k3']), (R['k4'], R['z'])])
    M.allume(.1, TROIS); M.allume(R['a2'], TOUT); M.part(R['a2'] + .10, 5, 1, 8, 0, 3, 7, 2, pas=.11); M.allume(R['a3'], TROIS); M.allume(R['b1'], TOUT)
    M.part(R['c4'] + .05, 5, 1, pas=.2); M.part(R['d1'] + .05, 8, 0, 3, 7, 2, pas=.14); M.part(R['f1'] + .06, 9)
    M.vient(R['j1'], 9, 5); M.vient(R['j2'], 1, 3, 7); M.vient(R['j3'], 0, 2, 8); M.allume(R['k3'], (4, 6)); M.allume(R['k4'], TOUT); M.allume(R['z'], TROIS)
    BOUCLE = dict(lens=26, focus=co('papi'))   # 1re et dernière image : même cadre
    S('a0', (.06, 1.42 - 1.80, 1.36), (.04, 1.42 - 1.62, 1.36), (0, 1.42, TA + .30), **BOUCLE)
    pres('a1', 'hero', HC, .16, 1.62, 1.46, .02)
    S('a2', (-.95, 1.10, 1.98), (.25, 1.10, 2.00), (-.95, 2.7, 2.06), (.25, 2.7, 2.06), lens=24, fstop=8)
    S('a3', (.30, -.45, 1.36), (.26, -.25, 1.36), (.0, 1.42, TA + .32), lens=26, focus=co('papi'))
    pres('a4', 'papi', PA, -.12, 1.30, 1.18, .02, TA)
    S('b1', (.0, -1.30, 1.40), (.0, -1.05, 1.42), (-.02, 1.42, 1.42), lens=25, fstop=8)
    pres('b2', 'papi', PA, .14, 1.70, 1.52, .30, TA)
    S('c1', (-.10, -.45, 1.34), (-.08, -.25, 1.34), (.02, 1.42, TA + .28), lens=26, focus=co('papi'))
    pres('c2', 'papi', PA, .16, 1.42, 1.30, .02, TA)
    S('c3', (-.34, -1.10, 1.46), (-.36, -.90, 1.46), (-.38, 1.1, 1.24), lens=25, fstop=8)
    pres('c4', 'papi', PA, -.14, 1.75, 1.66, .30, TA)
    S('d1', (.02, -1.00, 1.50), (.0, -.75, 1.52), (.0, 1.42, 1.52), lens=25, fstop=8)
    pres('d2', 'papi', PA, .10, 1.75, 1.50, .30, TA)
    S('e1', (-.32, -1.25, 1.44), (-.33, -1.05, 1.44), (-.34, 1.1, 1.26), lens=25, fstop=8)
    pres('e2', 'papi', PA, .14, 1.45, 1.32, .02, TA)
    pres('e3', 'hero', HC, .16, 1.62, 1.44, .02)
    pres('f1', 'papi', PA, .06, 1.85, 1.75, .32, TA)
    pres('g1', 'hero', HC, .20, 1.60, 1.34, .02, vx=.05)
    S('h1', (-.36, -1.20, 1.30), (-.36, -1.00, 1.28), (-.38, 1.2, 1.10), lens=25, fstop=8)
    pres('h2', 'papi', PA, -.12, 1.45, 1.30, -.12, TA)
    pres('i1', 'papi', PA, .12, 1.62, 1.44, .06, TA)
    S('j1', (-.34, -1.30, 1.40), (-.34, -1.24, 1.40), (-.36, 1.2, 1.32), lens=25, fstop=8)
    pres('j2', 'papi', PA, -.12, 1.80, 1.62, .32, TA)
    S('j3', (-.34, -1.75, 1.46), (-.34, -1.35, 1.46), (-.36, 1.2, 1.40), lens=25, fstop=8)
    pres('k1', 'assis', HA, -.10, 1.55, 1.34, .02, TA, vx=-.16)
    S('k2', (.30, 1.10, 2.00), (-1.15, 1.10, 1.98), (.30, 2.7, 2.06), (-1.15, 2.7, 2.04), lens=24, fstop=8)
    S('k3', (.05, -1.10, 1.44), (.03, -1.45, 1.46), (-.10, 1.42, 1.24), lens=25, fstop=8)
    S('k4', (-.36, -1.05, 1.32), (-.36, -.85, 1.30), (-.38, 1.2, 1.14), lens=25, fstop=8)
    pres('l1', 'papi', PA, -.14, 1.50, 1.36, .02, TA)
    S('l2', (-.32, -1.25, 1.36), (-.34, -.95, 1.32), (-.36, 1.2, 1.18), lens=25, fstop=8)
    S('v1', (-.34, -1.60, 1.42), (-.34, -1.35, 1.42), (-.36, 1.2, 1.34), lens=25, fstop=8)
    S('z', (.10, 1.42 - 2.00, 1.38), (.06, 1.42 - 1.80, 1.36), (0, 1.42, TA + .30), **BOUCLE)
    X = CH(); s.C.installer(); tr = w(4, 'trois') - .06
    X.poser('papi', [(0, '3'), (R['b1'], '1000'), *roule(R['c4'] + .05, R['d1'], 1000, 700, pas=.05), *roule(R['d1'] + .05, tr - .05, 700, 9, pas=.06), (tr, '3'), (R['f1'] + .04, '2'), (R['j1'], '10'), (R['j2'], '50'), (R['j3'], '100'), (R['k3'], '20'), *roule(R['v1'] + .15, R['v1'] + .9, 20, 100, pas=.05), (R['z'], '3')], haut=80, fois='souvenirs',
            plages=[(0, R['a1']), (R['a3'], R['a4']), (R['b1'], R['c2']), (R['c4'], R['e1']), (R['f1'], R['g1']), (R['j1'], R['k1']), (R['v1'], D)], pulse=[(0, FIN['a0']), (tr, R['e1']), (R['z'], D)])
    VISE = {'papi': [[0, (-.7, -.4, .9)], [R['a3'], (.7, -.2, .8)], [R['a4'], (-.3, -.6, 1.1)], [R['b1'], (-.5, -.6, 1.2)], [R['c4'], (-.4, .1, .7)], [R['d1'], (.6, -.3, .8)], [R['e1'], 'hero'], [R['f1'], (.7, -.2, .8)], [R['h1'], (-.5, .5, .8)], [R['i1'], 'assis'], [R['k3'], (1.8, .4, 1.1)], [R['k4'], 'assis'], [R['v1'], 'assis'], [R['z'], (-.7, -.4, .9)]],
            'hero': [[0, (.1, -.4, 1.3)], [R['b1'], (-1.4, -.4, 1.1)], [R['e1'], 'papi']], 'assis': [[0, 'papi'], [R['k1'], (.6, -.3, 1.1)], [R['k4'], 'papi']]}

if s.dec == 'P':
    P = DP.salon(s.sc, ouverte=True); DP.lumiere(s.sc); DP.pouf((-.86, 1.36, 0)); M = Mur(P); LE, HP = (P['porte'][0], 2.10, 0), (.86, .84, 0)
    s.cartes(JS, {'papi': PA, 'hero': HP, 'lea': LE})
    s.visible('hero', [(R['m2'], R['m3']), (R['n1'], R['n0']), (R['p1'], R['v2'])]); s.visible('lea', [(0, R['n1']), (R['n2'], D)])
    M.allume(.1, range(10)); M.part(R['n2'] + .15, 8, 7, 5, 1, 3, pas=.18); M.part(R['n3'] + .02, 0, 2, 9, pas=.12)
    pres('m1', 'lea', LE, -.16, 1.75, 1.55, .0)
    S('m2', (1.22, -1.40, 1.46), (1.24, -1.15, 1.46), (1.30, 1.6, 1.32), lens=25, fstop=8)
    pres('m3', 'papi', PA, .12, 1.45, 1.38, .02, TA)
    pres('n1', 'hero', HP, -.14, 1.55, 1.42, .04)
    S('n0', (1.36, 1.55, 2.30), (1.38, 1.80, 2.36), (1.40, 2.7, 2.42), lens=30, fstop=8)
    pres('n2', 'papi', PA, .12, 1.95, 1.75, .32, TA)
    S('n3', (-.70, 1.05, 1.98), (-1.05, 1.05, 1.98), (-.70, 2.7, 2.04), (-1.05, 2.7, 2.04), lens=24, fstop=8)
    pres('n4', 'papi', PA, -.12, 1.75, 1.60, .30, TA)
    pres('o1', 'papi', PA, .14, 1.50, 1.38, .02, TA)
    S('o2', (.36, -1.35, 1.40), (.32, -1.10, 1.38), (.0, 1.42, 1.34), lens=25, fstop=8)
    pres('o3', 'papi', PA, -.10, 1.40, 1.18, .02, TA)
    S('p1', (.86, -2.35, 1.52), (.86, -2.05, 1.50), (.86, 1.4, 1.30), lens=25, fstop=8)
    S('v2', (1.42, -.95, 1.46), (1.46, -.65, 1.46), (1.52, 2.0, 1.34), lens=25, fstop=8)
    X = CH(); s.C.installer()
    X.poser('papi', [(0, '100'), *roule(R['n2'] + .15, R['n3'], 100, 50, pas=.07), *roule(R['n3'] + .1, R['n4'] - .06, 50, 21, pas=.07), (R['n4'], '20')], haut=80, fois='souvenirs', plages=[(R['m2'], R['m3']), (R['n2'], R['o1']), (R['o2'], R['o3']), (R['p1'], D)], pulse=[(R['n4'], FIN['n4'])])
    VISE = {'papi': [[0, 'lea'], [R['n2'], (-.5, -.3, .8)], [R['o1'], (.9, -.1, 1.4)], [R['o3'], (-.3, -.5, .7)], [R['p1'], 'hero']], 'hero': [[0, 'lea'], [R['n1'], (1.9, 1.2, 2.3)], [R['p1'], 'papi'], [R['p1'] + .7, 'lea']], 'lea': [[0, (.9, -.2, 1.4)]]}

if s.dec == 'G':
    from cartes_toi import Cartes
    P = DP.etang(s.sc); DP.lumiere(s.sc, 'etang'); DP.velo((.46, .30, .10), .0, 1.0); k = .72; EAU = (0, 3.95, -.60)
    PG, V, Q = (-.52, .62, .12), (.44, .42, .14), (.34, 2.55, .16)
    s.cartes(JS, {'papi': PG, 'petit': V}); ob = co('petit'); ob.scale = (k, k, k); pl = w(8, 'plouf') - .02; s.placer('papi', [(0, PG), (R['p2'], (-.32, 2.65, .16))])
    cles = [(0, V, 'C'), (R['h4'], (.0, 1.75, .16), 'L'), (R['h5'], (0, 2.95, .16), 'L'), (R['h5'] + .5 * (pl - R['h5']), (0, 3.75, .95), 'L'), (pl, (0, 4.35, -.55), 'C'), (R['i2'], EAU, 'C'), (R['p2'], Q, 'C')]
    for t, p, _ in cles: ob.location = p; ob.keyframe_insert('location', frame=F(t))
    for fc in Cartes._fcs(ob):
        if fc.data_path == 'location':
            for q, c in zip(fc.keyframe_points, cles): q.interpolation = 'LINEAR' if c[2] == 'L' else 'CONSTANT'
    s.visible('petit', [(0, pl), (R['i2'], D)]); s.visible('papi', [(0, R['h4']), (R['p2'], D)])
    FX.gouttelettes(s.sc, FPS, pl - .04, (0, 4.25, .05), n=130, r=.085, dur=.85, portee=1.15, coul='#e4f6ff', graine=3); FX.gouttelettes(s.sc, FPS, pl, (0, 4.15, .0), n=90, r=.12, dur=.42, portee=.75, coul='#ffffff', graine=5)
    g = DP.grenouille((0, 0, 0), .95)
    for t, p in ((0, (0, 0, -9)), (R['i2'], (EAU[0], EAU[1] - .02, EAU[2] + k * 1.57)), (R['p2'], (Q[0], Q[1] - .02, Q[2] + k * 1.57))): g.location = p; g.keyframe_insert('location', frame=F(t))
    for fc in Cartes._fcs(g):
        for q in fc.keyframe_points: q.interpolation = 'CONSTANT'
    S('h3', (.0, -1.75, 1.10), (.02, -1.50, 1.08), (.02, .6, .98), lens=25, fstop=8)
    S('h4', (.55, -.15, 1.35), (.40, .25, 1.30), (.0, 2.6, .85), lens=25, fstop=8)
    S('h5', (.50, .85, 1.15), (.42, 1.10, 1.12), (.0, 4.0, .62), lens=24, fstop=8)
    S('i2', (.10, 2.45, .62), (.06, 2.62, .60), (0, 3.95, .52), lens=26, focus=co('petit'))
    S('p2', (.05, .20, 1.30), (.02, .55, 1.30), (.0, 2.6, 1.10), lens=25, fstop=8)
    X = None; s.C.installer(); VISE = {'papi': [[0, 'petit']], 'petit': [[0, (.6, -.8, 1.0)], [R['h4'], (.4, 6, 1.0)], [R['i2'], (.4, 2.0, .6)], [R['p2'], 'papi']]}

s.rendre(VISE, X)
