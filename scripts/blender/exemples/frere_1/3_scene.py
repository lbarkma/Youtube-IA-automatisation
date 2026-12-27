# Short « Combien de FOIS ton GRAND FRÈRE a été puni à ta place ? » (9:16) : A = salon ce soir, J = le même autrefois, H = sa chambre, G = garage de Papa, L = anniversaire de Léa.
# L'idée se voit sans le son : Papa gronde, « 40 fois puni pour toi » en rouge au-dessus du grand frère.
# Usage : FR=1,2,… python 3_scene.py A|J|H|G|L <sortie>   (essais : PLAN=a0,e2:.9 PCT=50)
import os, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI.parents[1]), str(ICI)]
import temps
from temps import D, DEB as R, E, F, FIN, FPS, T, w
import cartes_toi
import decor_garage as DG
from chiffres_toi import ORANGE, ROUGE, Chiffres, roule
from scene_main import Scene
s = Scene(temps, '/tmp/fre'); S, co = s.plan, s.co; JS = f'/tmp/fre/p_{s.dec}.json'; F0 = 1.42; MOT = 'fois puni pour toi'; cartes_toi.INCLINE_MAX = 12.0; KF = 1.06
CH = lambda: Chiffres(s.sc, s.C, s.repo, dossier=f'/tmp/fre/ch_{s.dec}', couleur=lambda n: ORANGE if 0 < n < 20 else ROUGE, avance=.3)
def pres(n, ob, p, dx, d0, d1, dz=0., z=None, lens=28, vx=0.):
    """Gros plan : caméra devant p, décalée de dx, qui avance de d0 à d1 ; dz = hauteur visée au-dessus du visage."""
    h = z or F0; S(n, (p[0] + dx, p[1] - d0, h + .02), (p[0] + dx * .85, p[1] - d1, h + .02), (p[0] + vx, p[1], h + dz), lens=lens, focus=co(ob))
def grand(*n):
    for q in n: co(q).scale = (KF,) * 3
hors = lambda nom, *pl: s.visible(nom, [(R[a], R[b] if b else D) for a, b in pl])

if s.dec == 'A':
    import decor_appart as DA
    DA.appart(s.sc, None, True); DA.lumiere(s.sc); PA, FR, HE = (-.60, .42, 0), (.36, .30, 0), (.10, .30, 0)
    s.cartes(JS, {'pere': PA, 'frere': FR, 'hero': HE}); grand('frere')
    hors('pere', ('a0', 'a1'), ('a4', 'a5'), ('z', None)); hors('frere', ('a0', 'a2'), ('a3', 'a4'), ('z', None)); hors('hero', ('a2', 'a3'), ('a5', 'z'))
    S('a0', (.0, -1.92, 1.50), (.0, -1.74, 1.50), (.0, .35, 1.62), lens=26, fstop=8)
    pres('a1', 'frere', FR, -.12, 1.62, 1.46, .02, z=1.48)
    pres('a2', 'hero', HE, .14, 1.55, 1.38, .02)
    pres('a3', 'frere', FR, .12, 2.05, 1.88, .30, z=1.48)
    pres('a4', 'pere', PA, .16, 1.60, 1.40, .0, vx=.10)
    pres('a5', 'hero', HE, -.14, 1.45, 1.22, .02)
    S('z', (.0, -2.0, 1.50), (.0, -1.92, 1.50), (.0, .35, 1.62), lens=26, fstop=8)
    X = CH(); s.C.installer(); X.poser('frere', [(0, '40'), (R['z'], '41')], haut=70, fois=MOT, plages=[(R['a0'], R['a1']), (R['a3'], R['a4']), (R['z'], D)], pulse=[(0, FIN['a0']), (R['z'], D)])
    VISE = {'pere': [[0, 'frere'], [R['a4'], (.5, -.8, 1.35)], [R['z'], 'frere']], 'frere': [[0, (-.2, -.8, 1.0)]], 'hero': [[0, (-.1, -1.4, 1.40)]]}

