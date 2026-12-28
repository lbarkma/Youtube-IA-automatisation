"""La même porte d'entrée vue des deux côtés, le soir (28/12), Shorts ET longues :

    import decor_porte as PO
    P = PO.couloir(sc)                 # dedans : couloir étroit, la porte rouge au bout, verrou, chaîne, œil ; la rue enneigée derrière
    P = PO.perron(sc)                  # dehors : la façade, la même porte, sonnette, lanterne, paillasson, marches, neige
    PO.ouvrir(P, fps, [(0, 0), (2.4, 14)])   # angle de la porte en degrés à chaque instant (0 fermée, 14 retenue par la chaîne, 95 grande ouverte)
    PO.oeil(camera)                    # ce qu'on voit par l'œil de la porte : un rond dans le noir, à accrocher à la caméra d'un plan
    PO.lumiere(sc)
On filme vers +Y. couloir : 'porte' (le dos à la porte), 'g', 'c', 'd', 'salon' (sur le côté), 'dehors' (celui qui est derrière la porte ouverte).
perron : 'c' (devant la porte), 'g', 'd', 'marche', 'dedans' (celui qui ouvre). Deux décors à part, jamais dans la même scène.
"""
import math, os

import bpy
import numpy as np

import decor_fac as FAC
import matieres_peintes as MP
import nature_toi as NT
from decor_boulangerie import _panneau
from decor_camion import _maison, dessin
from decor_garage import profil
from decor_hall_gare import image
from decor_maison_campagne import boite, cylindre, pot, tuyau, uni
from decor_salon_noel import boule

TMP = '/tmp/decor_porte'; ENCRE = '#2b2470'; R90 = math.pi / 2; A, B, HP = -.52, .52, 2.05   # la porte : x gauche, x droite, hauteur


def _axe(nom, pos): e = NT.lier(bpy.data.objects.new(nom, None)); e.location = pos; return e


def _porte(y, dedans=True, chaine=()):
    """Porte rouge posée sur ses gonds (gauche de l'image). Rend son axe ; tout ce qui tourne lui est accroché."""
    cr, ro, rc, o_ = uni('#fbf3e6', .55), uni('#e8503a', .45), uni('#ff7a5a', .45), uni('#ffc62e', .25, .7, .1); L = []; s = -1   # face visible vers -Y
    [boite('po_c', p, q, cr, .015) for p, q in (((A - .13, y - .10, 0), (A, y + .12, 2.52)), ((B, y - .10, 0), (B + .13, y + .12, 2.52)), ((A - .13, y - .10, 2.42), (B + .13, y + .12, 2.55)), ((A, y - .06, HP), (B, y + .06, 2.12)))]
    boite('po_imp', (A, y - .01, 2.12), (B, y, 2.42), uni('#2f3f9a' if dedans else '#ffd890', .3, 0, .9), 0); [boite('po_im', (x - .015, y - .04, 2.10), (x + .015, y + .02, 2.44), cr, .004) for x in (-.18, .18)]; boite('po_seuil', (A, y - .08, 0), (B, y + .12, .025), uni('#b8743a', .5), .008)
    L.append(boite('po', (A + .004, y - .03, .03), (B - .004, y + .025, HP - .004), ro, .012)); L += [boite('po_p', (x0, y - .048, z0), (x1, y - .025, z1), rc, .014) for x0, x1 in ((A + .11, -.06), (.06, B - .11)) for z0, z1 in ((.20, .84), (1.12, 1.90))]; L += [boite('po_d', (x0, y + .02, z0), (x1, y + .043, z1), rc, .014) for x0, x1 in ((A + .11, -.06), (.06, B - .11)) for z0, z1 in ((.20, .84), (1.12, 1.90))]; chaines = {}
    L += [boule('po_b', (.42, y - .10, 1.02), .046, o_), cylindre('po_r', (.42, y - .03, 1.02), .058, .058, .02, o_, 24, .003, (0, -1, 0)), tuyau('po_t', [(.42, y - .04, 1.02), (.42, y - .10, 1.02)], .016, o_), cylindre('po_o', (0, y - .03, 1.52), .036, .036, .022, o_, 24, .004, (0, -1, 0)), cylindre('po_o2', (0, y - .05, 1.52), .020, .020, .006, uni('#1c1838', .1), 20, 0, (0, -1, 0))]
    if dedans:   # verrou et chaîne
        L += [boite('po_v', (.33, y - .065, 1.20), (.49, y - .03, 1.28), o_, .008), cylindre('po_v2', (.40, y - .085, 1.24), .022, .022, .025, o_, 18, .004, (0, -1, 0)), boite('po_ch', (.14, y - .058, 1.36), (.36, y - .03, 1.41), o_, .006)]; boite('po_ch2', (B + .02, y - .125, 1.36), (B + .08, y - .095, 1.42), o_, .006)
        for ang in chaine:   # une chaîne par angle prévu : pendante porte fermée, tendue porte entrouverte
            q = math.radians(ang); d0 = (A + (.22 - A) * math.cos(q), y - .07 - (.22 - A) * math.sin(q)) if ang else (.22, y - .07); d1 = (B + .05, y - .115); mou = .095 if not ang else .012
            if ang: d0 = (A + (.34 - A) * math.cos(q) - .07 * math.sin(q), y - (.34 - A) * math.sin(q) - .07 * math.cos(q))
            nb = max(9, int(math.hypot(d1[0] - d0[0], d1[1] - d0[1]) / .026)); chaines[ang] = [tuyau('po_m', [(d0[0] + (d1[0] - d0[0]) * u + .017 * math.cos(a) * (1.5 if k % 2 else 1), d0[1] + (d1[1] - d0[1]) * u - (.010 * math.sin(a) if k % 2 else 0), 1.385 - mou * math.sin(math.pi * u) + (0 if k % 2 else .017 * math.sin(a))) for a in np.linspace(0, 6.283, 13)], .0050, o_, 6) for k in range(nb + 1) for u in [k / nb]]
    else: L += [boite('po_co', (-.17, y - .062, .97), (.17, y - .04, 1.06), o_, .008), image('po_n', _panneau(['12'], 'porte_num', '#2f4fb8', '#ffffff', 300, 220, 170), .20, .147, (0, y - .052, 1.80), (R90, 0, 0), emit=.15)]
    e = _axe('po_axe', (A, y, 0)); bpy.context.view_layer.update()
    for o in L: o.parent = e; o.matrix_parent_inverse = e.matrix_world.inverted()
    return e, chaines


