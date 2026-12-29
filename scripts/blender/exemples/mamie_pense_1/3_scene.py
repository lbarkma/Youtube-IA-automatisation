# Short « Et si tu entendais ta MAMIE penser ? » (9:16) : J = le jardin de Mamie, A = le marché, K = sa cuisine, H = son entrée.
# L'idée se voit sans le son : Mamie sourit, son gâteau dans les mains, et au-dessus d'elle un nuage rouge dit « C'est quoi, son prénom ? ».
# Usage : FR=1,2,… python 3_scene.py J|A|K|H <sortie>   (essais : PLAN=a0,e2:.9 PCT=50)
import math, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI.parents[1]), str(ICI)]
import bpy
import temps
from temps import D, DEB as R, E, F, FIN, FPS, T, w
import cartes_toi
from chiffres_toi import Chiffres
from decor_fac import _lampe
from decor_maison_campagne import boite, cylindre, uni
from scene_main import Scene
s = Scene(temps, '/tmp/mpe'); S, co = s.plan, s.co; JS = f'/tmp/mpe/p_{s.dec}.json'; F0 = 1.42; cartes_toi.INCLINE_MAX = 4.0 if s.dec == 'J' else 12.0; R90 = math.pi / 2
def pres(n, ob, p, dx, d0, d1, dz=0., z=None, lens=28, vx=0.):
    h = z or F0 + p[2]; S(n, (p[0] + dx, p[1] - d0, h + .02), (p[0] + dx * .85, p[1] - d1, h + .02), (p[0] + vx, p[1], h + dz), lens=lens, focus=co(ob))
def vu(nom, *pl): s.visible(nom, [(R[a], R[b] if b else D) for a, b in pl])
def montre(objs, *pl):
    """Objets du décor visibles seulement pendant ces plans."""
    b = [0] + [x for a, z in pl for x in (R[a], R[z] if z else D)] + [D]; s.cacher([q for o in objs for q in (o, *o.children_recursive)], [(x, y) for x, y in zip(b[::2], b[1::2]) if y > x])
def tombe(o, t0, t1, z):
    """Tombe du haut et se pose avec un petit rebond."""
    z1 = o.location.z
    for t, h in ((0, z), (t0, z), (t1, 0), (t1 + .06, .03), (t1 + .13, 0)): o.location.z = z1 + h; o.keyframe_insert('location', index=2, frame=F(t))
    for fc in s.C._fcs(o): [setattr(k, 'interpolation', 'LINEAR') for k in fc.keyframe_points]
X = Chiffres(s.sc, s.C, s.repo, dossier='/tmp/mpe/ch', avance=.3)
def bulle(nom, cles, a, b, ta=1.0, genre='pensee', **k): X.poser(nom, cles, haut=60, fois=genre, plages=[(R[a], R[b] if b else D)], taille=ta, **k)

