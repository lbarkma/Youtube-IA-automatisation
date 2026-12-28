# Short « Et si tout le monde t'OUBLIAIT à minuit… sauf UNE personne ? » (9:16) : S = le salon et ses photos, G = le perron (Léa et sa boîte), K = la cuisine de Maman et son frigo couvert de mots.
# L'idée se voit sans le son : sur la photo de famille ta silhouette s'efface, l'heure bat en haut (23:12), et toi tu regardes ça, les mains sur la tête.
# Usage : FR=1,2,… python 3_scene.py S|G|K <sortie>   (essais : PLAN=a0,e2:.9 PCT=50)
import math, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI.parents[1]), str(ICI)]
from PIL import Image
import temps
from temps import D, DEB as R, E, F, FIN, FPS, T, w
import cartes_toi
from decor_banc import decalque
from decor_hall_gare import image
from decor_maison_campagne import boite, cylindre, tuyau, uni
from fondu_toi import fondu
from scene_main import Scene
s = Scene(temps, '/tmp/min'); S, co = s.plan, s.co; JS = f'/tmp/min/p_{s.dec}.json'; F0, FA = 1.42, 1.24; cartes_toi.INCLINE_MAX = 12.0; R90 = math.pi / 2; PH = lambda n: str(ICI / f'photos/{n}.png')
def pres(n, ob, p, dx, d0, d1, dz=0., z=None, lens=28, vx=0.):
    h = z or F0; S(n, (p[0] + dx, p[1] - d0, h + .02), (p[0] + dx * .85, p[1] - d1, h + .02), (p[0] + vx, p[1], h + dz), lens=lens, focus=co(ob))
def vu(nom, *pl): s.visible(nom, [(R[a], R[b] if b else D) for a, b in pl])   # visible seulement pendant ces plans
def montre(objs, *pl):
    """Objets du décor visibles seulement pendant ces plans."""
    b = [0] + [x for a, z in pl for x in (R[a], R[z] if z else D)] + [D]; s.cacher(objs, [(x, y) for x, y in zip(b[::2], b[1::2]) if y > x])

if s.dec == 'S':
    import decor_canape as CA
    P = CA.salon(s.sc, mur='#58a8b8', canape='#ffb84a', coussins=('#ff6f8a', '#7a5ad8'), affiches=(), photos=[(PH('famille'), -.36, 1.80, 1.02), (PH('ski'), .56, 2.02, .50), (PH('ecole'), .56, 1.52, .50)]); CA.lumiere(s.sc)
    HE, TA, HA = (.16, 1.30, 0), P['g'], P['d']; TH, MA, LE = (-.60, 1.10, 0), (.0, 1.30, 0), (.60, 1.10, 0)
    for o, n, a in zip(P['photos'], ('famille', 'ski', 'ecole'), (.52, R['a2'] + .10, R['a2'] + .35)): fondu(o, PH(n + '_sans'), FPS, [(a, 0), (a + .75, .92)])
    s.cartes(JS, {'hero': HE, 'hassis': HA, 'tassis': TA, 'theo': TH, 'maman': MA, 'lea': LE}); vu('hero', ('a1', 'b1')); vu('hassis', ('c1', 'd1')); vu('tassis', ('c1', 'd1')); [vu(n, ('b1', 'c1')) for n in ('theo', 'maman', 'lea')]
    s.placer('hero', [(0, HE), (R['a1'], (.10, 1.10, 0)), (R['a2'], (-.10, 1.05, 0))])
    S('a0', (-.36, .92, 1.74), (-.36, 1.16, 1.76), (-.36, 2.7, 1.74), lens=26, fstop=11); pres('a1', 'hero', (.10, 1.10, 0), -.06, 1.50, 1.36, .12); S('a2', (.06, -.35, 1.60), (.06, -.10, 1.62), (.06, 2.7, 1.68), lens=26, fstop=11)
    S('b1', (.0, -1.12, 1.50), (.0, -.92, 1.50), (.0, 1.2, 1.44), lens=24, fstop=9); S('c1', (.0, -.62, 1.40), (.0, -.45, 1.38), (.0, 1.8, 1.30), lens=24, fstop=9); pres('c2', 'tassis', TA, .08, 1.62, 1.36, .10, z=FA); pres('c3', 'tassis', TA, -.04, 1.40, 1.30, .06, z=FA)
    VISE = {'hero': [[0, (-.36, 6, 1.6)], [R['a1'], (.0, -.6, 1.44)], [R['a2'], (-.2, 6, 1.6)]], 'theo': [[0, (.0, -1.5, 1.44)]], 'maman': [[0, (.0, -1.5, 1.44)]], 'lea': [[0, (.0, -1.5, 1.44)]], 'hassis': [[0, 'tassis']], 'tassis': [[0, 'hassis'], [R['c3'], (.3, .2, 1.0)]]}

