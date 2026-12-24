# Chapitre 4 de la longue « dernier humain » (16:9). FR=1,2,… python 3_scene.py A|B|C|S|G sortie   (essais : PLAN=a1,d2:.9 PCT=50)
import math, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI.parents[2]), str(ICI), str(ICI.parent)]
import bpy, mathutils
import temps
from temps import D, DEB as R, E, FIN, FPS, T, w
import cartes_toi
import decor_lieux_robots as LR
import decor_ville_robots as V
from cadres import Cadres
from roles import figurants
from scene_main import Scene
s = Scene(temps, '/tmp/dh4', format=(1920, 1080)); S, co = s.plan, s.co; cartes_toi.INCLINE_MAX = 14.0; JS = f'/tmp/dh4/p_{s.dec}.json'; k = Cadres(s); fixe, epaule, pres, duo = k.fixe, k.epaule, k.pres, k.duo


def tremble(p, *plages, a=.011):
    """Clés « placer » d'un perso qui tremble sur place pendant ces plages."""
    return [(0, p)] + [c for t0, t1 in plages for c in [(t0 + i / 12, (p[0] + a * (-1) ** i, p[1], p[2])) for i in range(int((t1 - t0) * 12))] + [(t1, p)]]


if s.dec == 'A':
    P = LR.appart_soir(s.sc); MA, HE, PU = (-.98, 1.98, 0), (-.18, 2.05, 0), (.52, 2.02, 0); MH = (-.74, 2.02, 0)
    s.cartes(JS, {'hero': HE, 'hero_r': HE, 'maman': MA, 'puce': PU}); k.seulement('hero', ('a1', 'e1')); k.seulement('hero_r', ('f1', 'j2')); s.placer('hero', tremble(HE, (R['d1'], R['e1'])))
    s.placer('maman', [(0, MA), (R['i1'], MH)])
    k.voir([o for o in bpy.data.objects if o.name.startswith('tb_pois')], (0, R['c1'])); k.voir([o for o in bpy.data.objects if o.name.startswith('tb_rev')], (0, R['f1']))
    S('a1', (2.6, -1.1, 2.30), (2.35, -.90, 2.22), (-.25, 2.0, 1.10), lens=28, fstop=8)
    S('a2', (-.62, .30, 1.44), (-.60, .42, 1.44), (-.62, 2.0, 1.42), lens=28, fstop=5.6)
    S('a3', (.40, .30, 1.20), (.02, .36, 1.18), (.12, 1.16, .92), lens=30, fstop=5.6)
    fixe('b1', (-1.28, .72, 1.46), (-.98, 1.98, 1.54), lens=34, focus=co('maman'))
    fixe('c1', (-.42, .34, 1.42), (-.62, 2.0, 1.40), lens=30, focus=co('maman'))
    S('c2', (.22, .72, 1.40), (.18, .80, 1.40), (-.14, 2.05, 1.40), lens=32, focus=co('hero'))
    fixe('d1', (-.34, .98, 1.42), (-.18, 2.05, 1.45), lens=36, focus=co('hero'))
    fixe('e1', (-.78, .70, 1.44), (-.92, 1.98, 1.52), lens=32, focus=co('maman'))
    S('f1', (.02, .92, 1.38), (-.02, 1.02, 1.32), (-.16, 2.05, 1.26), lens=38, focus=co('hero_r'))
    fixe('f2', (-.16, 1.00, 1.46), (-.18, 2.05, 1.46), lens=37, focus=co('hero_r'))
    S('f3', (.32, -.20, 1.40), (.30, -.05, 1.40), (-.12, 2.02, 1.30), lens=28, fstop=5.6)
    fixe('g1', (-.70, .76, 1.46), (-.96, 1.98, 1.54), lens=34, focus=co('maman'))
    S('h1', (.12, .70, 1.38), (.08, .80, 1.40), (-.16, 2.05, 1.46), lens=32, focus=co('hero_r'))
    S('i1', (-.95, .52, 1.44), (-.92, .66, 1.44), (-.58, 2.02, 1.44), lens=31, focus=co('maman'))
    S('i2', (.10, .86, 1.46), (.05, .98, 1.47), (-.17, 2.05, 1.54), lens=34, focus=co('hero_r'))
    S('i3', (-.10, 1.16, 1.42), (-.12, 1.25, 1.41), (-.18, 2.05, 1.38), lens=39, focus=co('hero_r'))
    fixe('j1', (-.38, .60, 1.44), (-.40, 2.02, 1.44), lens=31, focus=co('hero_r'))
    fixe('j2', (-.10, .02, 1.50), (-.14, 2.02, 1.36), lens=30, fstop=5.6)
    s.C.installer()
    VISE = {'hero': [[0, 'maman'], [R['d1'], (-.3, -1, 1.4)], [R['e1'], 'maman']], 'hero_r': [[0, (-.1, .9, 1.0)], [R['f2'], (-3, 1, 1.5)], [R['f2'] + .30, (3, 1, 1.5)], [R['f3'], 'puce'], [R['g1'], 'maman'], [R['h1'], (1.2, 0, 1.7)], [R['i1'], 'maman'], [R['i3'], (-.5, .6, 1.3)], [R['j1'], (.4, .4, 1.1)], [R['j2'], 'maman']],
            'maman': [[0, 'hero'], [R['a2'], (-.4, -1, 1.5)], [R['b1'], 'hero'], [R['e1'], 'hero'], [R['f1'], 'hero_r'], [R['g1'], 'hero_r'], [R['i1'], (-.5, 0, 1.4)], [R['j1'], 'hero_r']], 'puce': [[0, 'maman'], [R['c2'], 'hero'], [R['f1'], 'hero_r']]}