if s.dec == 'J':
    import decor_appart as DA
    P = DA.appart(s.sc, None, False); DA.lumiere(s.sc); DG.frites(P['bocal']); b = P['bocal']; VP = (-.30, -.02, 0); vc = DG.vase_casse(VP, 1.15)
    for o in [vc, *vc.children_recursive]: o.hide_render = False; o.keyframe_insert('hide_render', frame=1); o.hide_render = True; o.keyframe_insert('hide_render', frame=F(R['d1']))
    PE, GR, GC, PC, BOC = (.42, .40, 0), (-.30, .36, 0), (.02, .32, 0), (0, .36, 0), (1.32, 2.55, 0); kp, kg = .66, .86
    s.cartes(JS, {'petit': PE, 'grand': GC, 'pere': PC}); co('petit').scale = (kp,) * 3; co('grand').scale = (kg,) * 3
    s.placer('petit', [(0, PE), (R['c2'], (.48, .52, 0)), (R['d1'], (.10, .36, 0)), (R['e1'], (.44, .46, 0)), (R['n2'], (.40, .52, 0)), (R['n3'], (.32, .34, 0))])
    s.placer('grand', [(0, GC), (R['c2'], (-.18, .36, 0)), (R['d3'], GC), (R['e1'], (-.22, .36, 0)), (R['e2'], GC), (R['n2'], (-.02, .30, 0)), (R['n3'], (-.24, .38, 0))])
    hors('petit', ('b1', 'b2'), ('c2', 'd2'), ('e1', 'e2'), ('n2', None)); hors('grand', ('c2', 'd1'), ('d3', None)); hors('pere', ('c1', 'c2'))
    S('b1', (.08, -1.75, 1.25), (.08, -1.45, 1.10), (.08, .30, .62), lens=25, fstop=8)
    S('b2', (VP[0] + .10, VP[1] - 1.20, .95), (VP[0] + .06, VP[1] - .98, .80), (VP[0] + .06, VP[1], .10), lens=28, fstop=8)
    pres('c1', 'pere', PC, .14, 1.60, 1.38, .02, vx=.05)
    S('c2', (.08, -1.70, 1.28), (.08, -1.50, 1.28), (.08, .36, 1.28), lens=25, fstop=8)
    pres('d1', 'petit', (.10, .36, 0), .10, 1.45, 1.28, .0, z=F0 * kp)
    S('d2', (b[0] - .10, b[1] - .86, b[2] + .16), (b[0] - .04, b[1] - .66, b[2] + .10), (b[0], b[1], b[2] + .02), lens=28, fstop=8)
    pres('d3', 'grand', GC, -.10, 1.80, 1.65, .28, z=F0 * kg)
    S('e1', (.10, -1.70, 1.28), (.10, -1.52, 1.28), (.10, .36, 1.28), lens=25, fstop=8)
    pres('e2', 'grand', GC, .10, 1.85, 1.62, .28, z=F0 * kg)
    S('n2', (.16, -1.60, 1.12), (.16, -1.35, 1.12), (.14, .36, 1.02), lens=25, fstop=8)
    S('n3', (.04, -1.30, 1.10), (.04, -1.02, 1.10), (.04, .36, 1.00), lens=26, fstop=8)
    X = CH(); s.C.installer()
    X.poser('grand', [(0, '1'), (R['d3'], '20')], haut=62, fois=MOT, plages=[(R['c2'], R['d1']), (R['d3'], R['n2'])], pulse=[(R['c2'], R['d1']), (R['d3'], R['e1'])])
    VISE = {'petit': [[0, (-.3, 0, .3)], [R['c2'], 'grand'], [R['d1'], (.6, .2, 1.0)], [R['e1'], 'grand']], 'grand': [[0, (-.3, -1.2, 1.45)], [R['n2'], (-.8, -.9, 1.5)], [R['n3'], 'petit']], 'pere': [[0, (.4, -.7, .9)]]}

