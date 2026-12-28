"""Le portail du lycée, un matin d'hiver ensoleillé (28/12), Shorts ET longues :

    import decor_portail as PL
    P = PL.portail(sc, nom='LYCÉE', heure=(16, 30))   # grille verte ouverte, deux piliers, allée, façade claire avec horloge et enseigne, arbres et neige
    PL.lumiere(sc)
On filme vers +Y. 'g', 'c', 'd' : sur le trottoir, devant la grille ; 'gg', 'dd' : contre les piliers ; 'allee' : dans la cour ; P['enseigne'], P['horloge'] : à cacher derrière un chiffre.
"""
import math, os

import bpy
import numpy as np
from PIL import Image, ImageDraw

import decor_fac as FAC
import matieres_peintes as MP
import nature_toi as NT
from decor_banc import lumiere as _jour
from decor_boulangerie import _panneau
from decor_camion import _maison
from decor_hall_gare import image
from decor_maison_campagne import boite, cylindre, tuyau, uni
from decor_salon_noel import boule

TMP = '/tmp/decor_portail'; ENCRE = '#2b2470'; R90 = math.pi / 2; YG, YF = 3.0, 11.5   # YG = la grille, YF = la façade


def _vantail(x0, sens, larg, m, or_):
    """Un battant de grille ouvert vers la cour : barreaux à pointes dorées, deux traverses. x0 = le gond ; sens = 1 (gauche) ou -1 (droite)."""
    e = NT.lier(bpy.data.objects.new('vantail', None)); L = [tuyau('va_t', [(0, 0, z), (sens * larg, 0, z)], .026, m, 8) for z in (.22, 1.05, 1.72)]
    for i in range(9): x = sens * larg * i / 8; h = 1.98 + .22 * math.sin(math.pi * i / 16); L += [cylindre('va_b', (x, 0, .10), .017, .017, h - .10, m, 10, 0), cylindre('va_p', (x, 0, h), .030, .002, .11, or_, 8, 0)]
    for o in L: o.parent = e
    e.location = (x0, YG, 0); e.rotation_euler.z = sens * math.radians(74); return e