if s.dec == 'B':
    P = LR.chambre(s.sc); HE, PU, PC = (1.86, 1.02, -.30), (2.42, 1.04, -.02), (2.27, .82, -.10); M = 2.12
    s.cartes(JS, {'hero': HE, 'puce': PU}); s.placer('puce', [(0, PU), (R['k2'], PC), (R['l1'], PU)])
    S('k1', (-.55, -1.85, 1.75), (-.30, -1.60, 1.65), (1.75, 1.5, .98), lens=26, fstop=8)
    S('k2', (1.72, -.62, 1.18), (1.78, -.42, 1.16), (2.02, 1.0, 1.02), lens=33, fstop=5.6)
    fixe('l1', (2.62, -.22, 1.02), (2.42, 1.04, 1.02), lens=34, focus=co('puce'))
    fixe('m1', (1.62, -.28, 1.20), (1.86, 1.02, 1.20), lens=34, focus=co('hero'))
    S('n1', (M + .22, -.72, 1.08), (M + .20, -.62, 1.08), (M + .04, 1.03, 1.02), lens=32, focus=co('puce'))
    fixe('n2', (2.28, -.12, .98), (2.42, 1.04, 1.02), lens=37, focus=co('puce'))
    fixe('o1', (2.04, -.20, 1.16), (1.92, 1.02, 1.08), lens=33, focus=co('hero'))
    S('o2', (1.60, -.70, 1.20), (1.64, -.56, 1.19), (2.08, 1.03, 1.08), lens=31, focus=co('hero'))
    fixe('p1', (2.56, -.18, 1.04), (2.40, 1.04, 1.04), lens=36, focus=co('puce'))
    S('q1', (1.15, -1.55, 1.35), (.75, -1.95, 1.50), (2.02, 1.2, 1.02), lens=29, fstop=8)
    s.C.installer()
    VISE = {'hero': [[0, 'puce'], [R['m1'], (3.2, -.6, 1.6)], [R['n1'], 'puce']], 'puce': [[0, 'hero'], [R['k2'], (1.0, .4, 1.0)], [R['l1'], (1.7, -.8, 1.1)], [R['n1'], 'hero'], [R['n2'], (1.8, -.6, 1.1)], [R['o1'], 'hero']]}

