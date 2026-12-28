# Short « Et si tu gagnais 1 000 € pour chaque LARME que tu fais couler ? » (9:16) : S = le canapé de Léa, C = ta cuisine (l'oignon), M = le salon de coiffure de Maman, F = chez Mamie, vu par la fenêtre.
# L'idée se voit sans le son : Léa pleure, « + 1 000 € » s'allume au-dessus d'elle, et toi, à côté, tu souris jusqu'aux oreilles.
# Usage : FR=1,2,… python 3_scene.py S|C|M|F <sortie>   (essais : PLAN=a0,e2:.9 PCT=50)
import math, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI.parents[1]), str(ICI)]
import temps
from temps import D, DEB as R, E, F, FIN, FPS, T, w
import cartes_toi
from PIL import Image
from chiffres_toi import ROUGE, VERT, Chiffres, dessiner
from decor_maison_campagne import boite, cylindre, uni
from decor_salon_noel import boule
from decor_banc import decalque
from larme_toi import larme
from scene_main import Scene
s = Scene(temps, '/tmp/lar'); S, co = s.plan, s.co; JS = f'/tmp/lar/p_{s.dec}.json'; F0, FA = 1.42, 1.24; cartes_toi.INCLINE_MAX = 12.0   # hauteur des visages : debout, assis
def pres(n, ob, p, dx, d0, d1, dz=0., z=None, lens=28, vx=0.):
    h = z or F0; S(n, (p[0] + dx, p[1] - d0, h + .02), (p[0] + dx * .85, p[1] - d1, h + .02), (p[0] + vx, p[1], h + dz), lens=lens, focus=co(ob))
def hors(nom, *pl):
    """Caché pendant ces plans (de, à), visible partout ailleurs."""
    b = [0] + [x for a, z in pl for x in (R[a], R[z] if z else D)] + [D]; s.visible(nom, [(x, y) for x, y in zip(b[::2], b[1::2]) if y > x])
ch = lambda c, k: Chiffres(s.sc, s.C, s.repo, dossier=f'/tmp/lar/ch_{k}', couleur=lambda n: c, avance=.3)
X = None

if s.dec == 'S':
    import decor_canape as CA
    P = CA.salon(s.sc, mouchoirs=14); CA.lumiere(s.sc); LE, HE = P['g'], P['d']; s.cacher([o for o in s.sc.objects if o.name.startswith('af')], [(0, R['b1']), (R['e1'], D)]); s.cacher([o for o in s.sc.objects if o.name.startswith(('mch', 'bmo'))], [(R['d1'], R['e2'])])
    s.cartes(JS, {'lea': LE, 'hero': HE}); hors('lea', ('a1', 'a2'), ('d2', 'e1'), ('f3', 'g1')); hors('hero', ('a2', 'a3'), ('e1', 'e2'))
    CA.billets(16, FPS, R['a1'] - .7, R['a3'] + .6, graine=4); CA.billets(26, FPS, R['f2'] - .7, R['f3'] + .5, graine=7)
    larme(FPS, [(.10, (LE[0] + .07, LE[1] - .14, 1.18), .5), (R['a2'] + .04, (LE[0] + .07, LE[1] - .14, 1.18), .62)])
    S('a0', (-.12, -.62, 1.36), (-.10, -.42, 1.34), (-.03, 1.8, 1.34), lens=25, fstop=9); pres('a1', 'hero', HE, -.06, 1.62, 1.46, .10, z=FA); pres('a2', 'lea', LE, .10, 1.40, 1.22, .12, z=FA); S('a3', (.0, -.80, 1.40), (.0, -.62, 1.38), (.0, 1.8, 1.34), lens=24, fstop=9)
    S('d1', (.0, -.62, 1.32), (.0, -.42, 1.30), (.0, 1.8, 1.18), lens=25, fstop=9); pres('d2', 'hero', HE, -.10, 1.50, 1.28, .0, z=FA)
    pres('e1', 'lea', LE, .06, 1.62, 1.44, .16, z=FA); S('e2', (.0, -.66, 1.36), (.0, -.48, 1.34), (.0, 1.8, 1.32), lens=24, fstop=9)
    S('f1', (-.10, -.55, 1.34), (-.10, -.42, 1.34), (-.03, 1.8, 1.34), lens=25, fstop=9); S('f2', (.0, -1.05, 1.42), (.0, -.85, 1.40), (.0, 1.8, 1.30), lens=24, fstop=9); pres('f3', 'hero', HE, -.06, 1.60, 1.36, .04, z=FA)
    X = ch(VERT, 'v'); X.poser('lea', [(-1, '+ 1 000 €')] + [(R['e1'] + .42 + .14 * k, f'{k + 1} 000 €') for k in range(10)], haut=70, fois=False, taille=1.35, plages=[(0, R['a1']), (R['a2'], R['b1']), (R['e1'] + .42, R['f3'])], pulse=[(0, R['a1']), (R['a2'], R['b1'])])
    VISE = {'lea': [[0, (-.1, -.6, 1.0)], [R['d1'], (-.2, .8, .9)], [R['e1'], (.0, -.6, 1.2)], [R['e2'], 'hero'], [R['f1'], (-.2, -.4, 1.0)]], 'hero': [[0, 'lea'], [R['a1'], (.1, -.6, 1.7)], [R['a3'], (.0, -.6, 1.6)], [R['d1'], 'lea'], [R['d2'], (-.4, .2, 1.2)], [R['e2'], 'lea'], [R['f2'], (.0, -.4, 1.8)], [R['f3'], (.2, -.6, 1.4)]]}