if s.dec == 'G':
    import decor_porte as PO
    P = PO.perron(s.sc); PO.lumiere(s.sc); HE, LE = P['g'], P['d']; LX = (.0, 1.55, 0); bx, by = LE[0] - .02, LE[1] - .30
    # la boîte à chaussures pleine de photos, puis la photo de la plage dans ses mains
    bo, bi = uni('#ff8a3a', .7), uni('#c85a1e', .8); a, b, y0, y1, z0, z1 = bx - .20, bx + .20, by - .13, by + .13, .80, .98; B = [boite('bs', p, q, bo, .006) for p, q in (((a, y0, z0), (b, y0 + .012, z1)), ((a, y1 - .012, z0), (b, y1, z1)), ((a, y0, z0), (a + .012, y1, z1)), ((b - .012, y0, z0), (b, y1, z1)))] + [boite('bs_f', (a, y0, z0), (b, y1, z0 + .02), bi, 0)]
    for i, (n, x, dz, r) in enumerate((('famille', -.06, .07, .05), ('ski', .07, .05, -.10), ('ecole', -.08, .02, .12), ('plage', .05, .0, -.04), ('famille', -.02, -.04, .02))): o = image(f'bp{i}', PH(n), .25, .20, (bx + x, y1 - .035 - .042 * i, z1 + dz), (R90 - .16, r, 0), emit=.12); fondu(o, PH(n + '_sans'), FPS, [(0, .55), (R['d2'], .55), (R['e1'], .85)]); B.append(o)
    montre(B, ('d1', 'e1')); pl = image('plage', PH('plage'), .46, .366, (LX[0], LX[1] - .20, .98), (R90 - .10, .03, 0), emit=.15); fondu(pl, PH('plage_sans'), FPS, [(R['e1'], .30), (R['e2'] + .3, .35), (R['e3'], .80)]); montre([pl], ('e1', 'f1'), ('v3', 'z'))
    s.cartes(JS, {'lea': LE, 'hero': HE}); s.placer('lea', [(0, LE), (R['e1'], LX)]); vu('lea', ('d1', 'f1'), ('v3', 'z')); vu('hero', ('d1', 'd2'))
    S('d1', (.0, -1.05, 1.52), (.0, -.85, 1.50), (.0, 1.6, 1.36), lens=24, fstop=9); S('d2', (bx + .03, by - .30, 1.66), (bx + .02, by - .25, 1.58), (bx, by - .01, .92), lens=26, fstop=11)
    pres('e1', 'lea', LX, .06, 1.62, 1.42, -.04); S('e2', (LX[0] - .02, LX[1] - 1.34, 1.22), (LX[0], LX[1] - 1.16, 1.20), (LX[0], LX[1] - .1, 1.16), lens=27, fstop=11); pres('e3', 'lea', LX, -.06, 1.50, 1.30, -.02); pres('v3', 'lea', LX, .04, 1.75, 1.60, -.06)
    VISE = {'lea': [[0, 'hero'], [R['e1'], (-.2, .3, 1.2)], [R['e3'], (-.2, -.2, 1.40)], [R['v3'], (.0, -.8, 1.42)]], 'hero': [[0, 'lea']]}