if s.dec == 'C':
    P = LR.boulangerie(s.sc); LR.lumiere(s.sc); g = P['grille_pain']; BA, HE, PU, TU, KL, CR, HG = (-.62, 3.28, .02), (.30, .95, 0), (.92, .70, 0), (-1.05, 1.55, 0), (1.55, 1.45, 0), (-1.75, .85, 0), (.35, -.35, 0)
    s.cartes(JS, {'hero': HE, 'puce': PU, 'boulon': BA, 'klaxon': KL, 'turbine': TU, 'cric': CR, 'n2': (-.42, 1.75, 0), 'n5': (.85, 1.80, 0), 'n7': (2.25, .95, 0), 'n9': (-2.45, 1.45, 0), 'n12': (.18, 1.95, 0)})
    s.placer('hero', [(0, HE), (R['z1'], HG)]); s.placer('puce', [(0, PU), (R['z1'], (1.0, .10, 0))]); k.seulement('n12', ('r1', 't1'), ('y1', 'y2')); k.seulement('n2', ('r1', 's2'), ('t3', 'z2')); V.foule(s.C, figurants(), [(-1.9, -1.0, 0), (2.5, -.9, 0)], FPS, D, graine=5)
    S('r1', (-2.10, -2.45, 2.35), (-1.90, -2.15, 2.25), (.15, 1.9, 1.05), lens=25, fstop=8)
    S('r2', (.72, -.85, 1.22), (.70, -.72, 1.22), (.62, .82, 1.16), lens=29, fstop=5.6)
    S('s1', (1.06, -.75, .98), (1.02, -.58, .98), (.92, .70, 1.04), lens=31, focus=co('puce'))
    fixe('s2', (.14, -.28, 1.46), (.30, .95, 1.50), lens=35, focus=co('hero'))
    S('t1', (.10, -1.35, 1.62), (.08, -1.05, 1.58), (-.05, 1.8, 1.32), lens=25, fstop=8)
    S('t2', (g[0] + .32, g[1] - 1.05, 1.42), (g[0] + .22, g[1] - .82, 1.36), (g[0], g[1], 1.20), lens=36, fstop=5.6)
    fixe('t3', (.42, -.32, 1.44), (.30, .95, 1.50), lens=33, focus=co('hero'))
    pres('u1', BA, d=1.18, dx=.20, vise=1.42, z=1.50, lens=27, focus=co('boulon'))
    pres('u2', BA, d=1.12, dx=-.22, vise=1.40, z=1.52, lens=25, focus=co('boulon'))
    S('v1', (1.28, -.05, 1.42), (1.32, .08, 1.42), (1.55, 1.45, 1.48), lens=30, focus=co('klaxon'))
    fixe('w1', (-.78, .24, 1.42), (-1.03, 1.55, 1.48), lens=32, focus=co('turbine'))
    fixe('x1', (-1.45, -.48, 1.44), (-1.73, .85, 1.46), lens=32, focus=co('cric'))
    S('y1', (.05, -1.95, 1.95), (.05, -1.65, 1.85), (0, 1.7, 1.18), lens=24, fstop=8)
    S('y2', (-1.05, -.45, 1.44), (1.05, -.45, 1.44), (-1.50, 1.4, 1.34), (1.50, 1.4, 1.34), lens=28, fstop=5.6, lineaire=True)
    S('z1', (.62, -1.85, 1.38), (.60, -1.72, 1.38), (.38, -.30, 1.40), lens=31, focus=co('hero'))
    S('z2', (-.10, -2.05, 1.46), (-.04, -1.88, 1.46), (.12, .2, 1.36), lens=27, fstop=8)
    s.C.installer()
    VISE = {'hero': [[0, 'puce'], [R['r2'], (0, -1.4, 1.0)], [R['s1'], 'puce'], [R['s2'], (.25, -3, 1.5)], [R['u1'], 'boulon'], [R['v1'], 'klaxon'], [R['w1'], 'turbine'], [R['x1'], 'cric'], [R['y1'], (.1, -3, 1.4)], [R['z1'], (.7, -2.2, 1.0)], [R['z2'], (-.6, -3, 1.6)]], 'puce': [[0, 'hero'], [R['r2'], (-1.4, -1.5, 1.4)], [R['s1'], (.4, -2, 1.3)], [w(18, 'POUM') - .05, (1.0, -3, 1.1)], [R['s2'], 'hero']],
            'boulon': [[0, 'puce'], [R['t1'], 'hero'], [R['u1'], (.6, 1.0, 1.4)], [R['u2'], (.8, 1.0, 1.4)], [R['z1'], 'hero']], 'klaxon': [[0, 'puce'], [R['v1'], (.6, 0, 1.4)], [R['w1'], 'turbine'], [R['z1'], 'hero']], 'turbine': [[0, 'puce'], [R['w1'], (.2, 0, 1.4)], [R['z1'], 'hero']], 'cric': [[0, 'puce'], [R['x1'], (-.6, -.8, 1.4)], [R['z1'], 'hero']], **{n: [[0, 'puce'], [R['z1'], 'hero']] for n in ('n2', 'n5', 'n7', 'n9', 'n12')}}

