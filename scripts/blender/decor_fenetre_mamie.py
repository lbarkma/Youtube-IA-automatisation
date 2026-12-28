"""Chez Mamie un soir d'anniversaire, vu de DEHORS par la grande fenêtre (28/12), Shorts ET longues :

    import decor_fenetre_mamie as FM
    P = FM.maison(sc, 24, DUREE, bougies=16)   # mur de brique, neige, fenêtre allumée ; dedans : table, DEUX assiettes, gâteau au chocolat et ses bougies
    FM.couvercle(P, 24, t)                     # la cloche se pose sur le gâteau, les bougies s'éteignent
    FM.lumiere(sc)
On filme vers +Y. Dehors : P['dehors_g'], P['dehors_d'] (dans le noir, devant la fenêtre) ; dedans : P['mamie'] (derrière la table). Pour un gros plan de Mamie : caméra à y > 1,75 (déjà dans la pièce).
"""
import math, os

import bpy
import numpy as np

import decor_fac as FAC
import matieres_peintes as MP
import nature_toi as NT
from decor_boulangerie import _panneau
from decor_hall_gare import image
from decor_maison_campagne import boite, cylindre, pot, tuyau, uni
from decor_salon_noel import boule

R90 = math.pi / 2; YF, YT, YM = 1.60, 2.75, 4.6; TMP = '/tmp/decor_fenetre_mamie'   # fenêtre, table, mur du fond


