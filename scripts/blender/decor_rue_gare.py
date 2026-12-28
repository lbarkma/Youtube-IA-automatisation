"""Place de la gare un soir d'hiver (28/12) : la gare à droite (horloge, enseigne), le pont et l'hôpital tout blanc à gauche. Shorts ET longues :

    import decor_rue_gare as RG
    P = RG.place(sc, 24, DUREE, heure='19:40')   # neige qui tombe
    RG.lumiere(sc)
On filme vers +Y. 'g', 'c', 'd' : sur le trottoir ; P['hopital'], P['gare'] : points à viser. Le chemin « tout droit, après le pont, à gauche » se voit vraiment.
hopital=False : des maisons et des sapins à sa place, quand quelqu'un le CHERCHE.
"""
import math, os

import bpy
import numpy as np
from PIL import Image, ImageDraw

import decor_fac as FAC
import matieres_peintes as MP
import nature_toi as NT
from decor_boulangerie import _panneau
from decor_camion import _maison
from decor_garage import profil
from decor_hall_gare import image
from decor_maison_campagne import boite, cylindre, tuyau, uni
from decor_salon_noel import boule

TMP = '/tmp/decor_rue_gare'; ENCRE = '#2b2470'; R90 = math.pi / 2


def _lampadaire(x, y):
    fo = uni('#2b3a6a', .4, .3); cylindre('lp', (x, y, 0), .05, .04, 2.75, fo, 18, .005); cylindre('lp_b', (x, y, 0), .13, .07, .3, fo, 20, .01); cylindre('lp_l', (x, y, 2.75), .10, .17, .34, uni('#ffcf70', .4, 0, 2.6), 6, 0); cylindre('lp_t', (x, y, 3.09), .22, .03, .16, fo, 6, .005); boule('lp_n', (x, y, 3.2), .15, uni('#ffffff', .9), (1.2, 1.2, .5), 16); FAC._lampe('lp_lum', 40, .12, (1, .76, .42), (x, y - .3, 2.72), genre='POINT')


def _hopital(x, y, l=7.0, h=6.6):
    """Grand bâtiment tout blanc, fenêtres allumées, croix rouge et enseigne."""
    bl = uni('#f6f8ff', .7, 0, .12); boite('ho', (x - l / 2, y, 0), (x + l / 2, y + 3, h), bl, .03); boite('ho_t', (x - l / 2 - .15, y - .15, h - .02), (x + l / 2 + .15, y + 3, h + .22), uni('#ffffff', .8, 0, .1), .05); r = np.random.default_rng(3)
    for i, a in enumerate(np.arange(x - l / 2 + .55, x + l / 2 - .3, .88)):
        for z in (1.5, 2.75, 4.0): on = r.random() < .75; boite('ho_f', (a - .26, y - .03, z), (a + .26, y, z + .74), uni('#ffe08a' if on else '#5a6ab8', .4, 0, 1.8 if on else .2), .01); boite('ho_a', (a - .32, y - .07, z - .08), (a + .32, y, z), uni('#c8d4f0', .6), .008)
    boite('ho_e', (x - 2.1, y - .16, h - 1.32), (x + 2.1, y - .02, h - .42), uni('#2f6fe0', .4), .02); image('ho_n', _panneau(['HÔPITAL'], 'hopital', '#2f6fe0', '#ffffff', 1500, 320, 270), 4.0, .85, (x, y - .17, h - .87), (R90, 0, 0), emit=1.0)
    ro = uni('#ff2f45', .3, 0, 2.6); cx, cz = x, h + 1.05; cylindre('ho_d', (cx, y + .4, cz), .72, .72, .10, uni('#ffffff', .5, 0, .8), 44, .02, (0, -1, 0)); boite('ho_c1', (cx - .15, y + .22, cz - .48), (cx + .15, y + .30, cz + .48), ro, .01); boite('ho_c2', (cx - .48, y + .22, cz - .15), (cx + .48, y + .30, cz + .15), ro, .01); boite('ho_m', (cx - .06, y + .4, h), (cx + .06, y + .5, h + .5), uni('#8a94b8', .4), 0)