def ouvrir(P, fps, cles, lisse=True):
    """cles = [(seconde, degrés)]. Dedans, la porte s'ouvre vers nous ; dehors, elle s'ouvre vers l'intérieur."""
    e, s = P['axe'], P['sens']
    for t, a in cles: e.rotation_euler.z = s * math.radians(a); e.keyframe_insert('rotation_euler', index=2, frame=int(round(t * fps)) + 1)


def _neige(nom, a, b, z, g=1, h=.10, nx=60, ny=24):
    """Neige bombée posée sur un rectangle a-b."""
    r = np.random.default_rng(g); f = [(r.uniform(.8, 4), r.uniform(.8, 4), r.uniform(0, 6)) for _ in range(5)]; X, Y = np.linspace(a[0], b[0], nx), np.linspace(a[1], b[1], ny)
    q = lambda x, y: z + h * min(1, 9 * min((x - a[0]) / (b[0] - a[0]), (b[0] - x) / (b[0] - a[0]), .5)) ** .5 * (.62 + .10 * sum(math.sin(u * x + v * y + w) for u, v, w in f))
    me = bpy.data.meshes.new(nom); me.from_pydata([(x, y, q(x, y)) for y in Y for x in X], [], [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1)]); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.materials.append(uni('#e4eaff', .9)); return NT.lier(bpy.data.objects.new(nom, me))


def _lanterne(x, y, z):
    n = uni('#3a3478', .5, .3); tuyau('lant_b', [(x, y + .16, z + .10), (x, y, z + .14), (x, y, z + .04)], .012, n, 8); boule('lant', (x, y, z - .08), .075, uni('#ffe49a', .3, 0, 7), (1, 1, 1.25), 18); cylindre('lant_t', (x, y, z), .11, .03, .07, n, 6); cylindre('lant_s', (x, y, z - .20), .05, .07, .03, n, 6)