if s.dec == 'S':
    P = LR.appart_soir(s.sc, heure='21:00'); LR._effacer('tb_pois', 'tb_pois_b', 'tb_pois_e', 'tb_rev', 'tb_rev_f', 'tb_rev_c', 'tb_rev_p', 'tb_rev_a', 'tb_mou', 'tb_mou_p'); DF = (-.10, .30, 2.74); BIP = [(R['aa3'], FIN['aa3']), (R['bb2'], FIN['bb2']), (R['bb4'], FIN['bb4'])]; LR.detecteur_fumee(DF, FPS, BIP)
    bpy.context.view_layer.update()   # la chaise de gauche passe devant le tablier de Maman : on l'enlève
    for o in [o for o in bpy.data.objects if o.name.split('.')[0] in ('ass', 'dos', 'pied') and (o.matrix_world @ mathutils.Vector(o.bound_box[0])).x < -1]: bpy.data.objects.remove(o)
    H0, H1, MA, PU, MD, ME, HD = (-.10, .32, 0), (-1.35, .28, 0), (-1.75, 1.35, 0), (1.15, .75, 0), (1.95, .85, 0), (-1.75, 1.55, 0), (-.55, .55, 0)
    s.cartes(JS, {'hero': H0, 'puce': PU, 'maman': MA}); h = co('hero')
    s.placer('maman', [(0, MA), (R['cc1'], (2.0, 1.0, 0)), (R['ee1'], ME)] + tremble(ME, (R['ee2'], R['ee3']), a=.007)[1:] + [(R['ff2'], (-1.35, 1.75, 0))]); s.placer('puce', [(0, (1.35, 1.65, 0)), (R['cc1'], PU), (R['ff2'], (-.75, 1.80, 0))])
    k.aller('hero', [(0, H0), (R['bb1'] - .06, H0), (R['bb1'], H1), (FIN['bb1'] - .05, (-.35, .30, 0)), (R['bb3'] - .06, (-.35, .30, 0)), (R['bb3'], (-.80, 1.78, -.32)), (FIN['bb3'] - .05, (.10, 1.78, -.32)), (R['cc1'] - .06, (-.15, .28, 0)), (R['cc1'], (.35, .72, 0)), (R['ee1'] - .06, (.35, .72, 0)), (R['ee1'], HD), (R['gg1'] - .06, HD), (R['gg1'], (1.35, .85, 0))])
    x, y, z = DF
    S('aa1', (x + .35, y - 1.15, 1.95), (x + .28, y - 1.0, 2.0), (x, y, 2.66), lens=36, fstop=5.6)
    S('aa2', (-1.05, -1.75, .78), (-.92, -1.60, .82), (-.08, .35, 1.72), lens=24, fstop=8)
    fixe('aa3', (.28, -1.02, 1.42), (-.06, .32, 2.12), lens=21, fstop=8)
    fixe('bb1', (-.55, -1.55, 1.10), (-.55, .30, 1.28), lens=27, fstop=8)
    fixe('bb2', (-.05, -.95, 1.46), (-.33, .30, 1.56), lens=30, focus=h)
    fixe('bb3', (-.38, -.46, 1.10), (-.38, 1.16, 1.16), lens=38, fstop=5.6)   # la passoire qui file derrière la table
    fixe('bb4', (.55, -1.35, .70), (-.10, .30, 1.80), lens=22, fstop=8)
    fixe('cc1', (.98, -.60, 1.00), (1.15, .75, 1.04), lens=33, focus=co('puce'))
    S('cc2', (1.32, -.62, 1.02), (1.28, -.50, 1.02), (1.15, .75, 1.04), lens=34, focus=co('puce'))
    fixe('cc3', (1.12, -1.55, 1.36), (1.15, .82, 1.28), lens=27, fstop=5.6)
    S('dd1', (1.78, -.42, 1.44), (1.82, -.30, 1.45), (1.98, 1.0, 1.50), lens=33, focus=co('maman'))
    S('ee1', (-1.25, -.35, 1.46), (-1.32, -.15, 1.44), (-1.72, 1.55, 1.46), lens=31, focus=co('maman'))
    fixe('ee2', (-1.62, .62, 1.18), (-1.75, 1.55, 1.10), lens=38, focus=co('maman'))
    S('ee3', (-.30, -.72, 1.46), (-.34, -.58, 1.46), (-.55, .55, 1.50), lens=32, focus=h)
    fixe('ff1', (-.72, -.48, 1.42), (-.55, .55, 1.52), lens=36, focus=h)
    S('ff2', (-.98, .05, 1.38), (-1.0, .20, 1.38), (-1.05, 1.76, 1.30), lens=31, fstop=5.6)
    S('gg1', (.35, -1.10, 1.44), (.45, -.95, 1.44), (1.55, 1.0, 1.36), lens=27, fstop=5.6)
    s.C.installer()
    VISE = {'hero': [[0, DF], [R['bb1'], (1.5, .2, 1.3)], [R['bb2'], DF], [R['bb3'], (1.5, .1, .6)], [R['bb4'], DF], [R['cc1'], 'puce'], [R['dd1'], 'maman'], [R['ee1'], 'maman'], [R['ff1'], (-.8, -.6, .9)], [R['ff2'], 'maman'], [R['gg1'], (3.0, .9, 1.3)]], 'puce': [[0, DF], [R['cc1'], 'hero'], [R['cc2'], 'maman'], [R['ff2'], 'maman']], 'maman': [[0, DF], [R['cc1'], 'puce'], [R['ee1'], (-1.3, .5, .9)], [R['ff2'], (-1.0, -1, 1.4)]]}

