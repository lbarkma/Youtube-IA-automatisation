# Short « Et si on t'offrait UN MILLION pour ne plus JAMAIS parler à ton meilleur ami ? » (9:16) : B = le square (votre banc, ta maison en face), K = la cuisine de Maman et ses cartons.
# L'idée se voit sans le son : la mallette « UN MILLION » s'ouvre sous ton nez, et derrière, Théo te fait signe. Le petit dinosaure : gravé sur le banc, dessiné sur le frigo, puis sur l'enveloppe.
# Usage : FR=1,2,… python 3_scene.py B|K <sortie>   (essais : PLAN=a0,e2:.9 PCT=50)
import sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI.parents[1]), str(ICI)]
import temps
from temps import D, DEB as R, E, F, FIN, FPS, T, w
import cartes_toi
from chiffres_toi import ROUGE, Chiffres
from scene_main import Scene
s = Scene(temps, '/tmp/mil'); S, co = s.plan, s.co; JS = f'/tmp/mil/p_{s.dec}.json'; F0, FA = 1.42, 1.16; cartes_toi.INCLINE_MAX = 12.0   # hauteur des visages : debout, assis
def pres(n, ob, p, dx, d0, d1, dz=0., z=None, lens=28, vx=0.):
    h = z or F0; S(n, (p[0] + dx, p[1] - d0, h + .02), (p[0] + dx * .85, p[1] - d1, h + .02), (p[0] + vx, p[1], h + dz), lens=lens, focus=co(ob))
hors = lambda nom, *pl: s.visible(nom, [(R[a], R[b] if b else D) for a, b in pl])
X = None