def gateau(x, y, z, n=16, k=1.0):
    ch, cr, bl = uni('#6a3820', .45), uni('#8a4e2c', .4), uni('#fff6ea', .5); cylindre('ga_p', (x, y, z), .25 * k, .25 * k, .015, bl, 48, .004); cylindre('ga1', (x, y, z + .015), .20 * k, .20 * k, .13 * k, ch, 56, .02); cylindre('ga2', (x, y, z + .13 * k), .205 * k, .195 * k, .035, cr, 56, .014); [boule('ga_c', (x + .175 * k * math.cos(a), y + .175 * k * math.sin(a), z + .175 * k), .024 * k, bl, (1, 1, .9), 12) for a in np.linspace(0, 2 * math.pi, 15)[:-1]]
    L, r = [], np.random.default_rng(2)
    for i in range(n):
        d, a = (.055 if i < n // 3 else .125) * k, i * 2.399; bx, by = x + d * math.cos(a), y + d * math.sin(a); cylindre('bo', (bx, by, z + .16 * k), .007, .007, .085, uni(('#ff6f8a', '#7fd0ff', '#ffd23a', '#9aef8a')[i % 4], .5), 10); L.append(boule('bo_f', (bx, by, z + .16 * k + .112), .015, uni('#ffb82e', .3, 0, 14), (.8, .8, 1.7), 10))
    return L


def maison(sc, fps=24, duree=10, bougies=16, neige=True, banniere=('80 ANS !',)):
    br = MP.matiere('pierre', '#a86a7a', .9); ng = uni('#dfe6ff', .9); cr = uni('#fff2e0', .5); a, b, z0, z1 = -1.02, 1.02, .86, 2.34
    boite('sol', (-8, -6, -.12), (8, YF, 0), ng, 0); NT.relief('sn', (-8, -5, 8, YF), 80, 50, lambda x, y: .05 * np.sin(x * 1.7) * np.cos(y * 1.5) + .02, lambda x, y, *q: np.broadcast_to(NT.lin('#dfe6ff'), (*np.shape(x), 3)))
    [boite('mur', p, q, br, .01) for p, q in (((-6, YF, 0), (a, YF + .22, 4.4)), ((b, YF, 0), (6, YF + .22, 4.4)), ((a, YF, 0), (b, YF + .22, z0)), ((a, YF, z1), (b, YF + .22, 4.4)))]
    [boite('fe', p, q, cr, .02) for p, q in (((a - .10, YF - .05, z0 - .02), (a + .02, YF + .10, z1 + .10)), ((b - .02, YF - .05, z0 - .02), (b + .10, YF + .10, z1 + .10)), ((a - .10, YF - .05, z1 - .02), (b + .10, YF + .10, z1 + .10)), ((a - .18, YF - .20, z0 - .10), (b + .18, YF + .12, z0)))]; cro = [boite('fe_m', (x - .018, YF + .02, z0), (x + .018, YF + .07, z1), cr, .008) for x in (-.60, .60)] + [ boite('fe_t', (a, YF + .02, 2.08), (b, YF + .07, 2.115), cr, .008)]; boite('fe_n', (a - .16, YF - .18, z0 - .01), (b + .16, YF - .02, z0 + .05), ng, .03); [boite('vo', (s * 1.44 - .32, YF - .07, z0 - .04), (s * 1.44 + .32, YF - .01, z1 + .08), uni('#3f7a6a', .6), .02) for s in (-1, 1)]; [boite('vo_l', (s * 1.44 - .27, YF - .085, z), (s * 1.44 + .27, YF - .06, z + .05), uni('#4f9280', .6), .008) for s in (-1, 1) for z in np.arange(z0 + .04, z1, .11)]
    boite('toi', (-6.2, YF - .55, 4.3), (6.2, YF + .3, 4.5), ng, .06); [cylindre('gl', (x, YF - .5, 4.3 - h), .004, .03, h, uni('#dff2ff', .1, 0, .3), 10) for x, h in zip(np.arange(-2, 2.1, .22), np.random.default_rng(1).uniform(.12, .42, 20))]
    # la pièce : papier peint, table, deux assiettes, gâteau, chaises, lampe, bannière
    mu = MP.matiere('crepi', '#ffc98a', .8, varie=.06); boite('p_s', (-2.4, YF + .2, -.1), (2.4, YM, 0), MP.matiere('planches', '#c07a42', .5), 0); boite('p_f', (-2.4, YM, 0), (2.4, YM + .1, 3), mu, 0); [boite('p_c', (min(s * 2.4, s * 2.5), YF + .2, 0), (max(s * 2.4, s * 2.5), YM, 3), mu, 0) for s in (-1, 1)]; boite('p_p', (-2.4, YF + .2, 2.9), (2.4, YM, 3), uni('#fff0dc', .9, 0, .05), 0); boite('p_l', (-2.4, YM - .03, 0), (2.4, YM, .95), uni('#fff2e0', .6), .01)
    bo = MP.matiere('planches', '#b0693a', .45, (0, 90, 0)); boite('ta', (-.86, YT - .42, .84), (.86, YT + .36, .90), bo, .02); boite('na', (-.80, YT - .43, .60), (.80, YT + .30, .912), uni('#fff8f0', .8), .015); [cylindre('na_p', (x, YT - .432, .655), .028, .028, .004, uni('#e8506a', .7), 18, 0, (0, -1, 0)) for x in np.arange(-.74, .78, .115)]
    for x in (-.56, .56): cylindre('as', (x, YT - .12, .915), .09, .145, .018, uni('#ffffff', .2), 40, .005); cylindre('as2', (x, YT - .12, .930), .07, .10, .008, uni('#8fc4ea', .25), 36, .002); cylindre('ve', (x * .60, YT + .10, .915), .036, .044, .12, uni('#c8ecff', .08, 0, .2), 24, .004); [boite('co', (x + s * .19 - .009, YT - .24, .915), (x + s * .19 + .009, YT, .922), uni('#d8dcec', .2, .8), .003) for s in (-1, 1)]
    F = gateau(0, YT - .10, .912, bougies); cl = NT.lier(bpy.data.objects.new('cloche', None)); C = [boule('cl', (0, 0, 0), .26, uni('#dfe6f4', .12, .75), (1, 1, .95), 40), cylindre('cl_b', (0, 0, -.02), .27, .27, .02, uni('#dfe6f4', .2, .7), 48, .006), boule('cl_p', (0, 0, .27), .03, uni('#ffc62e', .3, .6), seg=14)]; [setattr(o, 'parent', cl) for o in C]; cl.location = (0, YT - .10, 3.6)
    boite('bn', (-.80, YM - .05, 2.02), (.80, YM - .02, 2.40), uni('#e8506a', .6), .01); image('bn_t', _panneau(list(banniere), 'ban_' + banniere[0][:2], '#e8506a', '#ffffff', 1300, 300, 230), 1.54, .355, (0, YM - .056, 2.21), (R90, 0, 0), emit=.25); [(boule('bal', (x, YM - .35, z), .17, uni(c, .3), (1, 1, 1.18), 24), tuyau('bal_f', [(x, YM - .35, z - .2), (x + .03, YM - .3, 1.0)], .004, cr, 5)) for x, z, c in ((-1.30, 1.9, '#7fd0ff'), (-1.05, 2.25, '#ffd23a'), (1.20, 2.05, '#9aef8a'), (1.45, 1.75, '#ff8ac0'))]
    boite('bu', (1.05, YM - .45, 0), (1.95, YM, .85), bo, .02); [cylindre('ca', (1.2 + .2 * i, YM - .25, .85), .05, .05, h, uni(c, .5), 20, .006) for i, (h, c) in enumerate(((.2, '#ffb84a'), (.14, '#8fc4ea'), (.24, '#e8506a')))]
    for s in (-1, 1): [cylindre('ri', (s * (1.06 - .055 * i), YF + .32 + .03 * (i % 2), z0 - .05), .045, .035, 1.62, uni('#ff8a6a' if i % 2 else '#ffa284', .8), 12) for i in range(5)]
    FAC._lampe('fm_i', 34, 1.2, (1, .80, .50), (0, YT, 2.8)); FAC._lampe('fm_b', 2.2, .15, (1, .66, .28), (0, YT - .34, 1.35), genre='POINT'); FAC._lampe('fm_d', 17, 1.6, (1, .84, .60), (0, YF + .35, 2.25), (58, 0, 0)); FAC._lampe('fm_s', 24, .8, (1, .74, .42), (0, YF - .02, 1.65), (90, 0, 180)); FAC._lampe('fm_n', 40, 3.0, (.62, .74, 1), (-2.2, -2.6, 3.0), (52, 0, -32))
    if neige: FAC.neige(sc, fps, duree, ((-3, .1, -.1), (3, YF - .1, 4.4)), 120)
    return {'dehors_g': (-.62, .80, 0), 'dehors_d': (.62, .80, 0), 'mamie': (0, YT + .72, .10), 'flammes': F, 'cloche': cl, 'gateau': (0, YT - .10, 1.0), 'vitre': (0, YF, 1.6), 'croisee': cro}


def couvercle(P, fps, t, dure=.45):
    c = P['cloche']; x, y = P['gateau'][:2]
    for u, z in ((0, 3.6), (t - .02, 1.85), (t + dure, .955)): c.location = (x, y, z); c.keyframe_insert('location', frame=1 + max(0, u) * fps)
    [(setattr(o, 'hide_render', h), o.keyframe_insert('hide_render', frame=int(1 + q * fps))) for o in P['flammes'] for q, h in ((0, False), (t + dure * .55, True))]
    [(setattr(o, 'hide_render', h), o.keyframe_insert('hide_render', frame=int(1 + q * fps))) for o in c.children for q, h in ((0, True), (t, False))]


def lumiere(sc): FAC.lumiere(sc, 'soir')


if __name__ == '__main__':   # contrôle : python decor_fenetre_mamie.py sortie_dir pct
    import sys
    from plans_toi import controle
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; P = maison(sc); lumiere(sc); couvercle(P, 24, 1); cylindre('perso', P['dehors_g'], .24, .17, 1.72, uni('#2f9e4a', .7), 24, .05); cylindre('mam', P['mamie'], .24, .17, 1.62, uni('#a85aa0', .7), 24, .05)
    controle(sc, sys.argv[1], int(sys.argv[2]), [('fm_large', (0, -2.0, 1.55), (0, 2, 1.65), 23, 5), ('fm_vitre', (.1, .0, 1.60), (0, 2.8, 1.40), 26, 5), ('fm_dedans', (.05, 1.90, 1.65), (0, 3.4, 1.28), 24, 5), ('fm_cloche', (.05, 1.90, 1.65), (0, 3.4, 1.28), 24, 60)])