def _gare(x, y, heure):
    """Façade de gare en brique : grande porte vitrée en arc, horloge, enseigne GARE."""
    br, cl, vi, ng = MP.matiere('pierre', '#d87a58', .9), uni('#fff0d8', .7), uni('#ffcf6a', .3, 0, 1.5), uni('#f4f7ff', .9); l, h = 5.4, 4.3
    boite('ga', (x - l / 2, y, 0), (x + l / 2, y + 2, h), br, .02); boite('ga_c', (x - l / 2 - .12, y - .14, h - .12), (x + l / 2 + .12, y + 2, h + .12), cl, .03); boite('ga_n', (x - l / 2 - .14, y - .18, h + .11), (x + l / 2 + .14, y + 2, h + .26), ng, .07); profil('ga_f', [(x - 1.35, h + .1), (x + 1.35, h + .1), (x + 1.0, h + 1.25), (x, h + 1.65), (x - 1.0, h + 1.25)], y - .10, y + .6, br, .03, 2); tuyau('ga_fn', [(x - 1.05, y + .2, h + 1.27), (x, y + .2, h + 1.70), (x + 1.05, y + .2, h + 1.27)], .10, ng, 10)
    os.makedirs(TMP, exist_ok=True); H_, M_ = (int(v) for v in heure.split(':')); im = Image.new('RGB', (500, 500), '#fffdf2'); d = ImageDraw.Draw(im); [d.line([250 + r * math.sin(a), 250 - r * math.cos(a), 250 + 228 * math.sin(a), 250 - 228 * math.cos(a)], fill=ENCRE, width=18 if i % 3 == 0 else 9) for i in range(12) for a in [i * math.pi / 6] for r in [176 if i % 3 == 0 else 196]]
    for a, q, w in ((math.pi * 2 * ((H_ % 12) + M_ / 60) / 12, 118, 28), (math.pi * 2 * M_ / 60, 178, 18)): d.line([250, 250, 250 + q * math.sin(a), 250 - q * math.cos(a)], fill=ENCRE, width=w)
    d.ellipse([228, 228, 272, 272], fill='#e8203a'); im.save(f'{TMP}/horl.png'); cylindre('ga_h', (x, y - .10, h + .66), .50, .50, .10, uni('#ffc62e', .3, .5), 44, .02, (0, -1, 0)); image('ga_hi', f'{TMP}/horl.png', .86, .86, (x, y - .212, h + .66), (R90, 0, 0), emit=.7, rond=True)
    boite('ga_e', (x - 2.28, y - .16, 3.08), (x - 1.18, y - .02, 3.46), uni('#2f4fb8', .4), .02); image('ga_nm', _panneau(['GARE'], 'gare_nom', '#2f4fb8', '#ffffff', 1000, 300, 250), 1.02, .31, (x - 1.73, y - .17, 3.27), (R90, 0, 0), emit=1.0)
    for dx in (-1.75, 0, 1.75): boite('ga_p', (x + dx - .56, y - .05, .02), (x + dx + .56, y - .01, 2.2), vi, 0); cylindre('ga_a', (x + dx, y - .01, 2.2), .56, .56, .04, vi, 40, 0, (0, -1, 0)); tuyau('ga_ar', [(x + dx + .62 * math.cos(a), y - .06, 2.2 + .62 * math.sin(a)) for a in np.linspace(0, math.pi, 24)], .07, cl, 10); [boite('ga_j', (x + dx + s * .62 - .07, y - .12, 0), (x + dx + s * .62 + .07, y, 2.2), cl, .02) for s in (-1, 1)]; [boite('ga_m', p, q, uni('#8a3a2a', .5), .006) for p, q in (((x + dx - .02, y - .09, .02), (x + dx + .02, y - .04, 2.72)), ((x + dx - .56, y - .09, 2.16), (x + dx + .56, y - .04, 2.24)), ((x + dx - .56, y - .09, .95), (x + dx + .56, y - .04, 1.01)))]