def couloir(sc, chaine=(0, 16)):
    """chaine = angles de porte pour lesquels la chaîne est mise ; P['chaines'][angle] = ses maillons, à montrer seulement à cet angle. () = pas de chaîne."""
    X, Y, H = 1.12, 3.6, 2.75; os.makedirs(TMP, exist_ok=True); cr = uni('#fbf3e6', .55); bo = MP.matiere('planches', '#b8743a', .45, (0, 90, 0)); mur = MP.matiere('crepi', '#8fa8e0', .8, varie=.10); lam = uni('#fff0d4', .6); or_ = uni('#ffc62e', .25, .7, .1); rai = uni('#e0c49a', .7)
    boite('sol', (-X - 2.4, -4, -.1), (X, Y + .1, 0), MP.matiere('planches', '#d09a5c', .7), 0); boite('plaf', (-X - 2.4, -4, H), (X, Y, H + .1), uni('#ffeacc', .9, 0, .22), 0)
    # murs : fond percé par la porte, côté droit plein, côté gauche avec le passage vers le salon éclairé
    [boite('mur_f', p, q, mur, 0) for p, q in (((-X, Y, 0), (A - .06, Y + .2, H)), ((B + .06, Y, 0), (X, Y + .2, H)), ((A - .1, Y, 2.50), (B + .1, Y + .2, H)))]; boite('mur_d', (X, -4, 0), (X + .1, Y, H), mur, 0); [boite('mur_g', p, q, mur, 0) for p, q in (((-X - .1, -4, 0), (-X, .55, H)), ((-X - .1, 1.55, 0), (-X, Y, H)), ((-X - .1, .55, 2.15), (-X, 1.55, H)))]
    for s, y0, y1 in ((1, -4, Y), (-1, -4, .47), (-1, 1.63, Y)): x = s * X; boite('lam', (min(x, x - s * .03), y0, 0), (max(x, x - s * .03), y1, .90), lam, .004); boite('cim', (min(x, x - s * .05), y0, .90), (max(x, x - s * .05), y1, .96), cr, .012); boite('cor', (min(x, x - s * .05), y0, H - .12), (max(x, x - s * .05), y1, H), cr, .012)
    [boite('lam_f', (a, Y - .03, 0), (b, Y, .90), lam, .004) for a, b in ((-X, A - .14), (B + .14, X))]; [boite('cim_f', (a, Y - .05, .90), (b, Y, .96), cr, .012) for a, b in ((-X, A - .14), (B + .14, X))]; boite('cor_f', (-X, Y - .05, H - .12), (X, Y, H), cr, .012)
    [boite('rai', (min(s * X, s * (X - .034)), y, .12), (max(s * X, s * (X - .034)), y + .012, .84), rai, 0) for s, y0, y1 in ((1, -4, Y), (-1, -4, .42), (-1, 1.7, Y)) for y in np.arange(y0 + .1, y1, .21)]; [boite('rai', (x, Y - .034, .12), (x + .012, Y, .84), rai, 0) for x in (-1.0, -.82, .78, .98)]
    [boite('pas_c', p, q, cr, .012) for p, q in (((-X - .12, .47, 0), (-X + .02, .56, 2.22)), ((-X - .12, 1.54, 0), (-X + .02, 1.63, 2.22)), ((-X - .12, .47, 2.13), (-X + .02, 1.63, 2.23)))]
    # le salon qu'on devine : mur chaud, bibliothèque, lampe
    boite('sal_f', (-X - 2.4, -4, 0), (-X - 2.3, Y, H), uni('#ffb878', .8), 0); boite('sal_m', (-X - 2.4, 2.6, 0), (-X - .1, 2.7, H), uni('#ffb878', .8), 0); boite('bib', (-X - 2.28, .5, 0), (-X - 1.95, 2.1, 2.0), bo, .02); r = np.random.default_rng(2)
    for z in (.30, .80, 1.30): [boite('liv', (-X - 1.99, y, z), (-X - 1.90, y + .055, z + r.uniform(.22, .34)), uni(('#e8503a', '#3f7ac8', '#2f9a4a', '#ffc21e', '#8a5ad0')[r.integers(0, 5)], .7), .004) for y in np.arange(.6, 2.0, .065)]
    FAC._lampe('sal_l', 60, 1.0, (1, .80, .50), (-X - 1.2, 1.1, 2.3))
    # tapis, paillasson
    for i, (a, b, c) in enumerate(((.46, 0, '#d8405a'), (.38, .08, '#ffd98a'), (.33, .13, '#d8405a'))): boite('tapis', (-a, -2.6 + b, .004 * i), (a, 2.55 - b, .004 * i + .008), uni(c, .95), .003)
    [cylindre('tap_l', (0, y, .016), .13, .13, .003, uni('#ffd98a', .95), 4) for y in np.arange(-2.2, 2.4, .62)]; image('paill', _panneau(['BIENVENUE'], 'paill', '#b87a3a', '#3a2450', 1000, 460, 170), .86, .40, (0, Y - .36, .014), (0, 0, 0))
    # à droite : console, téléphone fixe absent, bol à clés, lampe, miroir rond ; à gauche au fond : patères
    boite('con', (X - .34, 1.35, .78), (X - .02, 2.45, .83), bo, .012); [boite('con_p', (X - .32 + dx, y, 0), (X - .27 + dx, y + .05, .78), bo, .006) for dx in (0, .22) for y in (1.40, 2.34)]; cylindre('lam_p', (X - .18, 2.24, .83), .07, .05, .04, or_, 24, .005); cylindre('lam_t', (X - .18, 2.24, .87), .013, .013, .16, or_, 10); cylindre('lam_a', (X - .18, 2.24, 1.01), .14, .09, .18, uni('#ffe08a', .6, 0, 2.6), 28); FAC._lampe('con_l', 9, .2, (1, .80, .48), (X - .30, 2.16, 1.24))
    cylindre('bol', (X - .18, 1.66, .83), .06, .11, .06, uni('#4fb4a8', .4), 28, .01); [boule('cle', (X - .18 + d, 1.66, .885), .022, or_, seg=10) for d in (-.03, .035)]; pot('pl', (X - .18, 1.94, .83), .07, .12, ('#58ae50', '#3f8f2c', '#8fd06a'), 3, '#fbf0dc')
    cylindre('mir_c', (X - .005, 1.90, 1.62), .30, .30, .03, or_, 48, .008, (-1, 0, 0)); cylindre('mir', (X - .036, 1.90, 1.62), .26, .26, .006, uni('#dfeaff', .04, 1), 48, 0, (-1, 0, 0))
    for i, (y, k) in enumerate(((-.9, 1), (-.25, 3), (.45, 0))): w, h = .46, .345; boite('ca_c', (X - .025, y - w / 2 - .035, 1.60 - h / 2 - .035), (X, y + w / 2 + .035, 1.60 + h / 2 + .035), bo, .008); image('ca', dessin(k), w, h, (X - .032, y, 1.60), (R90, 0, -R90), emit=.12)
    boite('pat', (-X, 2.35, 1.72), (-X + .03, 3.25, 1.84), bo, .01)
    for y, c, l in ((2.55, '#2f9e4a', .74), (2.98, '#ffc62e', .92)):
        m = uni(c, .85); boule('pat_b', (-X + .07, y, 1.77), .03, or_); cylindre('man', (-X + .13, y, 1.70 - l), .150, .105, l, m, 28, .05); boule('epa', (-X + .13, y, 1.67), .5, m, (.21, .26, .15), 22); [tuyau('man_m', [(-X + .16, y + s * .12, 1.64), (-X + .18, y + s * .17, 1.46), (-X + .18, y + s * .18, 1.70 - l * .75)], .042, m, 12) for s in (-1, 1)]
    # derrière la porte : perron, neige, maisons allumées, réverbère
    boite('deh_p', (-2.6, Y + .12, -.14), (2.6, Y + 1.6, .0), MP.matiere('dalles', '#8a90c8', .8), .02); _neige('deh_n', (-7, Y + 1.5), (7, Y + 13), -.22, 3, .16); [_maison(*q, i) for i, q in enumerate(((-2.7, Y + 8.2, 2.7, 2.9, '#e8a070', '#c8d0f0'), (1.3, Y + 9.0, 2.9, 3.2, '#8fb8e0', '#d8e0fa'), (4.9, Y + 8.4, 2.7, 2.7, '#e8c878', '#c8d0f0')))]
    boite('hor', (-30, Y + 14, -.4), (30, Y + 14.2, 1.5), uni('#9aa8e8', .9, 0, .25), 0); [NT.sapin(f'sap{i}', (x, y, -.2), h, i + 1, True) for i, (x, y, h) in enumerate(((-3.6, Y + 6.2, 3.0), (3.4, Y + 6.6, 2.6), (.2, Y + 11.5, 3.4)))]; [boite('ram', (s * .95 - .02, Y + .30 + .24 * i, 0), (s * .95 + .02, Y + .34 + .24 * i, .82), uni('#3a3478', .5, .3), .006) for s in (-1, 1) for i in range(6)]; [boite('ram_h', (s * .95 - .045, Y + .24, .82), (s * .95 + .045, Y + 1.6, .92), uni('#eef2ff', .9), .024) for s in (-1, 1)]
    tuyau('rev', [(1.15, Y + 4.6, -.1), (1.15, Y + 4.6, 2.75), (.98, Y + 4.6, 2.92)], .035, uni('#3a3478', .5, .3), 10); boule('rev_a', (.94, Y + 4.6, 2.86), .11, uni('#ffe49a', .3, 0, 7), (1, 1, .7), 18); FAC._lampe('rev_l', 45, .5, (1, .82, .52), (.94, Y + 4.4, 2.7)); FAC._lampe('deh_l', 32, 1.4, (.66, .76, 1), (-.3, Y + 1.3, 2.7), (28, 0, 0)); FAC._lampe('deh_f', 20, 1.0, (1, .88, .66), (0, Y + .30, 2.35), (30, 0, 0))
    e, ch = _porte(Y, True, chaine); cylindre('pla', (0, .6, H - .05), .16, .16, .05, uni('#fff0c0', .4, 0, 3.2), 32, .01)
    FAC._lampe('co_h', 34, 1.0, (1, .86, .62), (0, .6, H - .12)); FAC._lampe('co_h2', 18, .8, (1, .84, .60), (0, 2.4, H - .12)); FAC._lampe('co_d', 46, 1.7, (1, .93, .84), (-.3, -2.8, 2.2), (66, 0, -6))
    return {'axe': e, 'sens': -1, 'chaines': ch, 'porte': (0, Y - .34, 0), 'g': (-.45, 1.9, 0), 'c': (0, 1.7, 0), 'd': (.42, 1.9, 0), 'salon': (-X - .55, 1.05, 0), 'dehors': (.10, Y + .55, 0), 'loin': (.1, Y + 2.6, -.05), 'judas': (0, Y - .05, 1.52)}


