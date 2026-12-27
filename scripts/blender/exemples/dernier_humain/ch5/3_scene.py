# Chapitre 5 de la longue « dernier humain » (16:9). FR=1,2,… python 3_scene.py P|B|M|C|F sortie   (essais : PLAN=a1,d2:.9 PCT=50)
import math, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI.parents[2]), str(ICI), str(ICI.parent)]
import bpy
import temps
from temps import D, DEB as R, E, F, FIN, FPS, T, w
import cartes_toi
import decor_lieux_robots as LR
import decor_ville_robots as V
import effets_toi as FX
from cadres import Cadres
from roles import figurants
from scene_main import Scene
s = Scene(temps, '/tmp/dh5', format=(1920, 1080)); S, co = s.plan, s.co; cartes_toi.INCLINE_MAX = 14.0; JS = f'/tmp/dh5/p_{s.dec}.json'; k = Cadres(s); fixe, epaule, pres, duo = k.fixe, k.epaule, k.pres, k.duo; ETE = E[12] - .30


def cles(ob, pts, mode='LINEAR'):
    """pts = [(t, (x, y, z), (rx, ry, rz) en radians ou None), …]"""
    for t, p, r in pts:
        ob.location = p; ob.keyframe_insert('location', frame=F(t))
        if r: ob.rotation_euler = r; ob.keyframe_insert('rotation_euler', frame=F(t))
    FX._lineaire(ob, mode)


def enfants(o): return [o] + [e for c in o.children for e in enfants(c)]