def _facade(nom, heure):
    mur, cl, br, vi, bl, ng = uni('#ffe2b0', .8), uni('#fffaf0', .6), MP.matiere('pierre', '#e08a68', .9), uni('#8fc8f0', .12, .1, .35), uni('#3f74c8', .5), uni('#f4f7ff', .9); l, h = 13.0, 6.2
    boite('fa', (-l / 2, YF, 0), (l / 2, YF + 3, h), mur, .03); boite('fa_s', (-l / 2 - .05, YF - .06, 0), (l / 2 + .05, YF, .95), br, .02); boite('fa_c', (-l / 2 - .2, YF - .2, h - .05), (l / 2 + .2, YF + 3, h + .20), cl, .04); boite('fa_n', (-l / 2 - .24, YF - .26, h + .19), (l / 2 + .24, YF + 3, h + .40), ng, .09); boite('fa_m', (-l / 2 - .03, YF - .07, 3.28), (l / 2 + .03, YF, 3.44), cl, .015)
    for i, x in enumerate(np.arange(-5.6, 5.7, 1.4)):
        for z in (1.35, 3.90):
            if abs(x) < 1.5 and z < 2: continue
            boite('ff', (x - .40, YF - .03, z), (x + .40, YF - .01, z + 1.35), vi, 0); [boite('ff_c', p, q, cl, .010) for p, q in (((x - .48, YF - .09, z - .02), (x - .40, YF, z + 1.40)), ((x + .40, YF - .09, z - .02), (x + .48, YF, z + 1.40)), ((x - .48, YF - .09, z + 1.33), (x + .48, YF, z + 1.42)), ((x - .02, YF - .06, z), (x + .02, YF, z + 1.35)), ((x - .40, YF - .06, z + .82), (x + .40, YF, z + .87)))]
            boite('ff_a', (x - .54, YF - .15, z - .10), (x + .54, YF, z), cl, .012); boite('ff_n', (x - .53, YF - .16, z - .005), (x + .53, YF - .05, z + .05), ng, .022)
            if (i + int(z)) % 3 == 0: [boite('ff_d', (x - .30 + .22 * k, YF - .035, z + .12), (x - .14 + .22 * k, YF - .028, z + .34), uni(c, .7), 0) for k, c in enumerate(('#ffd23a', '#ff8ab0', '#8fe08a'))]
    # porche : deux portes bleues, fronton avec l'horloge
    boite('pc', (-1.55, YF - .55, 0), (1.55, YF, 3.2), cl, .03); boite('pc_i', (-1.12, YF - .60, .16), (1.12, YF - .52, 2.62), bl, .02); [boite('pc_v', (x - .40, YF - .63, 1.0), (x + .40, YF - .59, 2.42), vi, .01) for x in (-.55, .55)]; boite('pc_j', (-.03, YF - .64, .16), (.03, YF - .58, 2.62), cl, .008); [tuyau('pc_h', [(x, YF - .60, 1.05), (x, YF - .70, 1.10), (x, YF - .70, 1.40), (x, YF - .60, 1.45)], .022, uni('#ffc62e', .3, .6), 8) for x in (-.11, .11)]
    boite('pc_m1', (-1.75, YF - 1.0, 0), (1.75, YF - .4, .10), br, .02); boite('pc_n', (-1.62, YF - .62, 3.18), (1.62, YF, 3.32), ng, .05); boite('fr', (-1.25, YF - .20, h - .1), (1.25, YF + .6, h + 1.55), mur, .03); boite('fr_c', (-1.40, YF - .28, h + 1.52), (1.40, YF + .7, h + 1.70), cl, .04); boite('fr_n', (-1.44, YF - .32, h + 1.69), (1.44, YF + .7, h + 1.88), ng, .08)
    im = Image.new('RGB', (500, 500), '#fffdf2'); d = ImageDraw.Draw(im); [d.line([250 + r * math.sin(a), 250 - r * math.cos(a), 250 + 228 * math.sin(a), 250 - 228 * math.cos(a)], fill=ENCRE, width=18 if i % 3 == 0 else 9) for i in range(12) for a in [i * math.pi / 6] for r in [178 if i % 3 == 0 else 200]]
    [d.line([250, 250, 250 + q * math.sin(a), 250 - q * math.cos(a)], fill=c, width=w) for a, q, w, c in (((heure[0] % 12 + heure[1] / 60) * math.pi / 6, 120, 28, ENCRE), (heure[1] * math.pi / 30, 180, 18, '#e8203a'))]; os.makedirs(TMP, exist_ok=True); im.save(f'{TMP}/hor.png')
    H = [cylindre('fr_h', (0, YF - .20, h + .72), .56, .56, .10, bl, 44, .02, (0, -1, 0)), image('fr_hi', f'{TMP}/hor.png', .94, .94, (0, YF - .32, h + .72), (R90, 0, 0), emit=.2, rond=True)]
    E = [boite('en', (-1.45, YF - .70, 2.70), (1.45, YF - .56, 3.16), bl, .02), image('en_i', _panneau([nom], 'lycee', '#3f74c8', '#ffffff', 1500, 240, 200), 2.7, .42, (0, YF - .71, 2.93), (R90, 0, 0), emit=.25)]
    return E, H