if s.dec == 'C':
    import decor_cuisine_famille as CF
    P = CF.cuisine(s.sc, 'jour'); CF.lumiere(s.sc); s.cacher([o for o in s.sc.objects if o.name.startswith('ho')], [(0, D)]); TH, HE = (-.38, 1.86, 0), (.44, 1.86, 0)
    boite('planche', (-.62, 1.06, .765), (-.10, 1.42, .790), uni('#e0a860', .5), .012); [(cylindre('rond', (-.50 + .11 * i, 1.24 + .05 * (i % 2), .79 + .004 * i), .055 - .004 * i, .055 - .004 * i, .016, uni('#fbeefc', .4), 32, .004), cylindre('rond2', (-.50 + .11 * i, 1.24 + .05 * (i % 2), .806 + .004 * i), .040 - .004 * i, .040 - .004 * i, .004, uni('#e6b8ea', .5), 28), cylindre('rond3', (-.50 + .11 * i, 1.24 + .05 * (i % 2), .810 + .004 * i), .026, .026, .003, uni('#fbeefc', .4), 24)) for i in range(4)]
    s.cartes(JS, {'theo': TH, 'hero': HE}); hors('theo', ('c2', 'd1')); hors('hero', ('b1', 'b2'), ('c1', 'c2'))
    larme(FPS, [(R['b1'] + .20, (TH[0] + .10, TH[1] - .14, 1.34), .6)])
    pres('b1', 'theo', TH, .08, 1.62, 1.44, .14); S('b2', (.03, -.62, 1.52), (.03, -.42, 1.50), (.03, 1.86, 1.46), lens=24, fstop=9); pres('c1', 'theo', TH, .04, 1.80, 1.62, .20); pres('c2', 'hero', HE, .06, 1.62, 1.48, .02)
    X = ch(ROUGE, 'r'); X.poser('theo', [(0, '0 €')], haut=70, fois=False, taille=1.2, plages=[(R['b1'], R['c2'])], pulse=[(R['c1'], R['c2'])])
    VISE = {'theo': [[0, (-.2, .2, 1.2)], [R['b2'], 'hero'], [R['c1'], (.2, -.4, 1.4)]], 'hero': [[0, 'theo'], [R['c2'], (.0, -.2, 1.3)]]}