if s.dec == 'B':
    import decor_banc as BA
    P = BA.square(s.sc, FPS, D); BA.lumiere(s.sc); HE, HO, TH = (-.42, 1.15, 0), (.10, 1.28, 0), (-.68, 2.72, 0); HA, TA = P['ag'], P['ad']; PG, PD = P['pg'], P['pd']; TR = P['trottoir']; H7, T7 = (-.44, 1.20, 0), (.44, 1.20, 0); HL = (-.66, .95, 0)
    s.cartes(JS, {'hero': HE, 'theo': TH, 'homme': HO, 'hassis': HA, 'tassis': TA})
    s.placer('hero', [(0, HE), (R['b3'], (-.52, 1.15, 0)), (R['c1'], HE), (R['g1'], (-.42, 1.3, 0)), (R['h1'], H7), (R['m1'], PG), (R['o1'], HL)]); s.placer('homme', [(0, HO), (R['b3'], (.30, 1.28, 0)), (R['c1'], (.55, 1.32, 0)), (R['m1'], PD)])
    s.placer('theo', [(0, TH), (R['c2'], (-.62, 2.8, 0)), (R['h1'], T7)]); ob = co('theo')
    for a, x0, x1 in (('g1', .0, .85), ('g2', 1.25, .35)): b = {'g1': 'g2', 'g2': 'g3'}[a]; [(setattr(ob, 'location', (x, TR[1], TR[2])), ob.keyframe_insert('location', frame=f)) for x, f in ((x0, F(R[a])), (x1, F(R[b]) - 1))]
    for fc in s.C._fcs(ob):
        if fc.data_path == 'location': [setattr(k, 'interpolation', 'LINEAR') for k in fc.keyframe_points if F(R['g1']) <= k.co.x < F(R['g3']) - 1]
    for i, z in enumerate((0, -.05, 0, -.05, 0)): ob.location = (T7[0], T7[1], z); ob.keyframe_insert('location', frame=F(R['i2'] + .45 + .16 * i))   # il fait oui
    hors('hero', ('a3', 'b1'), ('b3', 'b2') if False else ('b3', 'c4'), ('g1', 'g3'), ('h1', 'n1'), ('o1', None)); hors('theo', ('a0', 'a1'), ('a2', 'a3'), ('c2', 'c3'), ('g1', 'g3'), ('h1', 'k1')); hors('homme', ('a0', 'a1'), ('b1', 'c2'), ('c3', 'c4'), ('m1', 'n1')); hors('hassis', ('f1', 'g1'), ('g3', 'h1')); hors('tassis', ('f1', 'g1'), ('n1', 'o1'), ('o2', None))
    M = BA.mallette((.10, .86, .72), FPS, [(0, .25), (.34, 1.06), (.46, 1), (R['c3'] + .12, 1), (R['c3'] + .34, 0)]); m = M['tout']
    for t, p in ((0, (.10, .86, .72)), (R['b3'], (.20, .86, .72)), (R['c1'], (.55, .92, .70))): m.location = p; m.keyframe_insert('location', frame=F(t))
    [setattr(k, 'interpolation', 'CONSTANT') for fc in s.C._fcs(m) if fc.data_path == 'location' for k in fc.keyframe_points]; s.cacher(M['objets'], [(R['a2'], R['b1']), (R['b2'], R['b3']), (R['c1'], R['c3']), (R['c4'], D)])
    S('a0', (-.10, -.95, 1.72), (-.06, -.62, 1.66), (-.04, 1.3, 1.16), lens=24, fstop=11); S('a1', (.10, -.02, 1.46), (.10, .10, 1.42), (.10, .98, .96), lens=25, fstop=11); pres('a2', 'theo', TH, .06, 1.65, 1.42, .08); pres('a3', 'hero', HE, .06, 1.75, 1.55, .06)
    pres('b1', 'homme', HO, -.08, 1.95, 1.72, -.10); pres('b2', 'homme', HO, -.02, 1.72, 1.58, .06, vx=-.08); S('b3', (-.10, -.95, 1.62), (-.10, -.80, 1.58), (-.06, 1.3, 1.18), lens=24, fstop=9)
    pres('c1', 'hero', HE, .08, 1.70, 1.55, .04); pres('c2', 'theo', (-.62, 2.8, 0), .08, 1.60, 1.45, .06); S('c3', (.06, -1.10, 1.60), (.06, -.98, 1.58), (.06, 1.3, 1.20), lens=24, fstop=9); S('c4', (.10, .95, 1.05), (.06, 1.18, .98), (0, 2.02, .87), lens=28, fstop=9)
    S('f1', (.02, -.45, 1.28), (.02, -.30, 1.26), (.0, 1.8, 1.10), lens=25, fstop=9); pres('f2', 'tassis', TA, -.06, 1.50, 1.30, .08, z=FA); S('f3', (.02, .15, 1.62), (.10, .30, 1.62), (1.15, 5.5, 1.42), lens=26, fstop=14)
    S('g1', (.02, -.85, 1.62), (.02, -.75, 1.62), (.0, 5, 1.42), lens=36, fstop=14); S('g2', (.02, -.85, 1.62), (.02, -.75, 1.62), (.0, 5, 1.42), lens=36, fstop=14); S('g3', (.02, -.55, 1.30), (.02, -.45, 1.28), (-.10, 1.8, 1.12), lens=25, fstop=9)
    S('h1', (.0, -1.05, 1.54), (.0, -.90, 1.54), (.0, 1.4, 1.46), lens=25, fstop=9); pres('h2', 'theo', T7, -.08, 1.60, 1.45, .04); pres('i1', 'theo', T7, .06, 1.45, 1.30, .0); pres('i2', 'theo', T7, -.04, 1.75, 1.60, -.02); S('j1', (-.10, -1.0, 1.54), (-.14, -.85, 1.54), (-.06, 1.4, 1.44), lens=26, fstop=9)
    S('m1', (P['maison'][0], 3.70, 1.58), (P['maison'][0], 3.85, 1.58), (P['maison'][0], 7, 1.62), lens=24, fstop=9); pres('m2', 'homme', PD, -.06, 1.60, 1.45, .06, z=1.48); S('m3', (P['maison'][0] , 3.65, 1.62), (P['maison'][0], 3.76, 1.62), (P['maison'][0] + .06, 7, 1.66), lens=24, fstop=9)
    S('n1', (-.55, -1.25, 1.50), (-.45, -1.02, 1.46), (.10, 2, 1.16), lens=25, fstop=11); pres('n2', 'tassis', TA, -.06, 1.45, 1.28, .04, z=FA); pres('o1', 'hero', HL, .06, 1.65, 1.48, .04); S('o2', (-.05, -1.35, 1.58), (-.05, -1.22, 1.58), (.0, 2, 1.24), lens=24, fstop=9)
    S('v1', (-.04, -1.30, 1.54), (-.04, -1.12, 1.52), (.02, 2, 1.24), lens=25, fstop=9); pres('v3', 'hero', HL, -.06, 1.60, 1.50, .06); S('v4', (-.06, -1.35, 1.54), (-.06, -1.25, 1.54), (.02, 2, 1.24), lens=25, fstop=9); S('z', (-.06, -1.25, 1.54), (-.06, -1.22, 1.54), (.02, 2, 1.24), lens=25, fstop=9)
    X = Chiffres(s.sc, s.C, s.repo, dossier='/tmp/mil/ch', couleur=lambda n: ROUGE, avance=.3); X.poser('theo', [(0, ''), (R['g1'], '3'), (R['g2'], '9')], haut=70, fois='jours', taille=1.35, plages=[(R['g1'], R['g3'])]); X.poser('hassis', [(0, ''), (R['g3'], '14')], haut=70, fois='jours', taille=1.35, plages=[(R['g3'], R['h1'])])
    VISE = {'hero': [[0, (.1, -.5, 1.3)], [R['b3'], (.2, .7, .8)], [R['c1'], (.5, -.4, 1.4)], [R['c3'], 'homme'], [R['g1'], 'theo'], [R['h1'], 'theo'], [R['j1'], (-2.5, -.2, 1.5)], [R['m1'], 'homme'], [R['o1'], (.4, -.6, 1.35)], [R['o2'], 'tassis'], [R['v1'], 'tassis'], [R['v3'], (-2.2, -.4, 1.4)]], 'theo': [[0, (.0, -.6, 1.4)], [R['g1'], 'marche'], [R['h1'], 'hero'], [R['i1'], (.7, -.2, .5)], [R['j1'], 'hero']],
            'homme': [[0, (-.1, -.6, 1.4)], [R['b3'], 'hero'], [R['c3'], 'hero'], [R['m1'], 'hero'], [R['m3'], (1.9, 5.4, 1.4)]], 'hassis': [[0, 'tassis'], [R['g3'], 'theo']], 'tassis': [[0, 'hassis'], [R['f2'], (.3, -.4, 1.2)], [R['f3'], P['maison']], [R['n1'], (.8, -.2, .6)], [R['o2'], 'hero']]}