def portail(sc, nom='LYCÉE', heure=(16, 30)):
    da, pi, ng, ve, or_ = MP.matiere('dalles', '#e0d6d8', .8), MP.matiere('pierre', '#e8b48c', .9), uni('#f2f6ff', .9), uni('#1f7a5c', .4, .2), uni('#ffc62e', .3, .5)
    boite('sol', (-16, -7, -.12), (16, 4.0, 0), da, 0); boite('cour', (-1.9, 4.0, -.12), (1.9, YF, .005), MP.matiere('dalles', '#f0dcc0', .8), 0); [boite('neige', (min(s * 1.9, s * 16), 3.3, -.12), (max(s * 1.9, s * 16), 24, .06), ng, .05) for s in (-1, 1)]
    # muret, grille et piliers
    for s in (-1, 1):
        a, b = sorted((s * 1.72, s * 12)); boite('mu', (a, YG - .14, 0), (b, YG + .14, .62), pi, .02); boite('mu_n', (a, YG - .18, .60), (b, YG + .18, .70), ng, .045); [tuyau('gr_t', [(a, YG, z), (b, YG, z)], .024, ve, 8) for z in (.86, 1.66)]
        for i in range(44): x = s * (1.90 + .23 * i); cylindre('gr_b', (x, YG, .62), .016, .016, 1.22, ve, 8, 0); cylindre('gr_p', (x, YG, 1.84), .028, .002, .10, or_, 8, 0)
        x = s * 1.46; boite('pi', (x - .27, YG - .27, 0), (x + .27, YG + .27, 2.20), pi, .025); boite('pi_c', (x - .34, YG - .34, 2.18), (x + .34, YG + .34, 2.32), uni('#fff4e4', .7), .025); boite('pi_n', (x - .35, YG - .35, 2.31), (x + .35, YG + .35, 2.42), ng, .05); boule('pi_b', (x, YG, 2.60), .20, uni('#fff4e4', .7), seg=26); boule('pi_bn', (x, YG, 2.70), .17, ng, (1.05, 1.05, .7), 22)
    V = [_vantail(-1.19, 1, 1.15, ve, or_), _vantail(1.19, -1, 1.15, ve, or_)]; E, H = _facade(nom, heure)
    # arbres, buissons, bancs, lampadaires, voisins
    [NT.sapin(f'sap{i}', (x, y, 0), q, i, neige=True) for i, (x, y, q) in enumerate(((-3.3, 5.6, 3.0), (3.4, 5.4, 2.7), (-5.3, 7.6, 3.8), (5.5, 7.4, 3.6), (-2.7, 9.2, 2.4), (2.8, 9.4, 2.4)))]
    fo = uni('#2b3a6a', .4, .3); [(cylindre('lp', (x, 4.4, 0), .05, .04, 2.7, fo, 16, .005), cylindre('lp_l', (x, 4.4, 2.7), .09, .16, .30, uni('#fff0c0', .4, 0, .8), 6, 0), cylindre('lp_t', (x, 4.4, 3.0), .21, .03, .15, fo, 6, .005), boule('lp_n', (x, 4.4, 3.11), .14, ng, (1.2, 1.2, .5), 14)) for x in (-2.35, 2.35)]
    [_maison(*q, i) for i, q in enumerate(((-10.2, 13.5, 3.6, 3.6, '#8fc4ea', '#dfe8ff'), (10.2, 13.5, 3.6, 3.6, '#f29a8a', '#dfe8ff')))]; [boule('col', (x, 36, -3), q, ng, (1.6, .6, .8), 40) for x, q in ((-18, 9), (16, 9.5))]
    return {'g': (-.55, 1.35, 0), 'c': (0, 1.35, 0), 'd': (.55, 1.35, 0), 'gg': (-1.15, 2.2, 0), 'dd': (1.15, 2.2, 0), 'allee': (0, 5.6, 0), 'enseigne': E, 'horloge': H, 'vantaux': V}


def lumiere(sc): _jour(sc)


if __name__ == '__main__':   # contrôle : python decor_portail.py sortie_dir pct
    import sys
    from plans_toi import controle
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; P = portail(sc); lumiere(sc); [cylindre('perso', P[k], .24, .17, 1.72, uni(c, .7), 24, .05) for k, c in (('g', '#2f9e4a'), ('d', '#ff5a9a'), ('allee', '#e08a3a'))]
    controle(sc, sys.argv[1], int(sys.argv[2]), [('large', (0, -2.3, 1.6), (0, 4, 1.75), 23), ('pres', (.1, -.6, 1.5), (0, 2.4, 1.5), 27), ('biais', (-1.0, -1.6, 1.6), (.9, 4, 1.7), 26)])