def _fenetre(x, y, ombre=False):
    cr = uni('#fff4e0', .5); a, b, c, d = x - .42, x + .42, 1.05, 2.15; boite('f_v', (a, y - .02, c), (b, y - .01, d), uni('#ffd27a', .3, 0, 1.5), 0)
    [boite('f_c', p, q, cr, .010) for p, q in (((a - .08, y - .08, c - .08), (a, y, d + .08)), ((b, y - .08, c - .08), (b + .08, y, d + .08)), ((a - .08, y - .08, d), (b + .08, y, d + .08)), ((a - .12, y - .16, c - .10), (b + .12, y, c)), ((x - .02, y - .05, c), (x + .02, y, d)), ((a, y - .05, 1.62), (b, y, 1.66)))]; [cylindre('f_r', (x + s * (.38 - .055 * i), y - .025, c), .03, .025, d - c, uni('#ff8a6a', .8), 10) for s in (-1, 1) for i in range(4)]
    boite('f_n', (a - .11, y - .165, c), (b + .11, y - .085, c + .05), uni('#eef2ff', .9), .024); [boite('f_vo', (x + s * .74 - .19, y - .06, c - .05), (x + s * .74 + .19, y - .02, d + .05), MP.matiere('planches', '#2f7a8a', .55), .012) for s in (-1, 1)]