if s.dec == 'J':
    import decor_maison_campagne as DM, decor_mamie as MM, nature_toi as NT
    DM.maison(s.sc); NT.ciel(s.sc, 'jour'); NT.soleil(s.sc); _lampe('visage', 90, 2.5, (1, .93, .82), (-4.9, -1.2, 2.3), (65, 0, 0))
    for o in list(bpy.data.objects):
        if o.name.split('.')[0] in ('table', 't_pied', 't_p'): o.location.y -= .18
    tx, ty, tz = -5.4, .87, .865; V = []
    for x in (tx - .15, tx + .17): V += [cylindre('verre', (x, ty, tz), .042, .050, .17, uni('#ff4a6a', .15, 0, .12), 28, .004), cylindre('verre_h', (x, ty, tz + .17), .050, .052, .022, uni('#f4fbff', .1), 28, .002), cylindre('paille', (x + .012, ty, tz + .16), .006, .006, .10, uni('#ffffff', .4), 10)]
    montre(V, ('j6', 'k1')); AS = MM.assiette((-5.14, .72, tz)) + MM.assiette((-5.66, .72, tz)); montre(AS, ('a0', 'b1'))
    MAM, HER = (-5.4, 1.34, .15), (-4.36, .62, .15); M2 = (-3.35, 1.25, .15); M3 = (-5.08, 1.30, .15)
    s.cartes(JS, {'mamie': MAM, 'hero': HER}); n = F(R['j2']) - F(R['j1'])
    s.placer('mamie', [(0, MAM), *[(R['j1'] + i / FPS, (-3.1 - .038 * i, 1.10, .15)) for i in range(n)], (R['j2'], M2), (R['j4'], M3), (R['j6'], (-5.4, 1.40, .15))]); vu('mamie', ('a0', 'j5'), ('j7', 'k1')); vu('hero', ('j4', 'j6'))
    S('a0', (-5.24, -.42, 1.72), (-5.24, -.32, 1.72), (-5.36, 1.34, 1.86), lens=30, focus=co('mamie')); S('a1', (-5.36, -.02, 1.78), (-5.37, .08, 1.78), (-5.4, 1.34, 1.84), lens=30, focus=co('mamie'))
    S('j1', (-3.0, -2.9, 1.35), (-3.35, -2.7, 1.38), (-3.9, 1.4, 1.62), lens=26, fstop=8); pres('j2', 'mamie', M2, -.08, 1.55, 1.40, -.04); pres('j3', 'mamie', M2, .08, 1.36, 1.22, .06)
    S('j4', (-4.66, -1.15, 1.60), (-4.66, -1.02, 1.60), (-4.72, 1.3, 1.58), lens=27, fstop=8); pres('j5', 'hero', HER, .06, 1.25, 1.12, .04)
    S('j6', (-5.62, -.75, 1.62), (-5.60, -.60, 1.58), (-5.10, 1.0, .82), lens=28, fstop=8); S('j7', (-4.6, -1.35, 1.50), (-4.6, -1.55, 1.52), (-5.2, 1.3, 1.52), lens=27, fstop=8)
    bulle('mamie', [(-1, "C'est quoi,|son prénom ?")], 'a0', 'b1', 1.12)
    VISE = {'mamie': [[0, (-5.0, -.6, 1.62)], [R['j1'], (-9, 1.0, 1.5)], [R['j2'], (-3.0, -.6, 1.55)], [R['j4'], 'hero'], [R['j7'], (-1.5, -.8, 1.5)]], 'hero': [[0, (-4.0, -.6, 1.2)]]}

if s.dec == 'A':
    import decor_marche as MA
    P = MA.marche(s.sc); MA.lumiere(s.sc); G, DR = (-.42, 1.35, 0), (.44, 1.42, 0); Q = P['foule']; HB = (.0, 1.30, 0); HR = (.62, 2.05, 0)
    s.cartes(JS, {'mamie': G, 'josiane': DR, 'hero': HB, 'f1': (-.60, 2.05, 0), 'f2': (.62, 2.25, 0), 'f3': (.02, 3.3, 0), 'f4': (-.85, 4.2, 0)})
    s.placer('hero', [(0, HB), (R['b3'], HR), (R['c4'], (.10, 1.40, 0))])
    vu('mamie', ('b3', 'c2'), ('c3', 'c4')); vu('josiane', ('b3', 'c1'), ('c2', 'c3')); vu('hero', ('b2', 'b3'), ('c4', 'd1')); vu('f1', ('b1', 'b3')); vu('f2', ('b1', 'b3')); vu('f3', ('b1', None)); vu('f4', ('b1', None))
    S('b1', (.0, -.75, 1.62), (.0, -.50, 1.62), (.0, 3, 1.80), lens=25, fstop=11); pres('b2', 'hero', HB, .06, 1.52, 1.34, .02)
    S('b3', (.0, -.95, 1.52), (.0, -.75, 1.52), (.0, 2, 1.56), lens=26, fstop=8); S('c1', (.12, -.18, 1.50), (.10, -.06, 1.50), (-.30, 1.4, 1.50), lens=28, focus=co('mamie')); pres('c2', 'josiane', DR, -.10, 1.45, 1.22, .06); pres('c3', 'mamie', G, .05, 1.70, 1.52, .22); pres('c4', 'hero', (.10, 1.40, 0), -.05, 1.35, 1.25, .02)
    for nom, t, ta in (('f1', 'J’ai faim.', .92), ('f2', 'Trop cher !', .92), ('f3', 'Mes pieds…', .80)): bulle(nom, [(R['b1'] - 1, t.replace('’', "'"))], 'b1', 'b3', ta, 'pensee_b')
    bulle('mamie', [(R['c3'] + .04, "On dirait|mon caniche.")], 'c3', 'c4', 1.0)
    VISE = {'mamie': [[0, 'josiane'], [R['c3'], (.7, .2, 1.5)]], 'josiane': [[0, 'mamie'], [R['c2'], (-.4, .1, 1.5)]], 'hero': [[0, (.2, -.4, 1.5)], [R['c4'], (-.3, .2, 1.4)]], 'f1': [[0, (.9, 1, 1.5)]], 'f2': [[0, (-.6, .8, 1.5)]], 'f3': [[0, (.3, 0, 1.4)]], 'f4': [[0, (1, 1.5, 1.4)]]}