if s.dec == 'G':
    P = LR.gare(s.sc, FPS, D, heures=((0, '23:50'),), nuit=True, ouvertes=(11, 13), part=(R['oo1'] - .35, R['oo1'] + 5.0)); LR.lumiere(s.sc, 'nuit'); C = P['consigne']; X12, X11, X13 = C[12], C[11], C[13]; yc = X12[1]
    HQ, HI0, HI1, HC, HL, ML, MK = (1.05, .45, 0), (2.7, -2.55, 0), (.55, -2.55, 0), (-.35, -2.75, 0), (.05, -2.45, 0), (-.72, -2.42, 0), (2.05, -2.30, 0); HP, MP_ = (.42, -.55, 0), (-.30, -.60, 0); FL = (.05, -3.05, 0); CV = (X12[0] - .02, -3.10, 0)
    s.cartes(JS, {'hero': HQ, 'maman': MK}); h = co('hero'); m = co('maman')
    k.aller('hero', [(0, HQ), (R['ii1'] - .06, HQ), (R['ii1'], HI0), (FIN['ii1'] - .05, HI1), (R['jj1'] - .06, HI1), (R['jj1'], HC), (R['kk1'] - .06, HC), (R['kk1'], (.55, -2.75, 0)), (R['ll1'] - .06, (.55, -2.75, 0)), (R['ll1'], HL), (R['nn3'] - .06, HL), (R['nn3'], (-.18, -2.45, 0)), (R['oo1'] - .06, (-.18, -2.45, 0)), (R['oo1'], HP), (D, HP)])
    s.placer('maman', [(0, FL), (R['kk1'], MK), (R['ll1'], ML), (R['nn3'], (-.52, -2.42, 0)), (R['oo1'], MP_)] + tremble(MP_, (R['pp1'], FIN['pp1']), a=.007)[1:])
    k.seulement('hero', ('hh1', 'ii1'), 'jj1', ('kk1', 'qq1')); k.seulement('maman', ('ii3', 'ii4'), 'kk1', ('ll1', 'qq1')); k.voir(LR.couveuse(CV, math.pi), (R['ii3'], FIN['ii4']))
    S('hh1', (-5.4, -1.45, 1.85), (-5.1, -1.35, 1.80), (.9, 2.0, 1.75), lens=24, fstop=11)
    S('hh2', (1.30, -1.35, 1.38), (1.26, -1.20, 1.38), (1.05, .45, 1.34), lens=30, focus=h)
    S('hh3', (.92, -.62, 1.36), (.95, -.50, 1.33), (1.10, .45, 1.24), lens=34, focus=h)
    S('ii1', (2.6, -.35, 1.40), (1.0, -.35, 1.40), (2.3, -2.7, 1.32), (.40, -2.7, 1.32), lens=26, fstop=5.6, lineaire=True)
    S('ii2', (X12[0] + .35, yc + 1.55, 1.42), (X12[0] + .22, yc + 1.25, 1.38), (X12[0], yc, X12[2]), lens=36, fstop=5.6)
    S('ii3', (.35, -.85, 1.48), (.25, -1.05, 1.42), (-.35, -3.1, 1.12), lens=28, fstop=5.6)
    S('ii4', (CV[0] + .22, -1.85, 1.32), (CV[0] + .28, -2.02, 1.26), (CV[0] + .12, -3.1, .86), lens=36, fstop=5.6)
    S('jj1', (-.55, -1.55, 1.36), (-.50, -1.66, 1.32), (-.32, -2.75, 1.26), lens=36, focus=h)
    S('jj2', (X11[0] + .95, yc + 2.35, 1.52), (X13[0] + .35, yc + 2.35, 1.52), (X11[0] + .10, yc, X12[2]), (X13[0] + .10, yc, X12[2]), lens=33, fstop=8, lineaire=True)
    S('jj3', (X13[0] + .18, yc + 1.25, 1.38), (X13[0] + .12, yc + .98, 1.34), (X13[0], yc - .3, X13[2]), lens=33, fstop=5.6)
    S('kk1', (.95, -.72, 1.44), (1.05, -.82, 1.44), (1.45, -2.45, 1.38), lens=29, focus=m)
    fixe('kk2', (.72, -1.48, 1.46), (.55, -2.75, 1.52), lens=36, focus=h)
    S('ll1', (.30, -1.00, 1.44), (.28, -1.12, 1.44), (.05, -2.45, 1.46), lens=33, focus=h)
    S('ll2', (-.10, -1.42, 1.48), (-.08, -1.54, 1.49), (.05, -2.45, 1.47), lens=34, focus=h)
    fixe('mm1', (-.92, -1.08, 1.42), (-.72, -2.42, 1.44), lens=34, focus=m)
    S('mm2', (-.34, -.62, 1.42), (-.34, -.78, 1.42), (-.34, -2.44, 1.40), lens=31, fstop=5.6)
    S('mm3', (-.35, .10, 1.85), (-.35, 1.10, 2.25), (-.35, -2.6, 1.15), lens=26, fstop=8)
    S('nn1', (-.52, -1.10, 1.46), (-.55, -1.24, 1.47), (-.72, -2.42, 1.54), lens=35, focus=m)
    S('nn2', (-.88, -1.18, 1.42), (-.84, -1.32, 1.42), (-.70, -2.42, 1.46), lens=35, focus=m)
    fixe('nn3', (-.34, -1.10, 1.44), (-.34, -2.44, 1.44), lens=33, fstop=5.6)
    fixe('oo1', (.95, -2.55, 1.62), (-.15, 1.9, 1.52), lens=25, fstop=8)
    S('oo2', (.06, -2.45, 1.50), (.06, -2.85, 1.60), (.06, 1.4, 1.45), lens=27, fstop=8)
    fixe('pp1', (.62, -1.85, 1.44), (.10, -.57, 1.42), lens=31, focus=h)
    S('qq1', (-.52, -1.88, 1.44), (-.45, -1.75, 1.45), (-.18, -.58, 1.46), lens=31, focus=m)
    s.C.installer()
    VISE = {'hero': [[0, (-1, 2, 1.6)], [R['hh2'], (2.4, -1.4, 1.3)], [R['hh3'], (1.35, -.6, 1.0)], [R['ii1'], (-2, -3.6, 1.3)], [R['jj1'], (.1, -1.6, 1.0)], [R['kk1'], (-1.5, -2.6, 1.0)], [R['kk2'], (2.2, -1.6, 1.4)], [R['ll1'], 'maman'], [R['oo1'], (-3, 4, 1.6)], [R['oo2'], 'maman']],
            'maman': [[0, (CV[0], -3.0, .85)], [R['kk1'], 'hero'], [R['mm1'], (-.4, -1.6, 1.0)], [w(38, "J'étais") - .1, 'hero'], [R['mm3'], (-1.2, -.6, 1.2)], [R['nn1'], 'hero'], [R['oo1'], (-3, 4, 1.6)], [R['oo2'], 'hero']]}
s.rendre(VISE, None)