def perron(sc):
    Y = 2.4; H = 3.3; mur = MP.matiere('crepi', '#f0c088', .8, varie=.10); ne = uni('#eef2ff', .9); n = uni('#3a3478', .5, .3); or_ = uni('#ffc62e', .25, .7, .1); L = 5.2
    [boite('fa', p, q, mur, 0) for p, q in (((-L, Y, 0), (A - .06, Y + .25, H)), ((B + .06, Y, 0), (L, Y + .25, H)), ((A - .1, Y, 2.50), (B + .1, Y + .25, H)))]; [boite('fa_b', (a, Y - .05, -.4), (b, Y, .42), MP.matiere('moellons', '#c0a8a0', .8), .02) for a, b in ((-L, A - .14), (B + .14, L))]; _fenetre(-1.72, Y); _fenetre(1.72, Y)
    profil('toit', [(-L - .3, H - .05), (L + .3, H - .05), (L - .5, H + 1.7), (-L + .5, H + 1.7)], Y - .40, Y + .5, uni('#a8503a', .7), .03, 2); boite('toit_n', (-L - .32, Y - .52, H + .10), (L + .32, Y - .30, H + 1.8), uni('#dfe6ff', .9), .09, seg=4); [boite('chem', (2.2, Y - .3, H + 1.2), (2.8, Y + .3, H + 2.5), MP.matiere('moellons', '#d08a70', .8), .02), boite('chem_n', (2.14, Y - .36, H + 2.48), (2.86, Y + .36, H + 2.62), ne, .06)]
    # perron : deux marches, rambardes, auvent, lanternes, sonnette, paillasson
    da = MP.matiere('dalles', '#b8b0d8', .8); boite('pe', (-1.15, Y - 1.35, -.34), (1.15, Y, 0), da, .02); boite('ma1', (-1.0, Y - 1.70, -.34), (1.0, Y - 1.34, -.12), da, .02); boite('ma2', (-1.0, Y - 2.05, -.34), (1.0, Y - 1.69, -.23), da, .02)
    for s in (-1, 1): [boite('ram', (s * 1.10 - .02, Y - 1.28 + .24 * i, 0), (s * 1.10 + .02, Y - 1.24 + .24 * i, .82), n, .006) for i in range(6)]; boite('ram_h', (s * 1.10 - .035, Y - 1.34, .82), (s * 1.10 + .035, Y, .88), n, .012); boite('ram_n', (s * 1.10 - .045, Y - 1.35, .875), (s * 1.10 + .045, Y - .01, .925), ne, .024)
    profil('auv', [(-.98, 2.72), (.98, 2.72), (0, 3.22)], Y - .85, Y, uni('#a8503a', .7), .02, 2); profil('auv_n', [(-1.06, 2.75), (0, 3.27), (1.06, 2.75), (1.06, 2.83), (0, 3.38), (-1.06, 2.83)], Y - .90, Y, ne, .03, 3); [tuyau('auv_b', [(s * .86, Y, 2.30), (s * .84, Y - .28, 2.44), (s * .82, Y - .62, 2.72)], .028, n, 8) for s in (-1, 1)]
    for s in (-1, 1): _lanterne(s * .84, Y - .18, 2.05); FAC._lampe('la', 13, .25, (1, .80, .46), (s * .80, Y - .42, 1.95))
    boite('son', (.70, Y - .03, 1.12), (.80, Y, 1.30), or_, .01); cylindre('son_b', (.75, Y - .03, 1.21), .026, .026, .016, uni('#fff4e0', .4, 0, .8), 20, .004, (0, -1, 0)); image('paill', _panneau(['BIENVENUE'], 'paill', '#b87a3a', '#3a2450', 1000, 460, 170), .86, .40, (0, Y - .36, .012), (0, 0, 0)); boite('bal', (-.98, Y - .16, 1.05), (-.70, Y - .01, 1.42), uni('#2f4fb8', .4), .02); boite('bal_f', (-.93, Y - .175, 1.30), (-.75, Y - .155, 1.33), uni('#1c1838', .5), .003)
    # jardin sous la neige, buissons, haie
    boite('sol', (-14, -12, -.5), (14, Y, -.36), uni('#c8d0f0', .9), 0); _neige('nei_g', (-9, -7), (-.95, Y - .05), -.38, 1, .20); _neige('nei_d', (.95, -7), (9, Y - .05), -.38, 2, .20); boite('all', (-1.0, -8, -.37), (1.0, Y - 2.0, -.34), MP.matiere('dalles', '#a8a4d0', .8), .01)
    for i, (x, y) in enumerate(((-2.0, Y - .55), (2.05, Y - .6), (-3.3, Y - .7), (3.3, Y - .6))): NT.buisson(f'bu{i}', (x, y, -.30), .46, graine=i + 1); boule('bu_n', (x, y, .10), .40, ne, (1.05, .9, .42), 20)
    # derrière la porte : le couloir chaud
    boite('in_s', (-.9, Y + .25, -.05), (.9, Y + 4, 0), MP.matiere('planches', '#d09a5c', .7), 0); boite('in_f', (-.9, Y + 4, 0), (.9, Y + 4.1, 2.75), uni('#8fa8e0', .8), 0); [boite('in_c', (s * .95 - .05, Y + .25, 0), (s * .95 + .05, Y + 4, 2.75), uni('#8fa8e0', .8), 0) for s in (-1, 1)]; boite('in_p', (-.9, Y + .25, 2.70), (.9, Y + 4, 2.8), uni('#ffeacc', .9), 0); boite('in_t', (-.42, Y + .3, .002), (.42, Y + 3.8, .012), uni('#d8405a', .95), .003); image('in_d', dessin(1), .5, .375, (0, Y + 3.98, 1.6), (R90, 0, 0), emit=.15); FAC._lampe('in_l', 32, .8, (1, .84, .56), (0, Y + 1.4, 2.6))
    e, _ = _porte(Y, False); FAC._lampe('pe_d', 135, 3.0, (.80, .86, 1), (-1.4, -3.2, 3.4), (54, 0, -18)); FAC._lampe('pe_c', 26, 1.4, (1, .88, .68), (.6, .0, 2.4), (62, 0, 14))
    return {'axe': e, 'sens': 1, 'c': (0, Y - .85, 0), 'g': (-.52, Y - .85, 0), 'd': (.52, Y - .80, 0), 'marche': (0, Y - 1.86, -.12), 'dedans': (.05, Y + .55, 0), 'sonnette': (.75, Y - .04, 1.21)}