if s.dec == 'M':
    import decor_coiffeur as CO
    P = CO.salon(s.sc); CO.lumiere(s.sc); MA, HE = (.30, 1.18, 0), (-.46, 1.10, 0); MS = (.0, 1.18, 0); s.cacher([o for o in s.sc.objects if o.name.startswith('ve')], [(R['g3'], R['j1']), (R['j2'], R['k1'])])
    s.cartes(JS, {'maman': MA, 'hero': HE}); s.placer('maman', [(0, MA), (R['v4'], MS)]); hors('maman', ('g2', 'g3'), ('i2', 'j1'), ('j2', 'k1')); hors('hero', ('g2', 'i2'), ('v4', None))
    larme(FPS, [(R['h2'] + .35, (MA[0] - .02, MA[1] - .14, 1.34), .7), (R['v4'] + .30, (MS[0] + .06, MS[1] - .14, 1.34), .7)])
    S('g1', (-.06, -1.45, 1.55), (-.06, -1.25, 1.55), (-.06, 1.3, 1.44), lens=24, fstop=9); S('g2', (-.10, -.35, 1.72), (.0, -.15, 1.76), (.0, 1.6, 2.02), lens=26, fstop=9); pres('g3', 'maman', MA, .06, 1.95, 1.75, -.16)
    pres('h1', 'maman', MA, -.06, 1.70, 1.45, .0); pres('h2', 'maman', MA, .06, 1.60, 1.40, .16); pres('i1', 'maman', MA, .04, 1.72, 1.66, .20); pres('i2', 'hero', HE, .08, 1.62, 1.40, .0)
    S('j1', (-.06, -.95, 1.52), (-.08, -.75, 1.50), (-.08, 1.3, 1.36), lens=25, fstop=9); pres('j2', 'hero', HE, .06, 1.55, 1.30, -.02); pres('v4', 'maman', MS, .06, 2.45, 2.15, .24)
    X = ch(ROUGE, 'r'); X.poser('maman', [(0, '0 €')], haut=70, fois=False, taille=1.25, plages=[(R['h2'] + .9, R['i2'])], pulse=[(R['i1'], R['i2'])])
    VISE = {'maman': [[0, 'hero'], [R['g3'], (.0, .2, 1.0)], [R['h1'], 'hero'], [R['j1'], (.9, 2.0, 1.4)], [R['v4'], (-.3, .0, 1.0)]], 'hero': [[0, 'maman'], [R['i2'], 'maman'], [R['j1'], (-.25, .4, 1.0)], [R['j2'], (-.35, .3, 1.0)]]}

