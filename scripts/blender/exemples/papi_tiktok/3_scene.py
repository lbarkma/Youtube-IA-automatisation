# TikTok « Combien de SOUVENIRS de toi il reste à ton PAPI ? », version longue (9:16) : S = salon, P = salon, porte ouverte sur la neige, G = l'étang.
# Les indices se voient avant la révélation : Papi écrit sous chaque photo (e), et son chiffre baisse même quand tu ne viens plus (j).
# Usage : FR=1,2,… python 3_scene.py S|P|G <sortie>   (essais : PLAN=a0,e3:.9 PCT=50)
import os, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI.parents[1]), str(ICI)]
import bpy
import temps
from temps import D, DEB as R, E, F, FIN, FPS, T, w
import cartes_toi
import decor_papi as DP
import ecrans
import effets_toi as FX
from chiffres_toi import ORANGE, ROUGE, VERT, Chiffres, roule
from scene_main import Scene
s = Scene(temps, '/tmp/papt'); S, co = s.plan, s.co; JS, JA = f'/tmp/papt/p_{s.dec}.json', f'/tmp/papt/a_{s.dec}.json'; F0, TA = 1.42, 1.16   # hauteur des visages : debout, assis
CH = lambda: Chiffres(s.sc, s.C, s.repo, dossier=f'/tmp/papt/ch_{s.dec}', couleur=lambda n: ROUGE if n <= 10 else ORANGE if n <= 100 else VERT, avance=.3)
PA, HD, HC, HA = (0, 1.24, 0), (-.74, .90, 0), (-1.06, .90, 0), (-.86, .92, 0); POUF, SOL, KC = (-.86, 1.34, .37), (.31, .95, 0), .72; NEE, ETANG = 9, 3; cartes_toi.INCLINE_MAX = 12.0
def pres(n, ob, p, dx, d0, d1, dz=0., z=None, lens=28, vx=0.):
    """Gros plan : caméra devant p, décalée de dx, qui avance de d0 à d1 ; dz = hauteur visée au-dessus du visage."""
    h = z or F0; S(n, (p[0] + dx, p[1] - d0, h + .02), (p[0] + dx * .85, p[1] - d1, h + .02), (p[0] + vx, p[1], h + dz), lens=lens, focus=co(ob))