if s.dec == 'P':
    P = V.ville(s.sc, FPS, D, heures=((0, '18:00'),)); V.lumiere(s.sc); RG = w(8, 'devient'); G = V.portique(s.sc, FPS, [(0, 'attente'), (w(1, 'Vert') - .05, 'vert'), (R['c1'], 'attente'), (RG, 'rouge'), (R['o1'], 'attente')]); V.bulle(G['bulle']); V.frigo_mot((60, 0, 0))
    k.voir([o for o in bpy.data.objects if o.name.startswith(('bu_v', 'bu_ref'))], (0, R['t1']), (R['u1'], R['v2']), (R['w1'], D))   # le verre se trouvait entre la caméra et la foule : image voilée
    H0, H1, IN, IP, INg = (0, 3.25, 0), (0, 2.1, .045), (1.72, 1.55, 0), (.66, 1.30, 0), (.25, -1.05, 0)
    f_ = {'maman': (-1.95, 3.75, 0), 'puce': (-1.32, 3.50, 0), 'boulon': (.98, 3.85, 0), 'klaxon': (1.95, 3.75, 0), 'turbine': (-.78, 3.95, 0), 'ampoule': (2.75, 4.05, 0), 'cric': (-2.80, 4.05, 0)}   # dans la file
    g_ = {'maman': (-.88, 1.12, 0), 'puce': (.62, .82, 0), 'boulon': (1.25, 1.22, 0), 'klaxon': (2.02, 1.35, 0), 'turbine': (-1.66, 1.28, 0), 'ampoule': (-2.45, 1.45, 0), 'cric': (2.85, 1.50, 0)}   # autour de toi
    KS = (6.1, -1.0, 0); s.cartes(JS, dict(f_, hero=H0, hero_o=H0, hero_n=H1, inspecteur=IN, insp_g=(.25, -1.30, 0), insp_t=(.25, -1.30, 0), humain11=INg, passant1=(0, 2.75, .045)))
    for n in f_: s.placer(n, [(0, f_[n]), (R['w1'], g_[n])] + ([(R['z1'], KS), (R['cc1'], g_[n])] if n == 'klaxon' else []))
    HG = (0, .95, 0); [k.aller(n, [(0, H0), (R['e1'], H0), (R['e2'] - .05, H1), (D, H1)]) for n in ('hero', 'hero_o')]; s.placer('hero_n', [(0, H1), (R['w1'], HG)]); k.aller('passant1', [(0, (0, 2.75, .045)), (R['b1'], (0, 2.75, .045)), (R['b1'] + 1.0, (0, 2.1, .045)), (D, (0, 2.1, .045))])
    s.placer('inspecteur', [(0, IN), (R['d1'], (.72, .85, 0)), (R['e1'], IN), (R['f1'], IP), (R['j1'], (.55, .95, 0)), (R['o1'], IN), (R['w1'], INg), (R['jj1'], (.25, -1.30, 0))]); s.placer('humain11', [(0, (.25, -1.30, 0))])
    k.seulement('passant1', ('b1', 'b3')); s.visible('hero_n', [(R['n2'], R['o1']), (R['v1'], R['y1']), (R['cc1'], R['ww1'])]); s.visible('hero_o', [(0, R['b1']), (R['c1'], R['e2'])]); s.visible('hero', [(R['e2'], R['n2'])])
    a, b, c = R['ll1'] + .75, R['ll2'] + .30, R['ll3'] + .30   # un gant, l'autre, le chapeau
    s.visible('puce', [(0, R['x1']), (R['cc1'], D)])   # elle cachait la passoire que montre Monsieur Boulon
    s.visible('inspecteur', [(0, R['c1']), (R['d1'], R['e1']), (R['f1'], R['h1']), (R['i2'], R['k1']), (R['n1'], R['n2']), (R['w1'], R['y1']), (R['gg1'], a)]); s.visible('insp_g', [(a, c)]); s.visible('insp_t', [(c, R['mm1'])]); s.visible('humain11', [(R['mm1'], R['ww1'])])
    pl = [p for p in V.file_attente() if not (abs(p[0]) < 3.3 and p[1] < 4.70)]; fo = V.foule(s.C, figurants(), pl, FPS, D, graine=5); [k.voir(enfants(o), (0, R['y1']), (R['cc1'], R['ww1'])) for o in fo]
    # les petits pois : du bas du carton jusque devant le portique
    FX.gouttelettes(s.sc, FPS, T[12] + .06, (.0, 1.90, 1.22), n=26, r=.010, portee=.36, coul='#bfe9ff')   # le nuage de l'éternuement
    pp = LR.petits_pois(FPS, R['h1'] + .12, (.02, 1.92, .55, .045), (.25, -1.55), n=30); k.voir(pp, (R['h1'], R['o1']))
    # la passoire tombe, roule longtemps, et s'arrête aux pieds de Boulon
    pa, t = LR.passoire_3d(), R['n2']; r = .21; x0, x1, y = -.05, 2.85, 1.05; tr = lambda x: (0, (x - x0) / r, 0)
    cles(pa, [(0, (0, 0, -5), None), (t - .05, (0, 0, -5), (0, 0, 0)), (t, (x0, y, 1.55), (0, -.5, 0)), (t + .22, (x0, y, r), (0, 0, 0)), (t + .36, (x0 + .10, y, r + .16), tr(x0 + .10)), (t + .50, (x0 + .22, y, r), tr(x0 + .22)), (R['n3'], (1.55, y, r), tr(1.55)), (FIN['n3'] - .25, (x1, y, r), tr(x1)), (FIN['n3'], (x1 + .02, y, r), tr(x1 + .02))]); k.voir(enfants(pa), (R['n2'], R['o1']))
    # le réveil saute du cou en même temps : il rebondit de l'autre côté et s'arrête sur le tapis
    rv, rr = LR.reveil_3d(), .115; cles(rv, [(0, (0, 0, -5), None), (t - .05, (0, 0, -5), (0, 0, 0)), (t, (-0.12, 0.95, 1.02), (0, 0, 0)), (t + 0.2, (-0.3, 0.9, rr + .045), (0, -1.2, 0)), (t + 0.32, (-0.38, 0.88, rr + .045 + 0.2), (0, -2.4, 0)), (t + 0.46, (-0.47, 0.86, rr + .045), (0, -3.7, 0)), (t + 0.56, (-0.53, 0.85, rr + .045 + 0.07), (0, -4.8, 0)), (t + 0.66, (-0.58, 0.84, rr + .045), (0, -5.75, 0)), (t + 0.76, (-0.6, 0.84, rr + .045), (0, -6.45, 0)), (t + 0.86, (-0.595, 0.84, rr + .045), (0, -6.22, 0)), (t + 0.94, (-0.597, 0.84, rr + .045), (0, -6.29, 0))]); k.voir(enfants(rv), (R['n2'], R['o1']))
    # le chapeau, les gants et la tête de robot de l'inspecteur, par terre
    me, g1, g2 = LR.melon_3d(), LR.gant_3d('gant1'), LR.gant_3d('gant2'); X, Y = .25, -.72
    cles(g1, [(0, (X - .2, Y, 1.1), None), (a, (X - .20, Y, 1.05), (.6, .3, .2)), (a + .34, (X - .30, Y, .02), (0, 0, .9))]); k.voir(enfants(g1), (a, R['ww1'])); cles(g2, [(0, (X, Y, 1.1), None), (b, (X + .10, Y, 1.05), (.2, -.6, 0)), (b + .34, (X + .16, Y - .05, .02), (0, 0, 2.3))]); k.voir(enfants(g2), (b, R['ww1']))
    cles(me, [(0, (X, Y, 1.9), None), (c, (X + .02, Y + .1, 1.75), (.1, .2, 0)), (c + .42, (X + .42, Y + .12, .10), (.2, .5, .6)), (c + .55, (X + .50, Y + .12, .02), (0, 0, .8))]); k.voir(enfants(me), (c, R['ww1']))
    av = {o.name for o in bpy.data.objects}; LR.tete_robot((0, 0, 0), '#7a84a8', 1.25, '-'); te = LR._groupe('tete11', av, (X - .62, Y + .02, .0), .35); k.voir(enfants(te), (R['mm1'], R['ww1']))
    # le frigo : le mot d'il y a cent ans, et celui de Maman
    LR.image('rentre', V._affiche('rentre', [('IL EST RENTRÉ.', 92, 130), ('Maman', 78, 250)], 760, 330, '#ffd0dc', '#e8203a'), .60, .26, (60.02, -.022, .54), (LR.R90, .04, 0), emit=.12); LR.cylindre('ren_a', (60.27, -.05, .645), .028, .028, .03, LR.uni('#3f8cff', .3), 20, .004, (0, -1, 0))
    # décor de Klaxon qui enlève les piles : une caisse pleine de piles
    ca = LR.uni('#e0853a', .6); LR.boite('kpi', (6.55, -1.25, 0), (7.15, -.75, .62), ca, .02); [LR.pile(6.62 + .11 * (i % 5), -1.18 + .13 * (i // 5), .62 + .03 * (i % 3), .045, .13, ('#ffc62e', '#ff5a8a', '#5ac8e8', '#7ed98a')[i % 4], couche=i % 3 == 0, a=i) for i in range(20)]
    S('a1', (-3.9, -1.6, 4.6), (-2.6, -1.2, 3.2), (.6, 5.2, .9), (.3, 4.2, 1.15), lens=25, fstop=11)
    S('a2', (.62, 1.75, 1.46), (.55, 1.86, 1.46), (.15, 3.3, 1.42), lens=29, fstop=5.6)
    fixe('a3', (.25, 2.30, 1.42), (.02, 3.35, 1.48), lens=29, fstop=5.6)
    S('b1', (-1.55, -1.5, .90), (-1.40, -1.25, .95), (.02, 2.2, 1.85), lens=25, fstop=8)
    S('b2', (IN[0] - .27, IN[1] - 1.10, 1.22), (IN[0] - .27, IN[1] - 1.0, 1.20), (IN[0] - .27, IN[1], 1.06), lens=35, focus=co('inspecteur'))
    S('b3', (.35, -.75, 1.05), (.30, -.55, 1.08), (0, 2.1, 1.90), lens=24, fstop=8)
    S('c1', (.32, 1.95, 1.22), (.25, 2.08, 1.18), (0, 3.25, 1.16), lens=31, focus=co('hero'))
    S('c2', (-.10, 2.12, 1.22), (-.06, 2.24, 1.20), (0, 3.25, 1.20), lens=35, focus=co('hero'))
    epaule('d1', H0, (.72, .85), vise=1.46, focus=co('inspecteur'))
    S('e1', (.25, -.35, .55), (.22, -.10, .62), (0, 2.6, 1.45), lens=25, fstop=8)
    S('e2', (.40, .78, 1.12), (.32, .90, 1.10), (0, 2.1, 1.16), lens=30, focus=co('hero'))
    S('f1', (.42, .10, 1.36), (.48, .24, 1.38), (.64, 1.30, 1.50), lens=31, focus=co('inspecteur'))
    S('g1', (-.28, .80, 1.44), (-.24, .92, 1.44), (0, 2.1, 1.44), lens=32, focus=co('hero'))
    S('h1', (.62, .35, .34), (.70, .10, .28), (.05, 1.75, .30), (.14, 1.10, .06), lens=30, fstop=5.6)
    S('h2', (.10, .20, .62), (.12, .05, .60), (.08, 1.55, .26), lens=30, fstop=5.6)
    S('h3', (.25, -1.05, 1.65), (.25, -1.35, 1.95), (.10, 1.75, .75), lens=26, fstop=8)
    S('i1', (-1.25, -1.9, .62), (-1.05, -1.5, .66), (-.02, 2.2, 1.95), lens=24, fstop=8)
    S('i2', (IP[0] - .30, IP[1] - 1.08, 1.22), (IP[0] - .30, IP[1] - .98, 1.20), (IP[0] - .30, IP[1], 1.05), lens=35, focus=co('inspecteur'))
    fixe('j1', (.32, -.35, 1.42), (.53, .95, 1.50), lens=33, focus=co('inspecteur'))
    S('j2', (1.30, -.95, 1.55), (1.22, -.80, 1.52), (.25, 1.6, 1.38), lens=28, fstop=5.6)
    fixe('k1', (.18, .82, 1.44), (0, 2.1, 1.48), lens=34, focus=co('hero'))
    S('k2', (-.22, .95, 1.45), (-.16, 1.05, 1.46), (0, 2.1, 1.48), lens=34, focus=co('hero'))
    S('k4', (.36, .98, 1.10), (.30, 1.06, 1.30), (.12, 2.1, 1.08), (.04, 2.1, 1.40), lens=33, focus=co('hero'))
    S('k3', (.05, 1.05, 1.46), (.03, 1.22, 1.46), (0, 2.1, 1.44), lens=38, focus=co('hero'))
    fixe('l1', (.02, .90, 1.44), (0, 2.1, 1.44), lens=34, focus=co('hero'))
    S('l2', (0, 1.12, 1.44), (0, 1.26, 1.44), (0, 2.1, 1.43), lens=38, focus=co('hero'))
    S('m1', (0, .92, 1.36), (0, .30, 1.36), (0, 2.1, 1.38), lens=27, fstop=5.6)
    fixe('m2', (.02, .35, 1.42), (0, 2.1, 1.40), lens=29, fstop=5.6)
    S('n1', (0, -.85, 2.10), (0, -.45, 2.05), (0, 3.6, 1.05), lens=24, fstop=8)
    S('n2', (.42, -.55, .62), (.70, -.55, .52), (.05, 1.2, .72), (.75, 1.2, .40), lens=28, fstop=5.6)
    S('n3', (1.75, -.65, .42), (2.75, -.65, .42), (1.75, 1.05, .32), (2.75, 1.05, .32), lens=30, fstop=5.6, lineaire=True)
    pres('o1', f_['boulon'], d=1.40, dx=-.22, vise=1.44, lens=35, focus=co('boulon'))
    pres('o2', f_['boulon'], d=1.28, dx=.12, vise=1.44, av=.06, lens=28, focus=co('boulon'))
    pres('q1', f_['klaxon'], d=1.60, dx=-.25, vise=1.44, lens=31, focus=co('klaxon'))
    pres('r1', f_['turbine'], d=1.55, dx=.22, vise=1.46, lens=32, focus=co('turbine'))
    pres('s1', f_['ampoule'], d=1.50, dx=-.25, vise=1.46, lens=33, focus=co('ampoule'))
    pres('t1', f_['cric'], d=1.22, dx=.18, vise=1.44, lens=27, focus=co('cric'))
    S('u1', (-1.12, 2.58, 1.04), (-1.18, 2.66, 1.04), (-1.32, 3.50, 1.06), lens=25, focus=co('puce'))
    S('v1', (-3.4, -.6, 3.0), (-2.6, -.4, 2.75), (.1, 4.6, .95), lens=25, fstop=8)
    S('v2', (-2.35, 2.66, 1.50), (2.25, 2.66, 1.50), (-2.35, 3.95, 1.36), (2.25, 3.95, 1.36), lens=21, fstop=5.6, lineaire=True)
    S('w1', (.22, -.45, 1.44), (.18, -.30, 1.44), (0, .95, 1.44), lens=31, focus=co('hero_n'))
    fixe('x1', (.84, -.44, 1.36), (1.20, 1.22, 1.24), lens=31, focus=co('boulon'))
    S('x2', (1.02, -.10, 1.40), (1.08, .02, 1.40), (1.20, 1.22, 1.33), lens=31, focus=co('boulon'))
    S('z1', (6.35, -2.45, 1.36), (6.28, -2.28, 1.34), (6.22, -1.0, 1.26), lens=31, focus=co('klaxon'))
    fixe('z2', (5.80, -2.35, 1.42), (6.18, -1.0, 1.36), lens=31, focus=co('klaxon'))
    S('cc1', (-.72, -.68, 1.44), (-.66, -.55, 1.44), (-.42, 1.02, 1.42), lens=31, focus=co('hero_n'))
    fixe('dd1', (-.62, -.12, 1.44), (-.86, 1.12, 1.48), lens=33, focus=co('maman'))
    S('dd2', (.10, -1.55, 1.62), (.10, -1.35, 1.60), (.10, 1.25, 1.30), lens=24, fstop=8)
    fixe('dd3', (-1.08, -.05, 1.44), (-.87, 1.12, 1.50), lens=35, focus=co('maman'))
    S('ee1', (.02, -.25, 1.44), (.02, -.10, 1.45), (0, .95, 1.46), lens=33, focus=co('hero_n'))
    S('ee2', (-1.75, -.42, 1.46), (1.75, -.42, 1.46), (-1.75, 1.3, 1.36), (1.75, 1.3, 1.36), lens=28, fstop=5.6, lineaire=True)
    S('ee3', (0, -1.1, 1.75), (0, -2.3, 4.4), (0, 1.3, 1.25), (0, 3.2, .7), lens=26, fstop=8)
    S('ff1', (-1.45, -.25, 1.44), (-1.50, -.10, 1.44), (-1.65, 1.28, 1.48), lens=32, focus=co('turbine'))
    S('ff2', (-1.25, -.72, 1.46), (-1.12, -.62, 1.46), (-.80, 1.15, 1.38), lens=28, fstop=5.6)
    epaule('gg1', HG, INg, cote=-1, recul=.85, ecart=.78, z=1.66, vise=1.40, lens=27, focus=co('inspecteur'))
    S('gg2', (-.62, -2.15, 1.62), (-.60, -2.0, 1.60), (.15, 1.2, 1.26), lens=26, fstop=8)
    S('gg3', (.02, .35, 1.42), (.06, .18, 1.42), (.25, -1.05, 1.50), lens=32, focus=co('inspecteur'))
    S('hh1', (.42, .22, 1.44), (.38, .06, 1.45), (.25, -1.05, 1.52), lens=35, focus=co('inspecteur'))
    S('hh2', (.55, .28, 1.22), (.48, .06, 1.16), (.10, -1.05, 1.05), lens=37, focus=co('inspecteur'))
    S('ii1', (.35, -.48, 1.42), (.28, -.32, 1.43), (.02, .95, 1.45), lens=32, focus=co('hero_n'))
    epaule('ii2', INg, HG, cote=1, recul=.72, ecart=.78, z=1.66, vise=1.40, lens=27, focus=co('hero_n'))
    S('jj1', (.10, .35, 1.42), (.10, .60, 1.42), (.25, -1.20, 1.40), lens=30, focus=co('inspecteur'))
    S('jj2', (.36, -.12, 1.50), (.32, -.26, 1.50), (.25, -1.30, 1.50), lens=35, focus=co('inspecteur'))
    gt, g0 = LR.boule('goutte11', (0, 0, 0), .022, LR.uni('#5ac8ff', .15, 0, .35), (.8, .8, 1.35)), w(35, 'coule') - .15; k.bouger(gt, [(0, (.25, -1.17, 1.51)), (g0, (.25, -1.17, 1.51)), (g0 + 1.0, (.24, -1.17, 1.30)), (g0 + 1.25, (.24, -1.17, .92))]); k.voir([gt], (g0, FIN['jj2']))
    S('kk1', (.50, -.62, 1.02), (.52, -.48, 1.02), (.62, .82, 1.06), lens=32, focus=co('puce'))
    S('ll1', (.45, .12, 1.10), (.40, .02, 1.02), (.18, -1.20, 1.00), lens=33, focus=co('inspecteur'))
    S('ll2', (-.10, .16, .66), (-.06, .06, .56), (.16, -.80, .30), lens=30, fstop=5.6)
    fixe('ll3', (.72, .55, .85), (.38, -1.0, .92), lens=28, fstop=5.6)
    S('ll4', (.05, .22, 1.40), (.10, .02, 1.42), (.25, -1.30, 1.50), lens=33, focus=co('inspecteur'))
    S('mm1', (.05, .15, .95), (.10, .30, 1.35), (.10, -1.25, .45), (.25, -1.30, 1.36), lens=30, focus=co('humain11'))
    S('mm2', (-.66, -2.50, 1.62), (-.62, -2.30, 1.60), (.15, 1.2, 1.26), lens=26, fstop=8)
    fixe('nn1', (.18, .02, 1.42), (.25, -1.30, 1.44), lens=32, focus=co('humain11'))
    fixe('nn2', (.18, .02, 1.42), (.25, -1.30, 1.44), lens=32, focus=co('humain11'))
    S('oo1', (.55, .12, 1.44), (.50, -.02, 1.44), (.25, -1.30, 1.44), lens=33, focus=co('humain11'))
    S('oo2', (-.15, .10, 1.40), (-.10, -.02, 1.41), (.25, -1.30, 1.40), lens=31, focus=co('humain11'))
    S('oo3', (.62, -.36, 1.44), (.55, -.44, 1.44), (.25, -1.30, 1.44), lens=34, focus=co('humain11'))
    S('pp1', (-3.35, -1.85, 1.50), (-3.30, -1.60, 1.50), (-3.0, 2.3, 1.20), lens=28, fstop=8)
    S('pp2', (.10, .02, 1.42), (.14, -.12, 1.43), (.25, -1.30, 1.45), lens=34, focus=co('humain11'))
    S('pp3', (.30, -.10, 1.44), (.28, -.42, 1.44), (.25, -1.30, 1.44), lens=36, focus=co('humain11'))
    S('qq1', (.32, -.10, 1.26), (.29, -.28, 1.18), (.25, -1.30, 1.10), lens=37, focus=co('humain11'))
    S('qq2', (.05, -.02, 1.22), (.03, .06, 1.20), (0, .95, 1.16), lens=36, focus=co('hero_n'))
    S('ww1', (61.15, -2.15, 1.62), (60.75, -1.75, 1.48), (59.95, 0, 1.05), lens=30, fstop=8)
    S('ww2', (59.98, -1.02, 1.16), (59.95, -.92, 1.12), (59.88, 0, 1.04), lens=38, fstop=8)
    S('ww3', (59.95, -.98, 1.02), (60.0, -.80, .66), (59.90, 0, .92), (60.02, 0, .56), lens=38, fstop=8)
    s.C.installer(); FI = (.2, -3, 1.45)
    VISE = {'hero': [[0, (.3, 0, 1.4)], [R['a2'], (1.6, 2.9, 1.3)], [R['a3'], 'turbine'], [R['c1'], (.3, 1.4, .6)], [R['c2'], (.8, 0, 1.4)], [R['d1'], 'inspecteur'], [R['e1'], (0, -4, 1.4)], [R['e2'], (.4, 0, .3)], [R['f1'], 'inspecteur'], [R['h1'], (.2, .9, .1)], [R['i1'], (-.8, -1.5, 1.8)], [R['j2'], 'inspecteur'], [R['k1'], (-.9, 0, 1.9)], [R['k2'], (.9, 0, 1.5)], [R['k4'], (.6, 1.2, .9)], [R['k3'], (.02, .9, 1.35)], [R['n1'], (0, -4, 1.4)]],
            'hero_n': [[0, (2.4, .8, .2)], [R['v1'], 'boulon'], [R['w1'], (1.2, -.6, 1.4)], [R['x1'], 'boulon'], [R['cc1'], 'maman'], [R['ee1'], (-1.2, -.6, 1.4)], [R['ee2'], (.8, -1.2, 1.4)], [R['ff1'], 'turbine'], [R['gg1'], 'inspecteur'], [R['mm1'], 'humain11'], [R['qq2'], (.1, -.4, .9)]],
            'insp_g': (.3, -.4, .8), 'insp_t': 'hero_n', 'inspecteur': [[0, (0, 2.5, 1.4)], [R['d1'], 'hero'], [R['i2'], (.4, .3, .9)], [R['j1'], (.2, -1, 1.4)], [R['j2'], 'hero'], [R['w1'], 'hero_n'], [R['gg3'], (.7, .8, 1.4)], [R['hh1'], (-.6, .6, .9)], [R['ii1'], 'hero_n'], [R['jj2'], (.3, 0, 2.2)], [R['kk1'], 'puce'], [R['ll1'], (.3, -.4, .8)], [R['ll4'], 'hero_n']], 'humain11': [[0, (.3, 1, 1.3)], [R['nn2'], 'hero_n'], [R['pp1'], (-3, 2.4, 1.3)], [R['pp2'], 'hero_n'], [R['qq1'], (.3, -.4, .9)]],
            'puce': [[0, 'hero'], [R['u1'], (-.9, 1.5, 1.2)], [R['w1'], 'hero_n'], [R['gg1'], 'inspecteur'], [R['mm1'], 'humain11']], 'klaxon': [[0, 'hero'], [R['q1'], (1.4, 1.6, 1.4)], [R['w1'], 'hero_n'], [R['z1'], (6.6, -2.0, .9)], [R['z2'], (5.4, -2.2, 1.5)], [R['cc1'], 'hero_n'], [R['gg1'], 'inspecteur'], [R['mm1'], 'humain11']], 'passant1': (.2, -2, 1.4),
            **{n: [[0, 'hero'], [t_, (x_, 1.4, 1.4)], [R['w1'], 'hero_n'], [R['gg1'], 'inspecteur'], [R['mm1'], 'humain11']] for n, t_, x_ in (('boulon', R['o1'], .4), ('turbine', R['r1'], -.3), ('ampoule', R['s1'], 2.3), ('cric', R['t1'], -2.2), ('maman', R['dd1'], -.4))}}
    VISE['hero_o'] = VISE['hero']

if s.dec == 'B':
    P = LR.boulangerie(s.sc); LR.lumiere(s.sc); px, py, pz = P['poubelle']; BA, BP = (-.62, 3.28, .02), (1.18, 3.22, .02); s.cartes(JS, {'boulon': BA}); s.placer('boulon', [(0, BA), (R['y2'], BP)])
    c, t = k.groupe('chute_cr', 'pp_c'), w(24, 'croissant') + .45; k.bouger(c, [(0, (0, 0, 1.1)), (t - .34, (0, 0, 1.1)), (t, (0, 0, 0)), (t + .10, (0, 0, .07)), (t + .20, (0, 0, 0))]); k.voir([o for o in bpy.data.objects if o.name.startswith('pp_c')], (t - .34, D))
    LR.serviette_poubelle(k, P['poubelle'], R['y3'] - .15, R['y3'] + .70, (R['y3'], D))
    pres('y1', BA, d=1.65, dx=.35, vise=1.38, z=1.50, av=.16, lens=31, focus=co('boulon')); fixe('y2', (2.75, .85, 1.62), (1.38, 2.75, 1.26), lens=27, fstop=5.6); S('y3', (1.35, 1.32, 1.60), (1.45, 1.42, 1.52), (px, py, .88), lens=33, fstop=5.6)
    s.C.installer(); VISE = {'boulon': [[0, (0, 1.5, 1.4)], [R['y2'], (2.6, 1.2, 1.4)]]}

if s.dec == 'M':
    P = LR.amphi(s.sc); LR.lumiere(s.sc); PR = (.15, 4.35, .10); s.cartes(JS, {'ampoule': PR, 'g3': (-1.15, 4.45, .10), 'g5': (1.35, 4.40, .10), 'g8': (-1.95, 4.35, .10)})
    S('aa1', (.42, 1.95, 1.62), (.36, 2.15, 1.62), (.10, 4.35, 1.62), lens=27, fstop=5.6); s.C.installer(); VISE = {'ampoule': (.5, 1, 1.6), 'g3': 'ampoule', 'g5': 'ampoule', 'g8': 'ampoule'}

if s.dec == 'C':
    P = LR.garage(s.sc, FPS, D); LR.lumiere(s.sc); CR = (2.05, 1.10, 0); s.cartes(JS, {'cric': CR})
    def grille(d, w_, h): d.rounded_rectangle([190, 400, 410, 560], 34, fill='#ff7a6a', outline=LR.ENCRE, width=9); d.rectangle([230, 392, 370, 408], fill=LR.ENCRE); [d.ellipse([x - 12, 455, x + 12, 482], fill=LR.ENCRE) for x in (255, 345)]; d.arc([270, 480, 330, 525], 10, 170, fill=LR.ENCRE, width=8)
    LR.image('fiche_gp', V._affiche('fiche_gp', [('CONTRÔLE N° 1', 66, 70), ('MODÈLE :', 60, 190), ('GRILLE-PAIN', 92, 300)], 600, 620, '#fffdf4', LR.ENCRE, '#4fc0a0', grille), .46, .475, (2.72, 1.46, .952), (0, 0, .05), emit=.15)
    pres('bb1', CR, d=1.40, dx=-.25, vise=1.42, focus=co('cric')); S('bb2', (2.62, .92, 1.52), (2.66, 1.05, 1.44), (2.72, 1.46, .95), lens=35, fstop=5.6); s.C.installer(); VISE = {'cric': (1.5, -.4, 1.4)}

if s.dec == 'F':
    import decor_appart as AP
    P = LR.appart_soir(s.sc, heure='22:00'); LR._effacer('tb_pois', 'tb_pois_b', 'tb_pois_e', 'tb_rev', 'tb_rev_f', 'tb_rev_c', 'tb_rev_p', 'tb_rev_a', 'tb_mou', 'tb_mou_p', 'ar_lc', 'ar_l'); AP._decorer('BIENVENUE'); PO = LR.porte_ouverte(); z = .762
    BU = V.bulle((-2.72, .10, 0), r=.92)['dedans']; LR._effacer('bu_f1', 'bu_f2', 'bu_f3', 'bu_g', 'bu_c', 'bu_gn', 'bu_pt', 'bu_ref')
    HE, HU, MA, PU = (-.22, 2.05, 0), (.50, 2.05, 0), (-1.05, 1.98, 0), (BU[0], BU[1] + .12, BU[2]); LEa = (PO[0] - .05, PO[1] - .10, 0)
    s.cartes(JS, {'hero': HE, 'humain11': HU, 'maman': MA, 'puce': PU, 'boulon': (1.30, 2.02, 0), 'klaxon': (1.35, .55, 0), 'turbine': (-1.75, 1.30, 0), 'cric': (2.15, 1.55, 0), 'ampoule': (2.45, .75, 0), 'lea': LEa})
    k.seulement('lea', 'ad1'); s.placer('klaxon', [(0, (-1.55, .15, 0)), (R['tt1'], (1.35, .55, 0))]); s.visible('klaxon', [(0, R['rr2']), (R['tt1'], R['uu1'])]); s.visible('turbine', [(0, R['rr2']), (R['uu1'], R['vv1'])]); s.visible('ampoule', [(0, R['rr2']), (R['tt1'], R['uu1'])]); s.visible('cric', [(0, R['xx1'])]); s.visible('boulon', [(0, R['xx1'])]); s.visible('maman', [(0, R['ss1']), (R['vv1'], R['vv2']), (R['vv3'], R['zz1']), (R['zz3'], R['ac1'])])
    # Puce rebondit dans la bulle ; quarante croissants ratés ; deux assiettes ; la machine
    pu = co('puce')
    for i in range(int(D * 2) + 2): pu.location.z = BU[2] + (.30 if i % 2 else 0); pu.keyframe_insert('location', frame=F(i * .26))
    import decor_boulangerie as BO
    LR.cylindre('pl_cr', (1.02, 1.36, z), .26, .20, .03, LR.uni('#fff6e4', .4), 40, .01); [BO.croissant(f'crf{i}', (1.02 + .13 * math.cos(i * 1.05 + j), 1.36 + .11 * math.sin(i * 1.05 + j), z + .06 + .07 * j), 1.15) for j, n in enumerate((6, 5, 3, 1)) for i in range(n)]; LR._effacer('ar_ma', 'ar_so', 'ar_man', 'ar_leg')
    as_ = []
    for x, y in ((-.24, 1.14), (.48, 1.14)): as_ += [LR.cylindre('as', (x, y, z), .085, .165, .085, LR.uni('#ffffff', .3), 40, .008), LR.cylindre('as_b', (x, y, z + .060), .154, .167, .014, LR.uni('#5ac8e8', .3), 40, 0), LR.cylindre('as_s', (x, y, z + .0855), .148, .148, .003, LR.uni('#ff9a2e', .3, 0, .2), 36, 0)] + [LR.boule('as_l', (x + .08 * math.cos(a), y + .07 * math.sin(a), z + .088), .020, LR.uni(q, .5), seg=10) for a, q in ((.4, '#5cc85a'), (2.0, '#ff6a3a'), (3.6, '#ffe27a'), (5.1, '#5cc85a'))]
    k.voir(as_, (R['vv2'], D)); mx = LR.machine_3d(FPS, (.13, 1.20, z), w(51, 'affiche') + .20)
    LR.image('rapport', V._affiche('rapport', [('RAPPORT', 100, 80), ('HUMAINS TROUVÉS :', 62, 220), ('0', 170, 360), ('MACHINE CASSÉE', 70, 520)], 620, 620, '#fffdf4', LR.ENCRE, '#e8203a'), .40, .40, (.62, 1.18, z + .006), (0, 0, -.12), emit=.12); k.voir([bpy.data.objects['rapport']], (R['ss1'], R['tt1']))
    S('rr1', (2.35, -1.55, 2.15), (2.05, -1.30, 2.05), (-.35, 1.7, 1.12), lens=25, fstop=8)
    S('rr2', (1.02, .10, 1.55), (.98, .28, 1.50), (.92, 1.75, 1.18), lens=30, fstop=5.6)
    S('ss1', (.72, .68, 1.42), (.68, .80, 1.42), (.48, 2.05, 1.38), lens=32, focus=co('humain11'))
    S('ss2', (.62, .62, 1.42), (.62, .74, 1.34), (.62, 1.18, .78), lens=36, fstop=5.6)
    fixe('tt1', (1.05, -.85, 1.42), (1.35, .55, 1.44), lens=31, focus=co('klaxon'))
    fixe('uu1', (-1.85, -2.35, 1.30), (-2.55, .15, 1.12), lens=29, fstop=8)
    S('vv1', (-.45, .35, 1.42), (-.48, .48, 1.42), (-.62, 2.0, 1.38), lens=30, focus=co('maman'))
    S('vv2', (.10, .22, 1.42), (.12, .38, 1.34), (.12, 1.20, .78), lens=30, fstop=5.6)
    S('vv3', (-.92, .62, 1.22), (-.95, .74, 1.24), (-1.05, 1.98, 1.20), lens=34, focus=co('maman'))
    S('xx1', (.12, .22, 1.40), (.13, .34, 1.40), (.13, 2.05, 1.30), lens=31, fstop=5.6)
    fixe('xx2', (.30, .78, 1.42), (.48, 2.05, 1.42), lens=33, focus=co('humain11'))
    S('zz1', (.62, .38, 1.12), (.42, .46, 1.06), mx, lens=33, fstop=5.6)
    S('zz2', (.12, .62, 1.0), (.12, .74, .96), mx, lens=35, fstop=5.6)
    S('zz3', (.10, .12, 1.36), (.10, .02, 1.40), (.12, 2.05, 1.30), lens=29, fstop=5.6)
    S('ac1', (-.35, -1.35, 1.60), (.15, -1.0, 1.55), (1.6, 2.4, 1.15), lens=25, fstop=8)
    S('ac2', (1.35, -.20, 1.42), (2.25, .95, 1.36), (PO[0], PO[1], 1.15), lens=28, fstop=8)
    fixe('ad1', (2.55, 1.15, 1.36), (LEa[0], LEa[1], 1.36), lens=31, focus=co('lea')); s.C.installer()
    VISE = {'hero': [[0, 'humain11'], [R['rr2'], (1.0, 1.36, .9)], [R['ss1'], 'humain11'], [R['vv1'], 'maman'], [R['xx1'], 'humain11'], [R['zz1'], (.13, 1.2, .9)], [R['zz3'], 'humain11'], [R['ac1'], PO]], 'humain11': [[0, 'hero'], [R['ss1'], (.62, 1.1, .8)], [R['vv1'], 'maman'], [R['xx1'], 'hero'], [R['zz1'], (.13, 1.2, .9)], [R['zz3'], (.13, 1.2, .9)], [R['ac1'], PO]], 'maman': [[0, 'hero'], [R['zz3'], PO]], 'puce': (-1.6, -2, 1.3), 'boulon': [[0, 'hero']], 'klaxon': [[0, 'turbine'], [R['tt1'], (-2.6, 0, 1.2)]], 'turbine': 'hero', 'cric': 'hero', 'ampoule': 'hero', 'lea': (2.7, .8, 1.4)}
s.rendre(VISE, None)