if s.dec == 'H':
    import decor_chambre as DC
    DC.chambre(s.sc, 'soir', cabane_=False, mur='#b79be6', raie='#c8b0f0', affiches=((('LONDRES', "J'ARRIVE !"), '#3f7ac8', '#ffffff'), (('ROCK', 'BAND'), '#ff5a6e', '#ffffff')), places=((-.62, 1.66, -.05), (.80, 1.66, .05))); DC.lumiere(s.sc, 'soir')
    FC, FD, HG = (.10, 1.10, 0), (.50, 1.16, 0), (-.48, 1.02, 0)
    s.cartes(JS, {'frere': FC, 'hero': HG}); grand('frere'); s.placer('frere', [(0, FC), (R['g2'], FD), (R['h1'], FC)]); hors('frere', ('f1', 'g1'), ('g2', 'g3'), ('h1', None)); hors('hero', ('g1', 'h1'))
    S('f1', (.05, -1.25, 1.52), (.05, -1.02, 1.54), (.05, 1.3, 1.52), lens=25, fstop=8)
    pres('f2', 'frere', FC, .12, 1.95, 1.75, .30, z=1.48)
    pres('g1', 'hero', HG, .14, 1.62, 1.40, .02)
    S('g2', (.02, -1.50, 1.54), (.02, -1.28, 1.54), (.02, 1.1, 1.50), lens=25, fstop=8)
    pres('g3', 'hero', HG, -.12, 1.42, 1.22, .02)
    pres('h1', 'frere', FC, .12, 1.65, 1.55, .02, z=1.48)
    pres('h2', 'frere', FC, -.12, 1.95, 1.62, .28, z=1.48)
    X = CH(); s.C.installer(); X.poser('frere', [(0, '20'), *roule(R['f1'] + .18, R['f2'] + .12, 20, 40), (R['g1'], '40')], haut=70, fois=MOT, plages=[(R['f1'], R['g1']), (R['g2'], R['g3']), (R['h2'], D)], pulse=[(R['f2'], R['g1'])])
    VISE = {'frere': [[0, (-.4, .1, .9)], [R['g2'], (.2, 0, .9)], [R['h1'], (-.5, .2, 1.1)]], 'hero': [[0, 'frere']]}