def oeil(ca, dist=.30, rayon=.42):
    """Accroche à la caméra ca un cache noir percé d'un rond (rayon = part de la demi-largeur de l'image, format vertical)."""
    n = 72; k = dist * ca.data.sensor_width / ca.data.lens / 2; R = rayon * 2 * k; S = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]; L = []
    for nom, r0, r1, m, z in (('oe', R, k * 6, uni('#0c0a1c', 1), -dist), ('oe_b', R * .955, R * 1.05, uni('#b8862e', .3, .8, .12), -dist + .001)):
        me = bpy.data.meshes.new(nom); me.from_pydata([(r * x, r * y, z) for r in (r0, r1) for x, y in S], [], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]); me.materials.append(m); o = NT.lier(bpy.data.objects.new(nom, me)); o.parent = ca; o.visible_shadow = False; o.visible_diffuse = False; o.visible_glossy = False; L.append(o)
    return L


def lumiere(sc): FAC.lumiere(sc, 'soir')


if __name__ == '__main__':   # contrôle : python decor_porte.py sortie_dir pct couloir|perron
    import sys
    from mathutils import Vector
    out, q = sys.argv[1], sys.argv[3]; os.makedirs(out, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; P = {'couloir': couloir, 'perron': perron}[q](sc); lumiere(sc)
    V = [('large', (0, -1.6, 1.5), (0, 3.6, 1.35), 22, 0), ('porte', (.05, 1.4, 1.5), (.02, 3.6, 1.4), 24, 0), ('chaine', (.92, 2.1, 1.52), (.30, 3.7, 1.45), 24, 16), ('oeil', (0, 3.72, 1.55), (0, 6.5, 1.35), 18, 0), ('ouverte', (0, .8, 1.5), (0, 3.6, 1.35), 24, 92), ('salon', (.75, -.9, 1.5), (-1.2, 1.2, 1.3), 22, 0)] if q == 'couloir' else [('large', (0, -3.4, 1.5), (0, 2.4, 1.6), 24, 0), ('pres', (.3, -.2, 1.5), (.05, 2.4, 1.5), 24, 0), ('ouverte', (0, -.6, 1.4), (0, 2.4, 1.35), 24, 88), ('oeil', (0, .2, 1.5), (0, 2.4, 1.4), 18, 0)]
    S = [cylindre('perso', (P['loin'][0], P['loin'][1] - 1.0, 0), .22, .16, 1.75, uni('#3f7ac8', .7), 24, .05)] if q == 'couloir' else []
    r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = 720, 1280; r.resolution_percentage = int(sys.argv[2]); c = sc.cycles; c.samples = 8; c.use_denoising = True; c.max_bounces = 4; c.diffuse_bounces = 2; r.image_settings.file_format = 'JPEG'
    for n, p, v, l, a in V:
        ca = bpy.data.objects.new(n, bpy.data.cameras.new(n)); sc.collection.objects.link(ca); ca.location = p; ca.rotation_euler = (Vector(v) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); ca.data.lens = l; ca.data.sensor_fit = 'HORIZONTAL'; ca.data.sensor_width = 24; ca.data.clip_start = .01; sc.camera = ca; P['axe'].rotation_euler.z = P['sens'] * math.radians(a); [setattr(o, 'hide_render', a != k) for k, L in P.get('chaines', {}).items() for o in L]
        if n == 'oeil': oeil(ca)
        r.filepath = f'{out}/{q}_{n}.jpg'; bpy.ops.render.render(write_still=True)