if s.dec == 'K':
    import decor_cuisine_famille as CF
    J, RO, BL, VE = '#fff3a0', '#ffb8d0', '#b8e8ff', '#c8f0b0'
    MOTS = [(['TU AS', 'UN FILS'], J), (['IL DORT', 'AVEC LA', 'LUMIÈRE'], RO), (['PAS DE', 'FROMAGE', 'DANS SES', 'PÂTES'], BL), (['IL A PEUR', 'DES', 'ABEILLES'], VE), (['OUVRE-', 'LUI'], J), (['IL AIME', 'LE VERT'], RO), (['EMBRASSE-', 'LE'], BL), (['IL RIT', 'FORT'], VE), (["C'EST", 'TON FILS'], J), (['IL EST', 'GENTIL'], RO), (['2 SUCRES', 'DANS SON', 'CAFÉ'], J), (['APPELLE-', 'LE'], VE)]
    P = CF.cuisine(s.sc, 'soir', mots=MOTS, heure=(23, 59)); CF.lumiere(s.sc, 'soir'); montre([o for o in s.sc.objects if o.name.startswith('ho')], ('l1', 'l2')); N = P['mots']; pos = [tuple(o.location) for o in N]
    for i, o in enumerate(N):
        t = R['l3'] + .10 + .10 * i if i else R['l3'] + .55; k = [(t, 0), (t + .5, .82)]
        if not i: k += [(R['m2'] + .08, .82), (R['m2'] + .85, 0), (R['m3'], .70), (R['m3'] + .75, 0)]
        fondu(o, MOTS[i][1], FPS, k)
    # la main de Maman qui repasse sur les lettres (pointe du feutre = (70, 640) sur 900)
    H = decalque('main', Image.open(PH('main')), .26, .26, (0, 0, 0), (R90, 0, 0), emit=.12); montre([H], ('m2', 'm4')); x0, y_, z0 = pos[0]
    for pl in ('m2', 'm3'):
        for i in range(21): u = i / 20; l = min(1, int(u * 2)); v = u * 2 - l; H.location = (x0 - .080 + .155 * v + .26 * 380 / 900, y_ - .03, z0 + .048 - .10 * l + .014 * math.sin(i * 2.1) + .26 * 190 / 900); H.keyframe_insert('location', frame=F(R[pl] + .06 + .78 * u))
    # la casserole de pâtes et les deux assiettes déjà sorties
    al, pa = uni('#e8303a', .35), uni('#ffd76a', .5); cylindre('cs', (.02, 1.36, .762), .17, .18, .17, al, 48, .012); cylindre('cs_i', (.02, 1.36, .90), .160, .160, .02, pa, 40, 0); [boite('cs_a', (.02 + q * .24 - .05, 1.34, .87), (.02 + q * .24 + .05, 1.38, .895), uni('#3a3050', .5), .01) for q in (-1, 1)]
    [tuyau('pat', [(.02 + r * math.cos(q + k * .5), 1.36 + r * math.sin(q + k * .5), .93 + .018 * math.sin(k * 1.7 + q) + .02 * (.12 - r) * 8) for k in range(8)], .009, pa, 8) for r in (.03, .06, .09, .12) for q in (0, 1.6, 3.1, 4.7)]
    [(cylindre('pt', (x, 1.16, .762), .10, .155, .016, uni('#ffffff', .2), 44, .005), cylindre('pt2', (x, 1.16, .776), .075, .11, .007, uni('#8fc4ea', .25), 40, .002), boite('fo', (x - .20, 1.08, .764), (x - .185, 1.26, .770), uni('#c8d0e0', .25, .7), .002)) for x in (-.40, .44)]
    MA, HE = (.62, 1.72, 0), (-.40, 1.82, 0); MT = (.0, 1.86, 0)
    s.cartes(JS, {'maman': MA, 'hero': HE}); s.placer('maman', [(0, MA), (R['v1'], MT), (R['z'], MA)]); vu('maman', ('f1', 'g1'), ('i1', 'j1'), ('k1', 'k2'), ('m1', 'm2'), ('m4', 'n1'), ('n2', 'v3'), ('z', None)); vu('hero', ('f1', 'f2'), ('h1', 'i1'), ('j1', 'k1'), ('n1', 'v1'), ('z', None))
    fx = 1.27; mot = lambda n, i, d0=.66, d1=.52: S(n, (pos[i][0] - .02, pos[i][1] - d0, pos[i][2]), (pos[i][0], pos[i][1] - d1, pos[i][2]), (pos[i][0], pos[i][1], pos[i][2] + .01), lens=27, fstop=11)
    S('f1', (.20, -.95, 1.58), (.24, -.72, 1.56), (.24, 1.8, 1.40), lens=24, fstop=9); S('f2', (.55, .10, 1.56), (.66, .26, 1.55), (.92, 2.0, 1.48), lens=26, fstop=9); S('g1', (1.12, .55, 1.48), (1.20, .80, 1.48), (fx, 2.04, 1.42), lens=26, fstop=11); mot('g2', 0); mot('g3', 1); mot('g4', 2, .66, .48)
    pres('h1', 'hero', HE, .08, 1.62, 1.44, .06); pres('i1', 'maman', MA, -.06, 1.62, 1.48, .06); pres('i2', 'maman', MA, .06, 1.50, 1.26, .04); pres('j1', 'hero', HE, -.06, 1.50, 1.32, .04); pres('k1', 'maman', MA, -.06, 1.60, 1.42, .06); S('k2', (.05, -.02, 1.56), (.03, .14, 1.46), (.02, 1.26, .84), lens=24, fstop=11)
    S('l1', (.05, 1.62, 2.10), (.05, 1.86, 2.16), (.05, 2.7, 2.24), lens=26, fstop=11); S('l2', (1.12, .62, 1.48), (1.18, .74, 1.48), (fx, 2.04, 1.42), lens=26, fstop=11); S('l3', (1.18, .78, 1.52), (1.20, 1.02, 1.54), (fx, 2.04, 1.50), lens=26, fstop=11)
    S('m1', (.30, .18, 1.56), (.36, .30, 1.55), (.74, 2.0, 1.48), lens=26, fstop=9); mot('m2', 0, .62, .56); mot('m3', 0, .54, .48); pres('m4', 'maman', MA, .10, 1.42, 1.28, .04)
    pres('n1', 'hero', HE, .0, 1.45, 1.22, .04); S('n2', (.20, -.80, 1.58), (.24, -.58, 1.56), (.24, 1.8, 1.42), lens=24, fstop=9); S('v1', (.0, -.45, 1.52), (.0, -.28, 1.50), (.0, 1.8, 1.32), lens=24, fstop=9); S('z', (.20, -.62, 1.56), (.22, -.56, 1.56), (.24, 1.8, 1.42), lens=24, fstop=9)
    VISE = {'maman': [[0, (1.1, 3.2, 1.6)], [R['i1'], (.0, .6, 1.42)], [R['k1'], (.1, .5, 1.35)], [R['l1'], (1.1, 3.2, 1.6)], [R['m4'], (1.3, 1.5, 1.6)], [R['n1'], (1.1, 3.2, 1.6)], [R['v1'], (.1, -.4, 1.40)], [R['z'], (1.1, 3.2, 1.6)]],
            'hero': [[0, 'maman'], [R['j1'], (.3, .4, 1.3)], [R['n1'], (-.40, -.8, 1.44)], [R['n2'], 'maman'], [R['z'], (.1, -.8, 1.42)]]}

s.rendre(VISE)