def chat(n, p, dx, d0, d1, dz=0., lens=28): h = p[2] + .32 * KC / .72; S(n, (p[0] + dx, p[1] - d0, h + .10), (p[0] + dx * .8, p[1] - d1, h + .08), (p[0], p[1], h + dz), lens=lens, focus=co('chat'))
def poser_chat(cles): s.animaux(JA, {'chat': cles[0][1]}); ob = co('chat'); ob['tete'] = (545, 770); ob.scale = (KC,) * 3; s.placer('chat', cles)
class Mur:
    """Les photos du mur : allume(t, quelles) change d'un coup (à une coupe), part(t, i) / vient(t, i) en fondu."""
    def __init__(self, P):
        self.P = P; self.v = {i: None for i in range(10)}
        for i, p in ((NEE, ecrans.naissance()), (ETANG, DP.photo(2)), (2, DP.photo(3)), (7, DP.photo(9))):   # la naissance au centre, l'étang juste à côté
            tx = [n for n in bpy.data.objects[f'photo{i}'].data.materials[0].node_tree.nodes if n.type == 'TEX_IMAGE']; tx[0].image = bpy.data.images.load(p); tx[1].image = bpy.data.images.load(DP._fantome(p))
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
    s.cartes(JS, {'papi': PA, 'hero': HC, 'assis': HA}); poser_chat([(0, POUF), (R['c1'], SOL), (R['i2'], POUF), (R['r1'], SOL)])
    s.placer('hero', [(0, HC), (R['h2'], HC), (R['h4'], HD), (R['h5'], HC)])
    s.placer('papi', [(0, PA), (R['i3'], (0, 1.02, 0)), (R['i4'], PA)])   # i3 vu de biais : un pas devant, sinon l'accoudoir traverse l'album
    s.visible('hero', [(R['a1'], R['a2']), (R['g1'], R['g3']), (R['h2'], R['h5']), (R['o1'], R['o2']), (R['p2'], R['p3']), (R['p4'], R['q1']), (R['q5'], R['r1'])])
    s.visible('assis', [(R['c1'], R['f3']), (R['r1'], D)]); s.visible('chat', [(R['b1'], R['g1']), (R['i2'], R['o1']), (R['r1'], D)])
    M.allume(.1, (NEE,)); M.allume(R['a2'], TOUT); M.part(R['a2'] + .08, 5, 1, 8, 0, 7, 2, 3, 4, 6, pas=.08); M.allume(R['a3'], (NEE,)); M.allume(R['b1'], TOUT)
    M.part(R['f2'] + .06, 5, 1, 8, 7, pas=.16); M.part(R['f4'], 0, 2); M.part(R['g4'] + .1, 6); M.part(R['j3'] + .1, 4, 3, pas=.45, dure=.4); M.allume(R['o1'], (NEE,)); M.vient(R['u2'] + .12, ETANG, dure=.3)
    # a : l'idée en trois secondes, sans le son
    S('a0', (.06, 1.42 - 1.80, 1.36), (.04, 1.42 - 1.62, 1.36), (0, 1.42, TA + .30), lens=26, focus=co('papi'))
    pres('a1', 'hero', HC, .16, 1.62, 1.46, .02)
    S('a2', (-.95, 1.10, 1.98), (.05, 1.10, 2.00), (-.95, 2.7, 2.06), (.05, 2.7, 2.06), lens=24, fstop=8)
    S('a3', (.30, -.45, 1.36), (.26, -.25, 1.36), (.0, 1.42, TA + .32), lens=26, focus=co('papi'))
    pres('a4', 'papi', PA, -.12, 1.30, 1.18, .02, TA)
    S('b1', (-.20, -1.10, 1.36), (-.22, -.88, 1.36), (-.24, 1.42, 1.32), lens=25, fstop=8)
    chat('b2', POUF, .16, 1.30, 1.05, .10)
    chat('b3', POUF, -.12, .86, .74, .02)
    # c à f : les dimanches ; il écrit, il cache, son chiffre baisse
    S('c1', (-.32, -1.35, 1.36), (-.33, -1.05, 1.34), (-.34, 1.1, 1.18), lens=25, fstop=8)
    pres('c2', 'papi', PA, .14, 1.62, 1.44, .04, TA)
    pres('e1', 'papi', PA, -.16, 1.72, 1.56, -.16, TA, vx=-.16)
    S('e2', (-.36, -1.00, 1.34), (-.37, -.82, 1.32), (-.38, 1.2, 1.10), lens=25, fstop=8)
    pres('e3', 'papi', PA, .16, 1.50, 1.36, -.06, TA)
    S('f1', (-.32, -1.45, 1.42), (-.33, -1.25, 1.42), (-.34, 1.1, 1.30), lens=25, fstop=8)
    S('f2', (.45, 1.10, 2.00), (-.75, 1.10, 1.98), (.45, 2.7, 2.06), (-.75, 2.7, 2.04), lens=24, fstop=8)
    pres('f3', 'papi', PA, .12, 1.95, 1.85, .32, TA)
    pres('f4', 'papi', PA, -.14, 1.80, 1.72, .30, TA)
    pres('f5', 'papi', PA, .06, 1.62, 1.46, .30, TA)
    pres('g1', 'hero', HC, .18, 1.62, 1.50, .02)
    pres('g2', 'hero', HC, -.10, 1.38, 1.22, .02)
    pres('g3', 'papi', PA, .10, 1.78, 1.66, .30, TA)
    pres('g4', 'papi', PA, -.12, 1.66, 1.52, .28, TA)
    # h : la phrase qui fait mal
    pres('h1', 'papi', PA, -.10, 1.80, 1.62, -.10, TA, vx=-.24)
    pres('h2', 'hero', HC, .14, 1.48, 1.40, .02)
    pres('h3', 'hero', HC, -.12, 1.32, 1.20, .02)
    S('h4', (-.32, -1.30, 1.44), (-.33, -1.20, 1.44), (-.34, 1.1, 1.24), lens=25, fstop=8)
    pres('h5', 'papi', PA, -.10, 1.44, 1.26, .0, TA)
    S('i2', (1.62, -.60, 1.36), (1.62, -.45, 1.36), (1.76, 2.7, 1.16), lens=26, fstop=8)
    S('i3', (-.62, -1.20, 1.16), (-.60, -.95, 1.12), (-.46, 1.5, .96), lens=26, fstop=8)
    # j : il est seul, et le chiffre baisse quand même
    S('j1', (-.36, -1.35, 1.36), (-.36, -1.12, 1.34), (-.36, 1.2, 1.22), lens=25, fstop=8)
    pres('j2', 'papi', PA, .12, 1.85, 1.68, .30, TA)
    S('j3', (-.10, -1.55, 1.50), (-.14, -1.95, 1.54), (-.20, 1.3, 1.34), lens=25, fstop=8)
    # o à q : l'album
    pres('o1', 'hero', HC, .16, 1.80, 1.62, -.20, vx=.18)
    pres('p1', 'papi', PA, -.06, 1.80, 1.52, -.16, TA, vx=-.16)
    pres('p2', 'hero', HC, .12, 1.45, 1.30, .0)
    pres('p4', 'hero', HC, -.08, 1.28, 1.08, .02)
    S('q3', (.34, -.55, 1.38), (.28, -.25, 1.36), (.0, 1.42, TA + .30), lens=26, focus=co('papi'))
    pres('q5', 'hero', HC, .10, 1.40, 1.22, .02)
    # r à z : tu lui racontes
    S('r1', (-.36, -1.25, 1.32), (-.36, -1.00, 1.28), (-.36, 1.2, 1.12), lens=25, fstop=8)
    pres('r2', 'papi', PA, .14, 1.48, 1.38, .02, TA)
    pres('r4', 'assis', HA, -.12, 1.62, 1.46, .04, TA)
    pres('s1', 'papi', PA, -.12, 1.55, 1.42, .04, TA)
    S('s2', (-.30, -1.45, 1.36), (-.32, -1.10, 1.32), (-.34, 1.2, 1.14), lens=25, fstop=8)
    pres('s3', 'papi', PA, .12, 1.45, 1.24, .02, TA)
    pres('t1', 'assis', HA, -.12, 1.50, 1.36, .02, TA)
    pres('t2', 'assis', HA, .10, 1.28, 1.16, .02, TA)
    S('t3', (-.20, -1.30, 1.34), (-.22, -1.12, 1.34), (-.26, 1.2, 1.18), lens=25, fstop=8)
    pres('u1', 'papi', PA, .10, 1.76, 1.62, .30, TA)
    S('u2', (-.84, 1.45, 2.06), (-.84, 1.62, 2.04), (-.83, 2.7, 1.84), lens=26, fstop=8)
    S('z', (-.34, -1.30, 1.44), (-.34, -1.00, 1.42), (-.36, 1.2, 1.32), lens=25, fstop=8)
    X = CH(); s.C.installer()
    X.poser('papi', [(0, '1'), (R['b1'], '1000'), *roule(R['f1'] + .3, R['f3'] - .1, 1000, 640, pas=.06), (R['f3'], '600'), (R['f4'], '100'), (R['f5'], '10'), (R['g4'] + .3, '9'), *roule(R['j2'] + .15, R['j2'] + .75, 9, 6, pas=.18), (R['j3'], '5'), (R['j3'] + .35, '3'), (R['j3'] + .8, '2'), (R['o1'], '1'), (R['u1'] + .3, '2')], haut=80, fois='souvenirs',
            plages=[(0, R['a1']), (R['a3'], R['a4']), (R['b1'], R['b2']), (R['f1'], R['f2']), (R['f3'], R['g1']), (R['g3'], R['h1']), (R['j1'], R['o1']), (R['q3'], R['q4']), (R['u1'], D)], pulse=[(0, FIN['a0']), (R['f5'], R['g1']), (R['q3'], R['q4'])])
    X.poser('chat', [(0, '0')], haut=505, fois='souvenirs', plages=[(R['b1'], R['b3'])], taille=.72)
    VISE = {'papi': [[0, (-.7, -.4, .9)], [R['a3'], (.7, -.2, .8)], [R['a4'], (-.3, -.6, 1.1)], [R['b1'], (-.5, -.6, 1.2)], [R['c1'], 'assis'], [R['e1'], (-.10, .4, .75)], [R['e3'], 'assis'], [R['f3'], (-.5, -.4, 1.2)], [R['f5'], (.5, -.3, 1.7)], [R['g3'], (-.6, -.4, 1.2)], [R['g4'] + .3, (.5, -.2, .8)], [R['h1'], (-1.0, -.1, 1.4)], [R['h5'] + .3, (-.2, .3, .6)],
                     [R['j1'], (-.1, .4, .7)], [R['j2'], (1.8, .2, 1.2)], [R['j3'], (-.86, 1.0, .7)], [R['p1'], (-.10, .4, .75)], [R['q3'], (1.8, .4, 1.1)], [R['r1'], 'assis'], [R['s1'], (-.6, -.3, 1.2)], [R['s2'], 'assis'], [R['u1'], (-.6, -.2, 1.2)], [R['z'], 'assis']],
            'hero': [[0, (.1, -.4, 1.3)], [R['g1'], 'papi'], [R['o1'], (-.9, .2, .6)], [R['p2'], 'papi']], 'assis': [[0, 'papi']]}