if s.dec == 'F':
    import decor_fenetre_mamie as FM
    P = FM.maison(s.sc, FPS, D); FM.lumiere(s.sc); FM.couvercle(P, FPS, R['m2'] + .18); MA, HG = P['mamie'], P['dehors_g']; HI = (-.44, MA[1], .10); MI = (.40, MA[1], .10); FM_ = 1.52
    for o in P['flammes']: [(setattr(o, 'hide_render', h), o.keyframe_insert('hide_render', frame=F(R[a]))) for a, h in (('v1', False), ('v3', True))]
    for o in P['cloche'].children: [(setattr(o, 'hide_render', h), o.keyframe_insert('hide_render', frame=F(R[a]))) for a, h in (('v1', True), ('v3', False))]
    s.cartes(JS, {'mamie': MA, 'hero': HG}); s.placer('mamie', [(0, MA), (R['v1'], MI), (R['v3'], MA)]); s.placer('hero', [(0, HG), (R['l2'], (.0, .55, 0)), (R['n2'], HG), (R['o1'], (.0, .55, 0)), (R['v1'], HI), (R['v3'], (.0, .55, 0)), (R['z'], HG)])
    hors('mamie', ('k2', 'k3')); hors('hero', ('k1', 'l1'), ('m1', 'n2'), ('o3', 'v1'))
    larme(FPS, [(R['n1'] + .30, (MA[0] + .08, MA[1] - .14, 1.44), .7)])
    ded = lambda n, dx, y0, y1, dz=0., x=0., z=1.60, vx=0.: S(n, (x + dx, y0, z), (x + dx * .8, y1, z), (x + vx, MA[1], FM_ + dz), lens=26, focus=co('mamie'))   # caméra déjà dans la pièce
    ded('k1', .08, 1.86, 2.00, .12); S('k2', (.16, 1.90, 1.58), (.10, 2.06, 1.48), (.0, 2.68, 1.03), lens=26, fstop=9); ded('k3', -.08, 1.98, 2.16, .10)
    S('l1', (-.30, -1.15, 1.58), (-.22, -.80, 1.58), (.02, 2.6, 1.42), lens=25, fstop=9); pres('l2', 'hero', (.0, .55, 0), .10, 1.62, 1.42, .0)
    ded('m1', .06, 1.90, 2.02, .06); S('m2', (.10, 1.86, 1.62), (.08, 1.92, 1.62), (.02, 3.3, 1.34), lens=24, fstop=9); ded('n1', -.06, 2.06, 2.24, .06); S('n2', (-.24, -1.05, 1.60), (-.20, -.85, 1.60), (.04, 2.6, 1.56), lens=25, fstop=9)
    pres('o1', 'hero', (.0, .55, 0), .08, 1.55, 1.42, .0); pres('o2', 'hero', (.0, .55, 0), .0, 1.36, 1.20, .02); S('o3', (.05, -.45, 1.55), (.05, -.10, 1.52), (.0, 2.8, 1.42), lens=26, fstop=11)
    S('v1', (.0, 1.84, 1.62), (.0, 1.92, 1.60), (.0, 3.3, 1.36), lens=22, fstop=9); pres('v3', 'hero', (.0, .55, 0), -.06, 1.70, 1.60, .0); S('z', (-.22, -1.10, 1.60), (-.20, -1.02, 1.60), (.04, 2.6, 1.46), lens=25, fstop=9)
    s.cacher([o for o in s.sc.objects if o.name.startswith('bn')], [(R['k3'], R['l1']), (R['l2'], R['m1']), (R['n1'], R['o3']), (R['v3'], R['v4'])])
    png, k = dessiner('+ 1 000 €', s.repo + '/assets/fonts/Fredoka-Bold.ttf', '/tmp/lar', False, lambda n: VERT); G = decalque('gain', Image.open(png), .42 * k, .42, (.06, 1.42, 2.02), (math.pi / 2, 0, 0), emit=1); G0 = tuple(G.scale); s.cacher([G], [(0, R['n2'] + .10), (R['o1'], D)])   # le gain s'allume SUR la vitre
    for u, e in ((0, .2), (.12, 1.18), (.24, 1), (.80, 1), (.92, 1.08), (1.04, 1)): G.scale = [e * v for v in G0]; G.keyframe_insert('scale', frame=F(R['n2'] + .10 + u))
    VISE = {'mamie': [[0, (.3, 1.6, 1.4)], [R['l1'], (.0, 2.4, 1.0)], [R['m1'], (-.8, 2.6, 1.6)], [R['m2'], (.0, 2.3, .9)], [R['n1'], (.0, 2.2, 1.0)], [R['v1'], 'hero'], [R['v3'], (.0, 2.2, 1.0)]],
            'hero': [[0, (.05, 6, 1.4)], [R['l2'], (.3, -.6, 1.4)], [R['n2'], (.05, 6, 1.4)], [R['o1'], (.4, -.2, 1.1)], [R['o2'], (.0, -1.0, 1.44)], [R['v1'], (.0, 2.4, 1.0)], [R['v3'], (.4, -.4, 1.2)], [R['z'], (.05, 6, 1.4)]]}

s.rendre(VISE, X)