def place(sc, fps=24, duree=10, heure='19:40', neige=True, panneau=True, hopital=True):
    ng = uni('#e8eeff', .9); da = MP.matiere('dalles', '#b8bce0', .7); pi = MP.matiere('pierre', '#b8a8c8', .9)
    boite('sol', (-14, -6, -.12), (14, 7.4, 0), da, 0); boite('sol2', (-16, 11.0, -.12), (16, 26, 0), ng, 0); boite('route', (-2.9, 7.3, -.10), (-.5, 20, .01), uni('#6a70a8', .5), 0)
    # la rivière sous le pont
    boite('eau', (-16, 7.4, -.75), (16, 11.0, -.70), uni('#3a56b8', .06, .2, .05), 0); boite('quai1', (-16, 7.2, -.8), (16, 7.42, .0), pi, .02); [boite('gc', (a, 7.12, .0), (b, 7.34, .62), pi, .02) for a, b in ((-14, -3.0), (-.4, 14))]; [boite('gcn', (a, 7.08, .60), (b, 7.38, .70), ng, .04) for a, b in ((-14, -3.0), (-.4, 14))]
    boite('pont', (-3.0, 7.2, -.30), (-.4, 11.3, .02), pi, .02)
    for x in (-3.05, -.55): boite('par', (x, 7.1, 0), (x + .20, 11.3, .72), pi, .03); boite('par_n', (x - .03, 7.05, .70), (x + .23, 11.35, .82), ng, .05); [(boite('pil', (x - .06, y - .16, 0), (x + .26, y + .16, .96), pi, .03), boule('pil_b', (x + .10, y, 1.12), .15, ng, seg=18)) for y in (7.2, 11.2)]
    _gare(3.3, 6.0, heure)
    if hopital: _hopital(-3.9, 15.0)
    else: [_maison(*q, 7 + i) for i, q in enumerate(((-6.6, 14.6, 3.0, 3.3, '#8fb8e0', '#d8e0fa'), (-3.7, 15.6, 2.7, 3.9, '#e8a070', '#c8d0f0'), (-.6, 17.0, 2.6, 3.2, '#e8c878', '#d8e0fa')))]; [NT.sapin(f'saq{i}', (x, y, 0), h, 5 + i, neige=True) for i, (x, y, h) in enumerate(((-5.2, 12.6, 3.0), (-2.15, 14.2, 2.7), (-3.4, 12.2, 2.0)))]
    [_maison(*q, i) for i, q in enumerate(((2.2, 16.5, 3.2, 3.4, '#e8a070', '#c8d0f0'), (5.8, 15.5, 3.0, 3.0, '#8fb8e0', '#d8e0fa'), (-10.5, 13.5, 3.4, 3.0, '#e8c878', '#c8d0f0'), (-8.2, 5.8, 2.8, 3.3, '#b88ac8', '#d8e0fa'), (-5.2, 6.2, 2.6, 2.8, '#7fc0b0', '#c8d0f0')))]
    _lampadaire(-1.0 - 2.4, 4.6); _lampadaire(1.15, 4.4); [NT.sapin(f'sap{i}', (x, y, 0), h, i, neige=True) for i, (x, y, h) in enumerate(((-4.4, 3.6, 2.6), (-6.4, 12.3, 3.6), (.9, 12.6, 3.8)))]
    # panneau de rue : hôpital à gauche, gare à droite
    fo = uni('#2b3a6a', .4, .3); panneau and cylindre('pa', (.62, 3.5, 0), .035, .035, 2.62, fo, 14, .004)
    for z, t, c, s in () if not panneau else ((2.36, '< HÔPITAL', '#2f6fe0', -1), (2.06, 'GARE >', '#1f9d4d', 1)): boite('pa_c', (.62 - .46 + s * .22, 3.44, z - .13), (.62 + .46 + s * .22, 3.47, z + .13), uni(c, .4), .012); image('pa_t', _panneau([t], 'pan_' + str(len(t)), c, '#ffffff', 900, 240, 150), .88, .235, (.62 + s * .22, 3.43, z), (R90, 0, 0), emit=.3)
    bo = MP.matiere('planches', '#b06a38', .4, (0, 90, 0)); [boite('bc', (-2.7, 3.0 + .14 * i, .44), (-1.4, 3.11 + .14 * i, .48), bo, .01) for i in range(3)]; [boite('bcd', (-2.7, 3.46 + .03 * i, .62 + .15 * i), (-1.4, 3.49 + .03 * i, .73 + .15 * i), bo, .01) for i in range(2)]; [boite('bcp', (x, 3.0, 0), (x + .06, 3.5, .9), fo, .01) for x in (-2.6, -1.56)]; [boule('bcn', (x, 3.14, .5), .13, ng, (1.4, 1.2, .42), 16) for x in (-2.55, -2.3, -2.02, -1.75, -1.5)]
    r = np.random.default_rng(2); [boule('tas', (r.uniform(-6, 6), r.uniform(4.7, 6.9), 0), r.uniform(.18, .4), ng, (1.4, 1, .4), 16) for _ in range(16)]
    if neige: FAC.neige(sc, fps, duree, ((-4, 1.0, -.1), (4, 6.4, 5.2)), 210)
    FAC._lampe('pg_d', 95, 3.0, (1, .88, .74), (-1.0, -2.6, 3.0), (52, 0, -14)); FAC._lampe('pg_h', 300, 6, (.86, .90, 1), (-3.4, 11.8, 6.5), (62, 0, 6)); FAC._lampe('pg_g', 70, 3.0, (1, .80, .54), (3.0, 3.0, 3.6), (62, 0, -4)); FAC._lampe('pg_p', 60, 3.0, (1, .84, .62), (-1.7, 8.6, 3.6))
    nom = lambda *n: [o for o in bpy.data.objects if o.name.split('.')[0] in n]   # enseignes : à cacher quand un chiffre passe devant
    return {'g': (-.50, 1.35, 0), 'c': (0, 1.35, 0), 'd': (.50, 1.35, 0), 'hopital': (-3.9, 15.0, 3.6), 'gare': (3.3, 6.0, 2.6), 'pont': (-1.7, 9.0, .5), 'enseigne': nom('ho_e', 'ho_n'), 'gare_nom': nom('ga_e', 'ga_nm')}


def lumiere(sc): FAC.lumiere(sc, 'soir')


if __name__ == '__main__':   # contrôle : python decor_rue_gare.py sortie_dir pct
    from plans_toi import controle
    import sys
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; P = place(sc); lumiere(sc); [cylindre('perso', P[k], .24, .17, 1.72, uni(c, .7), 24, .05) for k, c in (('g', '#4a8a7a'), ('d', '#2f9e4a'))]
    controle(sc, sys.argv[1], int(sys.argv[2]), [('large', (0, -2.4, 1.6), (0, 4, 1.75), 22), ('hopital', (.35, -.4, 1.7), (-2.6, 12, 2.4), 24), ('gare', (-.4, -.4, 1.7), (2.4, 6, 2.2), 22)])