if s.dec == 'K':
    import decor_cuisine_famille as CF, decor_mamie as MM
    P = CF.cuisine(s.sc, 'jour', heure=(15, 12)); CF.lumiere(s.sc); MA_, HE = (-.44, 1.78, 0), (.46, 1.80, 0); z = .768; HP = (.62, 1.25, 0)
    MM.gateau((-.38, 1.22, z), 3); MM.assiette((.37, 1.15, z), r=.175); PA = lambda a: MM.part_gateau((.37 + .012 * math.cos(math.radians(a)), 1.15 + .012 * math.sin(math.radians(a)), z + .016), math.radians(a), .135); p1 = PA(-90)
    # « Je lui en remets deux » : deux parts tombent dans ton assiette, à côté de la première
    p2, p3 = PA(150), PA(30)
    tombe(p2, R['d5'] + .14, R['d5'] + .30, 1.1); tombe(p3, R['d5'] + .44, R['d5'] + .60, 1.1); montre([p2, p3], ('d5', None))
    s.cartes(JS, {'mamie': MA_, 'hero': HE}); s.placer('hero', [(0, HE), (R['d6'], (.26, 1.74, 0)), (R['e1'], HE), (R['e3'], (.42, 1.86, 0))]); s.placer('mamie', [(0, MA_), (R['f3'], (-.10, 1.80, 0)), (R['h3'], (-.20, 1.80, 0))])
    vu('hero', ('d1', 'd3'), ('d6', 'e2'), ('e3', 'f1')); vu('mamie', ('d1', 'd2'), ('d3', 'd5'), ('e4', 'g1'), ('h3', 'h4'))
    S('d1', (.0, -.92, 1.58), (.0, -.72, 1.57), (.0, 1.8, 1.42), lens=26, fstop=8); pres('d2', 'hero', HE, -.06, 1.60, 1.42, -.04); pres('d3', 'mamie', MA_, .06, 1.55, 1.42, .0); pres('d4', 'mamie', MA_, .06, 1.75, 1.62, .22)
    S('d5', (.37, .05, 1.36), (.37, .14, 1.32), (.37, 1.15, .90), lens=30, fstop=8); S('d6', (.36, -.02, 1.62), (.36, .06, 1.62), (.34, 1.8, 1.30), lens=27, fstop=9)
    pres('e1', 'hero', HE, .06, 1.62, 1.46, -.02); S('e2', (.05, .75, 1.90), (.05, 1.15, 2.0), (.05, 2.7, 2.24), lens=30, fstop=8); pres('e3', 'hero', (.42, 1.86, 0), -.06, 1.50, 1.36, .02); S('e4', (.0, -.86, 1.56), (.0, -.74, 1.56), (.0, 1.8, 1.44), lens=26, fstop=8)
    s.cacher([o for o in s.sc.objects if o.name.split('.')[0] in ('ho', 'ho_i')], [(R['d4'], R['d5']), (R['f2'], R['g1']), (R['h3'], R['h4'])]); s.cacher([o for o in s.sc.objects if o.name.split('.')[0] in ('su', 'su_a', 'su_b')], [(R['e2'], R['e3'])])   # pas de cadran derrière une bulle
    pres('f1', 'mamie', MA_, .06, 1.62, 1.46, .02); pres('f2', 'mamie', MA_, .06, 1.80, 1.62, .18); S('f3', (.05, -.55, 1.60), (.05, -.95, 1.62), (.02, 1.8, 1.50), lens=26, fstop=8); pres('h3', 'mamie', (-.20, 1.80, 0), .05, 1.70, 1.62, .18)
    bulle('mamie', [(R['d4'] + .02, 'Il a maigri.')], 'd4', 'd5', 1.0); bulle('mamie', [(R['f2'], 'Douze minutes.')], 'f2', 'f3', .82); bulle('mamie', [(R['f3'], "La dernière fois,|c'était quinze.")], 'f3', 'g1', .80); bulle('mamie', [(R['h3'] - 1, 'mon grand')], 'h3', 'h4', 1.0, 'dit')
    VISE = {'mamie': [[0, 'hero'], [R['d4'], (.4, .3, 1.4)], [R['e4'], 'hero'], [R['f1'], (.6, .2, 1.45)], [R['f3'], (.8, -.6, 1.4)], [R['h3'], (.6, .3, 1.4)]], 'hero': [[0, 'mamie'], [R['d6'], (.34, .9, .8)], [R['e1'], (.2, .2, 1.35)], [R['e3'], (-.5, .5, 1.45)], [R['e4'], 'mamie']]}