if s.dec == 'G':
    P = DG.garage(s.sc); DG.lumiere(s.sc); DG.rayure(P['voiture']); VE = (1.02, 1.42, 0); DG.velo_raye(VE, .25); q = P['portiere']
    PA, PC, FR, FC, HG, HC = (-.50, 1.12, 0), (.42, 1.30, 0), (.52, 1.05, 0), (.04, 1.05, 0), (-.50, 1.00, 0), (0, 1.0, 0)
    s.cartes(JS, {'pere': PC, 'frere': FR, 'hero': HC}); grand('frere')
    s.placer('pere', [(0, PC), (R['i2'], PA), (R['p3'], (.50, 1.10, 0)), (R['v1'], (.62, 1.02, 0))])
    s.placer('frere', [(0, FR), (R['j1'], FC), (R['l2'], (.44, 1.05, 0)), (R['m1'], FC), (R['m2'], (-.36, 1.08, 0)), (R['n1'], FC), (R['v1'], (.0, 1.55, 0))])
    s.placer('hero', [(0, HC), (R['l2'], HG), (R['m2'], (.40, 1.00, 0)), (R['o2'], HC), (R['p3'], (-.48, 1.00, 0)), (R['p4'], HC), (R['v1'], (-.62, 1.00, 0))])
    hors('pere', ('i1', 'j1'), ('p3', 'p4'), ('v1', None)); hors('frere', ('i3', 'k1'), ('l2', 'n2'), ('p1', 'p3'), ('q1', None)); hors('hero', ('k3', 'k4'), ('l1', 'm1'), ('m2', 'n1'), ('o2', 'p1'), ('p3', 'q1'), ('v1', None))
    S('i1', (.06, -1.05, 1.34), (.04, -.75, 1.30), (.02, 1.8, 1.10), lens=25, fstop=8)
    pres('i2', 'pere', PA, .16, 1.70, 1.50, .02, vx=.12)
    S('i3', (.02, -1.55, 1.52), (.02, -1.32, 1.52), (.02, 1.1, 1.50), lens=25, fstop=8)
    pres('j1', 'frere', FC, .10, 1.95, 1.70, .30, z=1.48)
    S('k1', (q[0] + .30, .10, 1.10), (q[0] + .12, .55, .92), (q[0], q[1], .80), lens=26, fstop=8)
    S('k2', (q[0] - .42, q[1] - .82, .78), (q[0] + .16, q[1] - .70, .74), (q[0] - .20, q[1], .64), (q[0] + .06, q[1], .68), lens=30, fstop=8)
    pres('k3', 'hero', HC, .12, 1.50, 1.36, .02)
    S('k4', (VE[0] + .10, VE[1] - 1.45, 1.00), (VE[0] + .16, VE[1] - .86, .92), (VE[0] - .02, VE[1], .48), (VE[0] + .12, VE[1] - .1, .64), lens=28, fstop=8)
    pres('l1', 'hero', HC, -.14, 1.50, 1.24, .02)
    S('l2', (.0, -1.55, 1.52), (.0, -1.30, 1.52), (.0, 1.05, 1.52), lens=25, fstop=8)
    pres('m1', 'frere', FC, .12, 1.55, 1.42, .02, z=1.48)
    S('m2', (.02, -1.25, 1.46), (.02, -1.02, 1.46), (.02, 1.05, 1.36), lens=25, fstop=8)
    pres('n1', 'frere', FC, -.12, 1.98, 1.66, .30, z=1.48)
    pres('o2', 'hero', HC, .14, 1.62, 1.36, .0)
    pres('p1', 'frere', FC, .10, 1.62, 1.42, -.10, z=1.48, vx=.08)
    S('p2', (.02, -1.35, 1.50), (.02, -1.20, 1.50), (.04, 1.05, 1.44), lens=25, fstop=8)
    S('p3', (.0, -1.50, 1.48), (.0, -1.32, 1.48), (.0, 1.05, 1.32), lens=25, fstop=8)
    pres('p4', 'hero', HC, -.12, 1.55, 1.26, .02)
    pres('q1', 'frere', FC, .10, 1.98, 1.84, .28, z=1.48)
    pres('q2', 'frere', FC, -.06, 1.80, 1.48, .20, z=1.48)
    S('v1', (.02, -1.70, 1.50), (.02, -1.55, 1.50), (.02, 1.1, 1.32), lens=25, fstop=8)
    S('v2', (.02, -1.62, 1.48), (.02, -1.42, 1.46), (.02, 1.1, 1.30), lens=25, fstop=8)
    X = CH(); s.C.installer()
    X.poser('frere', [(0, '40'), (w(10, 'un') - .10, '41')], haut=70, fois=MOT, plages=[(R['i3'], R['k1']), (R['l2'], R['m1']), (R['n1'], R['n2']), (R['p2'], R['p3']), (R['q1'], R['v1'])], pulse=[(R['j1'], R['k1']), (R['n1'], R['n2'])])
    VISE = {'pere': [[0, (q[0], q[1], .6)], [R['i2'], (.6, .6, 1.4)], [R['i3'], 'frere'], [R['p3'], 'hero']], 'frere': [[0, 'pere'], [R['j1'], (-.4, -.1, .9)], [R['l2'], 'hero'], [R['m1'], (-.5, -.3, 1.35)], [R['m2'], 'hero'], [R['n1'], (.1, -1.3, 1.45)], [R['p1'], (.35, .2, 1.1)], [R['p2'], (-.4, -.2, .9)], [R['q1'], (.0, -1.2, 1.45)], [R['v1'], 'hero']],
            'hero': [[0, (-.6, 0, .9)], [R['l1'], (.6, -.4, 1.4)], [R['l2'], 'frere'], [R['o2'], (.4, .2, 1.1)], [R['p3'], 'pere'], [R['p4'], (.5, -.3, 1.3)], [R['v1'], 'pere']]}

if s.dec == 'L':
    import decor_fete as DF
    DF.salle(s.sc, 'JOYEUX ANNIVERSAIRE LÉA', 'anniversaire', FPS, D, haut_titre=.12); DF.lumiere(s.sc); LC, LD, HG = (0, 1.20, 0), (.40, 1.12, 0), (-.50, 1.02, 0)
    s.cartes(JS, {'lea': LC, 'hero': HG}); s.placer('lea', [(0, LC), (R['v3'], LD)]); hors('hero', ('v3', None)); DF.confettis(s.sc, FPS, R['v4'], 2.0, 120)
    pres('o1', 'lea', LC, .08, 2.00, 1.72, -.02, lens=26)
    S('v3', (-.10, -1.10, 1.50), (-.14, -.90, 1.50), (-.12, 1.1, 1.40), lens=24, fstop=8)
    S('v4', (.02, -1.70, 1.52), (.02, -1.35, 1.52), (.02, 1.2, 1.42), lens=24, fstop=8)
    X = None; s.C.installer(); VISE = {'lea': [[0, (.2, -.9, 1.4)], [R['v3'], 'hero']], 'hero': [[0, (-.2, -1.4, 1.42)], [R['v4'], 'lea']]}

s.rendre(VISE, X)