if s.dec == 'K':
    import decor_cuisine_famille as CF
    P = CF.cuisine(s.sc, 'jour', cartons=True); CF.lumiere(s.sc); s.cacher(P['renverses'], [(0, R['k1'])]); s.cacher(P['droits'] + [P['avis']], [(R['e1'], D)]); MA, HE, HF = (.12, 1.80, 0), (.72, 1.90, 0), (.72, 1.35, 0); MK, HK = (-.42, 1.80, 0), (.50, 1.85, 0)
    s.cartes(JS, {'maman': MA, 'hero': HE}); s.placer('maman', [(0, MA), (R['e1'], (.0, 1.80, 0)), (R['k1'], MK)]); s.placer('hero', [(0, HE), (R['e2'], HF), (R['k1'], HK)]); hors('maman', ('d1', 'd2'), ('e1', 'e2'), ('k1', 'l3')); hors('hero', ('e2', 'f1'), ('k1', 'l1'), ('l3', None))
    S('d1', (-.05, -.85, 1.60), (-.05, -.68, 1.58), (-.05, 1.8, 1.22), lens=23, fstop=9); S('d2', (.24, .10, 1.36), (.28, .26, 1.28), (.28, 1.2, .82), lens=24, fstop=11); pres('e1', 'maman', (.0, 1.80, 0), -.04, 2.0, 1.80, .04); pres('e2', 'hero', HF, .08, 1.70, 1.55, -.06, vx=.16)
    S('k1', (.02, -.55, 1.56), (.02, -.40, 1.56), (.0, 1.8, 1.46), lens=24, fstop=9); S('k2', (.0, -1.25, 1.60), (.0, -1.10, 1.58), (.0, 1.8, 1.30), lens=23, fstop=9); pres('l1', 'maman', MK, .26, 1.55, 1.30, -.16, vx=.24); pres('l2', 'maman', MK, .40, .95, .80, -.24, vx=.40); pres('l3', 'hero', HK, .04, 1.55, 1.36, .04)
    VISE = {'maman': [[0, (-.3, 1.0, .8)], [R['e1'], (.15, -.6, 1.4)], [R['k1'], 'hero'], [R['l1'], (.0, .4, .9)]], 'hero': [[0, 'maman'], [R['e2'], (.2, -.2, 1.2)], [R['k1'], 'maman'], [R['l3'], (-.2, .2, 1.1)]]}

s.rendre(VISE, X)