if s.dec == 'P':
    P = DP.salon(s.sc, ouverte=True); DP.lumiere(s.sc); DP.pouf((-.86, 1.36, 0)); M = Mur(P); LE, HP, DEH = (1.70, 2.06, 0), (.86, .84, 0), (30.0, 0, 0)
    s.cartes(JS, {'papi': PA, 'hero': LE}); poser_chat([(0, POUF)]); s.placer('hero', [(0, (1.50, 1.75, 0)), (R['i4'], DEH), (R['k1'], LE), (R['n2'], HP)])
    s.visible('hero', [(R['i1'], R['k3']), (R['l2'], R['n1']), (R['n2'], R['n3']), (R['n4'], D)]); M.allume(.1, (NEE, 4)); M.allume(R['k4'], (NEE,))
    DP.image('dehors_seul', DP.TMP + '/dehors.png', 9.6, 6.3, (30.0, 2.6, 1.6), (DP.R90, 0, 0), emit=.75); DP.FAC._lampe('pa_seul', 60, 2.0, (.80, .88, 1), (29.4, -2.4, 2.6), (55, 0, -14))   # dehors, dans la rue : tu pleures
    S('i1', (1.36, -.45, 1.46), (1.40, -.10, 1.46), (1.50, 1.75, 1.36), lens=25, fstop=8)
    pres('i4', 'hero', DEH, .12, 1.50, 1.30, .04)
    S('k1', (1.36, -.80, 1.44), (1.42, -.40, 1.44), (1.72, 2.1, 1.32), lens=26, fstop=8)
    pres('k2', 'hero', LE, -.16, 1.62, 1.50, .02)
    S('k3', (.28, -.55, 1.42), (.18, -.10, 1.40), (.0, 1.42, TA + .30), lens=26, focus=co('papi'))
    pres('k4', 'papi', PA, .10, 1.58, 1.46, .28, TA)
    pres('l1', 'papi', PA, .16, 1.52, 1.40, .02, TA)
    S('l2', (.84, -2.30, 1.46), (.85, -2.05, 1.44), (.86, 1.6, 1.24), lens=25, fstop=8)
    pres('l3', 'hero', LE, -.14, 1.46, 1.32, .02)
    pres('m1', 'hero', LE, -.14, 1.42, 1.30, .02)
    pres('m2', 'hero', LE, .08, 1.26, 1.10, .02)
    pres('n1', 'papi', PA, .14, 1.62, 1.40, -.10, TA)
    pres('n2', 'hero', HP, -.14, 1.50, 1.40, .02)
    pres('n3', 'papi', PA, -.10, 1.42, 1.28, .0, TA)
    S('n4', (.46, -1.45, 1.40), (.46, -1.20, 1.38), (.44, 1.1, 1.20), lens=25, fstop=8)
    X = CH(); s.C.installer()
    X.poser('papi', [(0, '2'), (R['k4'], '1')], haut=80, fois='souvenirs', plages=[(R['k3'], R['l1']), (R['l2'], R['l3']), (R['n4'], D)], pulse=[(R['k4'], FIN['k4'])])
    VISE = {'papi': [[0, (-.1, .4, .75)], [R['l1'], 'hero'], [R['n1'], (.2, .2, .9)], [R['n2'], 'hero'], [R['n3'], (1.8, .6, 1.2)], [R['n4'], 'hero']], 'hero': [[0, 'papi'], [R['i4'], (29.4, -.6, .8)], [R['k1'], 'papi']]}