if s.dec == 'H':
    import decor_mamie as MM, decor_porte as PO
    P = MM.entree(s.sc, FPS, [(0, 'automne'), (R['h2'], 'ete'), (R['i1'], 'automne')], heure=(15, 14)); MM.lumiere(s.sc); PO.ouvrir(P, FPS, [(0, 0), (R['h4'] - .06, 0), (R['h4'], 88), (R['i1'] - .06, 88), (R['i1'], 0), (R['m1'] - .06, 0), (R['m1'], 88)])
    PM = [o for o in bpy.data.objects if o.name.startswith('c_')]
    HD, HF = (.70, 2.38, 0), (.10, 1.75, 0); MG, HR = (-.42, 1.45, 0), (.44, 1.48, 0); TEL = tuple(P['tel']); MP_ = (.0, 2.30, 0); MK, HK = (-.36, 1.34, 0), (.30, 1.44, 0)
    s.cartes(JS, {'mamie': MG, 'hero': HD, 'hm': HK}); s.placer('mamie', [(0, MG), (R['h2'], (1.02, 2.05, 0)), (R['h4'], MP_), (R['i1'], MG), (R['k1'], (-.20, 1.22, 0)), (R['k2'], MK), (R['k3'], MG), (R['l1'], MK)]); s.placer('hero', [(0, HD), (R['g2'], HF), (R['i1'], HR)])
    vu('hero', ('g1', 'g3'), ('g5', 'h2'), ('i1', 'i2'), ('i4', 'j1')); vu('mamie', ('g3', 'g5'), ('h2', 'h3'), ('h4', 'j1'), ('k1', 'l2'), ('m1', 'm2'), ('v1', None)); vu('hm', ('k1', 'k3'), ('l1', None))
    S('g1', (.0, -.10, 1.50), (.08, .02, 1.50), (.30, 2.6, 1.40), lens=26, fstop=9); pres('g2', 'hero', HF, .06, 1.62, 1.30, .02); pres('g3', 'mamie', MG, .05, 1.78, 1.68, .20); pres('g4', 'mamie', MG, .05, 1.62, 1.40, .26); pres('g5', 'hero', HF, -.05, 1.30, 1.18, .02)
    pres('h1', 'hero', HF, .06, 1.52, 1.36, .02); S('h2', (.92, .42, 1.50), (.94, .52, 1.50), (1.10, 2.1, 1.58), lens=28, fstop=8); S('h4', (.0, .36, 1.52), (.0, .46, 1.52), (.0, 2.4, 1.60), lens=27, fstop=8)
    S('i1', (.0, -.55, 1.54), (.0, -.42, 1.54), (.0, 1.8, 1.48), lens=26, fstop=8); pres('i2', 'mamie', MG, .06, 1.50, 1.36, .02); pres('i3', 'mamie', MG, .05, 1.74, 1.66, .20); S('i4', (.0, -.55, 1.60), (.0, -.38, 1.60), (-.04, 1.8, 1.70), lens=26, fstop=8)
    S('k1', (.10, .10, 1.16), (.12, .22, 1.14), (.14, 1.44, 1.10), lens=32, fstop=8); S('k2', (.0, -.42, 1.50), (.0, -.28, 1.50), (.0, 1.6, 1.44), lens=26, fstop=8); pres('k3', 'mamie', MG, .06, 1.80, 1.66, .20)
    pres('k4', 'mamie', MG, .05, 1.70, 1.66, .20); pres('k5', 'mamie', MG, .05, 1.62, 1.50, .22); pres('k6', 'mamie', MG, .05, 1.78, 1.40, .24)
    S('l1', (-.06, -.24, 1.52), (-.08, -.06, 1.52), (-.14, 1.5, 1.52), lens=28, fstop=8); pres('l2', 'hm', HK, -.06, 1.42, 1.32, .02); S('m1', (.0, -.62, 1.54), (.0, -.48, 1.54), (.0, 1.8, 1.48), lens=26, fstop=8); pres('m2', 'hm', HK, -.04, 1.52, 1.22, .02)
    S('v1', (.04, -.36, 1.55), (.04, -.24, 1.55), (.0, 1.6, 1.52), lens=26, fstop=8); S('v2', (-.02, -.36, 1.55), (-.02, -.24, 1.55), (.0, 1.6, 1.52), lens=26, fstop=8); S('z', (.0, -.24, 1.56), (.0, -.18, 1.56), (.0, 1.6, 1.52), lens=27, fstop=8)
    pe = lambda cles, a, b, ta=1.0, **k: bulle('mamie', cles, a, b, ta, tremble=[(R[a], R[b] if b else D)], **k)
    pe([(R['g3'] + .03, 'Son prénom…')], 'g3', 'g4'); pe([(R['g4'], "C'est quoi,|son prénom ?")], 'g4', 'g5', 1.12); bulle('mamie', [(R['h2'] - 1, 'mon grand')], 'h2', 'h3', .95, 'dit'); bulle('mamie', [(R['h4'] - 1, 'mon grand')], 'h4', 'i1', 1.0, 'dit')
    pe([(R['i3'] + .02, 'Souris.')], 'i3', 'i4'); pe([(R['i4'], "Il faut pas|qu'il le voie.")], 'i4', 'j1', .95); pe([(R['k3'] + .10, '…')], 'k3', 'k4', .9)
    pe([(R['k4'], 'Paul…')], 'k4', 'k5'); pe([(R['k5'] - .5, 'Paul…'), (R['k5'] + .12, '~Paul…'), (R['k5'] + .34, '~~Paul…'), (w(23, 'son') - .1, 'Son père.'), (w(23, 'père', fin=True) + .05, '~Son père.')], 'k5', 'k6')
    t = R['k6']; pe([(t, 'Cherche.'), (t + .62, '~Cherche.'), (w(23, 'encore') - .28, 'Cherche|encore.'), (E[23] + .05, '~Cherche|~encore.')], 'k6', 'l1'); pe([(R['m1'], '…')], 'm1', 'm2', .8); pe([(R['z'], '…')], 'z', None, .8)
    VISE = {'mamie': [[0, (.5, .1, 1.5)], [R['h2'], (1.5, .9, 1.5)], [R['h4'], (.3, -.2, 1.5)], [R['i1'], 'hero'], [R['i3'], (.5, .1, 1.5)], [R['i4'], 'hero'], [R['k1'], 'hm'], [R['k3'], (.5, .1, 1.35)], [R['l1'], 'hm']], 'hero': [[0, (-.9, 12, 1.4)], [R['g2'], (-.35, .3, 1.5)], [R['h1'], (.4, .3, 1.55)], [R['i1'], 'mamie']], 'hm': [[0, 'mamie'], [R['l2'], (-.4, .3, 1.45)], [R['m1'], 'mamie'], [R['m2'], (-.05, -.4, 1.45)], [R['v1'], 'mamie']]}

s.rendre(VISE, X)