if s.dec == 'G':
    from cartes_toi import Cartes
    P = DP.etang(s.sc); DP.lumiere(s.sc, 'etang'); k = .72; V, B0, EAU = (.40, .30, .12), (.0, .95, .16), (0, 3.95, -.60); pl, pm = w(3, 'plouf') - .02, w(20, 'plouf') - .02; PG = (-.52, .62, .12); ve = DP.velo((.46, .30, .10), .0, 1.0)
    s.cartes(JS, {'papi': PG, 'petit': V}); ob = co('petit'); ob.scale = (k, k, k); s.placer('papi', [(0, PG), (R['d3'], (-.95, 1.05, .10)), (R['d5'], PG), (R['r3'], (-.95, 1.05, .10))])
    # le petit : à côté du vélo, puis dessus, tout le ponton, le saut, plouf ; deux fois (le souvenir, puis quand tu le racontes)
    course = lambda a, b, z=.16: ((R[a], (0, .95, z), 'L'), (R[b], (0, 2.55, z), 'L'))
    cles = [(0, V, 'C'), *course('d3', 'd4'), (R['d4'] + .42 * (pl - R['d4']), (0, 3.45, .75), 'L'), (pl, (0, 4.35, -.55), 'C'), (R['d5'], EAU, 'C'), (R['r3'], (0, .95, .16), 'L'), (R['r4'], (0, 2.9, .16), 'C'), (R['r5'], (0, 3.95, .55), 'L'), (pm, (0, 4.35, -.55), 'C'), (pm + .34, EAU, 'C')]
    def anime(o, cl, dx=(0, 0, 0)):
        for t, p, _ in cl: o.location = [a + b for a, b in zip(p, dx)]; o.keyframe_insert('location', frame=F(t))
        for fc in Cartes._fcs(o):
            if fc.data_path == 'location':
                for q, c in zip(fc.keyframe_points, cl): q.interpolation = 'LINEAR' if c[2] == 'L' else 'CONSTANT'
    anime(ob, cles, (0, 0, 0)); LOIN = (0, 0, -9)
    anime(ve, [(0, (.46, .30, .10), 'C')] + [(t, (p[0] + .10, p[1], p[2] - .02), i) if t not in (R['d5'], pm + .34) else (t, LOIN, 'C') for t, p, i in cles[1:]])
    for t, a in ((0, 0), (R['d3'], DP.R90)): ve.rotation_euler.z = a; ve.keyframe_insert('rotation_euler', frame=F(t))
    for fc in Cartes._fcs(ve):
        if fc.data_path == 'rotation_euler': [setattr(q, 'interpolation', 'CONSTANT') for q in fc.keyframe_points]
    s.visible('petit', [(0, pl), (R['d5'], pm), (pm + .34, D)]); s.visible('papi', [(0, R['d5']), (R['r3'], R['r5'])])
    for q in (pl, pm): FX.gouttelettes(s.sc, FPS, q - .04, (0, 4.25, .05), n=130, r=.085, dur=.85, portee=1.15, coul='#e4f6ff', graine=3); FX.gouttelettes(s.sc, FPS, q, (0, 4.15, .0), n=90, r=.12, dur=.42, portee=.75, coul='#ffffff', graine=5)
    g = DP.grenouille((0, 0, 0), .95); tete = (EAU[0], EAU[1] - .02, EAU[2] + k * 1.57); anime(g, [(0, LOIN, 'C'), (R['d5'], tete, 'C'), (R['r3'], LOIN, 'C'), (pm + .34, tete, 'C')])
    S('d1', (.0, -1.75, 1.10), (.02, -1.45, 1.08), (.02, .6, .98), lens=25, fstop=8)
    S('d2', (.70, -.95, .72), (.62, -.80, .70), (.44, .4, .66), lens=27, fstop=8)
    S('d3', (2.35, 1.10, .95), (2.35, 2.00, .95), (.0, 1.45, .80), (.0, 2.55, .80), lens=27, fstop=8)
    S('d4', (.95, .95, 1.10), (.80, 1.25, 1.05), (.0, 4.0, .70), lens=24, fstop=8)
    S('d5', (.10, 2.45, .62), (.06, 2.62, .60), (0, 3.95, .52), lens=26, focus=co('petit'))
    S('r3', (.62, -.30, 1.35), (.45, .35, 1.30), (.0, 2.6, .80), lens=25, fstop=8)
    S('r5', (-.55, 1.55, .95), (-.45, 1.90, .85), (.0, 4.1, .50), lens=25, fstop=8)
    X = None; s.C.installer(); VISE = {'papi': [[0, 'petit']], 'petit': [[0, 'papi'], [R['d3'], (.0, 6, 1.0)], [R['d5'], (.4, 2.0, .6)], [R['r3'], (.0, 6, 1.0)]]}

s.rendre(VISE, X)
