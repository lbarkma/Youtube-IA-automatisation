"""Entrée d'une maison le soir (28/12) : porte rouge VITRÉE (on voit qui est derrière), la pluie dehors, et l'escalier noir juste à côté. Shorts ET longues :

    import decor_entree_vitree as EV
    P = EV.entree(sc)                                   # on filme vers +Y : porte à gauche (x = 0), escalier à droite (x = 1.45)
    EV.pluie(P, 24, DUREE)                              # la pluie tombe en boucle, seulement derrière celui qui est sous l'auvent
    EV.lumieres(P, 24, [(0, True), (12.4, False)])      # allumé / éteint (interrupteur entre la porte et l'escalier) ; éteint = lune + lanterne dehors
    EV.haut(P, 24, [(0, 6), (28.2, 6), (28.8, 34)])     # angle de la porte entrouverte en haut de l'escalier (derrière : tout noir)
    EV.poignee(P, 24, [(29.4, 30.8)])                   # la poignée bouge toute seule
    EV.lumiere(sc)
Places : 'porte' (le dos à la porte), 'g', 'c', 'marche' (en bas de l'escalier), 'dehors' (derrière la vitre), 'haut' (la porte du haut), 'inter' (l'interrupteur).
Portemanteau à trois noms sur le mur de gauche : MAMAN et TOI ont leur manteau, la patère de PAPA est vide.
"""
import math, os

import bpy
import numpy as np

import decor_fac as FAC
import decor_mamie as DM
import matieres_peintes as MP
import nature_toi as NT
from decor_boulangerie import _panneau
from decor_camion import _maison, dessin
from decor_garage import profil
from decor_hall_gare import image
from decor_maison_campagne import boite, cylindre, tuyau, uni
from decor_porte import _axe
from decor_salon_noel import boule

TMP = '/tmp/decor_entree_vitree'; R90 = math.pi / 2; Y, H, XG, XD = 3.6, 2.75, -1.10, 2.05; A, B, HP = -.52, .52, 2.05; EX0, EX1 = .97, 1.95; NM, GI, HM = 15, .26, .185   # escalier : 15 marches


def _porte(y):
    """Porte rouge, grande vitre à petits bois en haut, panneau plein en bas, poignée qui peut bouger."""
    cr, ro, rc, o_ = uni('#fbf3e6', .55), uni('#e8503a', .45), uni('#ff7a5a', .45), uni('#ffc62e', .25, .7, .1); z0, z1, m = .94, 1.95, .09
    [boite('po_c', p, q, cr, .015) for p, q in (((A - .13, y - .10, 0), (A, y + .12, 2.18)), ((B, y - .10, 0), (B + .13, y + .12, 2.18)), ((A - .13, y - .10, HP), (B + .13, y + .12, 2.20)))]; boite('po_seuil', (A, y - .08, 0), (B, y + .12, .025), uni('#b8743a', .5), .008)
    [boite('po', p, q, ro, .010) for p, q in (((A + .004, y - .03, .03), (B - .004, y + .025, z0)), ((A + .004, y - .03, z1), (B - .004, y + .025, HP - .004)), ((A + .004, y - .03, z0 - .01), (A + m, y + .025, z1 + .01)), ((B - m, y - .03, z0 - .01), (B - .004, y + .025, z1 + .01)))]
    [boite('po_p', (a, y - .048, .20), (b, y - .025, .84), rc, .014) for a, b in ((A + .11, -.05), (.05, B - .11))]; [boite('po_m', p, q, rc, .006) for p, q in (((A + m, y - .040, z0), (B - m, y - .028, z0 + .03)), ((A + m, y - .040, z1 - .03), (B - m, y - .028, z1)), ((A + m, y - .040, z0), (A + m + .03, y - .028, z1)), ((B - m - .03, y - .040, z0), (B - m, y - .028, z1)))]
    # gouttes sur la vitre
    r = np.random.default_rng(4); g = uni('#8fa8e8', .05, .1, .12)
    bx = lambda: r.choice((-1, 1)) * r.uniform(.20, B - m - .04)   # jamais devant le visage
    for i in range(34): x, z, k = bx(), r.uniform(z0 + .05, z1 - .05), r.uniform(.002, .0045); boule('goutte', (x, y + .012, z), k, g, (1, .5, 1.25), 8)
    for i in range(9): x, z = bx(), r.uniform(z0 + .25, z1 - .05); tuyau('coule', [(x, y + .012, z), (x + .004, y + .012, z - .06), (x - .002, y + .012, z - r.uniform(.10, .2))], .0018, g, 6)
    # poignée à béquille (tourne autour de son axe) et verrou
    e = _axe('poignee', (.44, y - .05, 1.00)); bpy.context.view_layer.update(); boite('po_pl', (.405, y - .045, .86), (.475, y - .03, 1.12), o_, .01)
    for o in (tuyau('po_t', [(.44, y - .04, 1.00), (.44, y - .10, 1.00), (.42, y - .105, 1.00), (.29, y - .105, 1.00)], .016, o_), boule('po_b', (.285, y - .105, 1.00), .020, o_, seg=12)): o.parent = e; o.matrix_parent_inverse = e.matrix_world.inverted()
    boite('po_v', (.33, y - .065, 1.20), (.49, y - .03, 1.27), o_, .008); cylindre('po_v2', (.40, y - .085, 1.235), .022, .022, .025, o_, 18, .004, (0, -1, 0))
    return e


def entree(sc):
    os.makedirs(TMP, exist_ok=True); cr = uni('#fbf3e6', .55); bo = MP.matiere('planches', '#b8743a', .45, (0, 90, 0)); mur = MP.matiere('crepi', '#7fa8d8', .8, varie=.10); lam = uni('#fff0d4', .6); or_ = uni('#ffc62e', .25, .7, .1); rai = uni('#e0c49a', .7); n = uni('#3a3478', .5, .3); L = []
    boite('sol', (XG, -4, -.1), (XD, Y + .1, 0), MP.matiere('planches', '#d09a5c', .7), 0); boite('plaf', (XG, -4, H), (XD, Y, H + .1), uni('#ffeacc', .9, 0, .16), 0)
    # murs : le fond est percé par la porte puis par la cage d'escalier
    [boite('mur_f', p, q, mur, 0) for p, q in (((XG, Y, 0), (A - .06, Y + .2, H)), ((B + .06, Y, 0), (EX0, Y + .2, H)), ((A - .1, Y, 2.16), (B + .1, Y + .2, H)), ((EX1, Y, 0), (XD + .1, Y + .2, H)))]; boite('mur_d', (XD, -4, 0), (XD + .1, Y, H), mur, 0); boite('mur_g', (XG - .1, -4, 0), (XG, Y, H), mur, 0)
    for s, x in ((1, XG), (-1, XD)):
        a = lambda e, q0, q1, nom, m, r: boite(nom, (min(x, x + s * e), q0[0], q0[1]), (max(x, x + s * e), q1[0], q1[1]), m, r)
        a(.03, (-4, 0), (Y, .90), 'lam', lam, .004); a(.05, (-4, .90), (Y, .96), 'cim', cr, .012); a(.05, (-4, H - .12), (Y, H), 'cor', cr, .012); [a(.034, (y, .12), (y + .012, .84), 'rai', rai, 0) for y in np.arange(-3.9, Y, .21)]
    for a, b in ((XG, A - .14), (B + .14, EX0 - .06)): boite('lam_f', (a, Y - .03, 0), (b, Y, .90), lam, .004); boite('cim_f', (a, Y - .05, .90), (b, Y, .96), cr, .012); [boite('rai', (x, Y - .034, .12), (x + .012, Y, .84), rai, 0) for x in np.arange(a + .1, b - .04, .15)]
    boite('cor_f', (XG, Y - .05, H - .12), (XD, Y, H), cr, .012); [boite('cad_e', (x - .06, Y - .06, 0), (x + .02, Y + .02, H - .12), cr, .012) for x in (EX0, EX1 + .04)]
    # escalier : marches de bois, contremarches crème, tapis rouge au milieu, cage étroite, main courante
    y0 = Y - .42; zh = NM * HM; yh = y0 + NM * GI; mc = MP.matiere('crepi', '#5f7fb8', .85, varie=.08)
    for i in range(NM):
        y = y0 + i * GI; z = (i + 1) * HM; boite('mar', (EX0 - .02 if y < Y - .01 else EX0, y - .025, z - .035), (EX1, y + GI, z), bo, .008); boite('cmar', (EX0, y, z - HM), (EX1, y + .02, z - .035), cr, .003)
        boite('tap_m', (EX0 + .20, y - .034, z - .002), (EX1 - .20, y + GI, z + .010), uni('#c83a50', .95), .006); boite('tap_c', (EX0 + .20, y - .036, z - HM + .01), (EX1 - .20, y - .008 + .02, z + .004), uni('#b02c44', .95), .003); cylindre('tri', (EX0 + .17, y - .010, z - HM + .022), .008, .008, EX1 - EX0 - .34, or_, 8, 0, (1, 0, 0))
    boite('cage_g', (EX0 - .1, Y, 0), (EX0, yh + 1.4, zh + 2.7), mc, 0); boite('cage_d', (EX1, Y, 0), (EX1 + .1, yh + 1.4, zh + 2.7), mc, 0); boite('cage_h', (EX0 - .1, Y, zh + 2.5), (EX1 + .1, yh + 1.5, zh + 2.6), mc, 0); boite('cage_f', (EX0 - .1, Y + .1, H), (EX1 + .1, Y + .2, zh + 2.6), mc, 0); boite('cage_b', (EX0 - .1, yh + 1.32, zh), (EX1 + .1, yh + 1.4, zh + 2.6), mc, 0); boite('palier', (EX0, yh - .02, zh - .2), (EX1, yh + 1.3, zh), bo, .006)
    tuyau('main', [(EX1 - .07, y0 + .2, 1.02), (EX1 - .07, yh - .2, zh + .78)], .024, bo, 12); [tuyau('main_f', [(EX1, y0 + GI * i, HM * i + .76), (EX1 - .07, y0 + GI * i, HM * i + .84)], .010, or_, 6) for i in (2, 6, 10, 14)]
    [boite('ph_n', p, q, uni('#04040a', 1), 0) for p, q in (((EX0 + .02, yh + 1.29, zh), (EX1 - .02, yh + 1.31, zh + 2.1)),)]; yp = yh + 1.24; [boite('ph_c', p, q, cr, .01) for p, q in (((EX0, yp - .06, zh), (EX0 + .08, yp + .04, zh + 2.05)), ((EX1 - .08, yp - .06, zh), (EX1, yp + .04, zh + 2.05)), ((EX0, yp - .06, zh + 1.97), (EX1, yp + .04, zh + 2.06)))]
    eh = _axe('porte_haut', (EX0 + .08, yp - .04, zh)); bpy.context.view_layer.update(); q = [boite('ph', (EX0 + .085, yp - .06, zh + .01), (EX1 - .085, yp - .02, zh + 1.96), uni('#e8dcc8', .55), .010), boule('ph_b', (EX1 - .15, yp - .09, zh + .98), .034, or_, seg=14)] + [boite('ph_p', (EX0 + .17, yp - .072, zh + a), (EX1 - .17, yp - .055, zh + b), uni('#fff2dc', .55), .010) for a, b in ((.18, .84), (1.02, 1.80))]
    for o in q: o.parent = eh; o.matrix_parent_inverse = eh.matrix_world.inverted()
    monsieur_carotte(EX0 + .30, y0 + GI + .13, 2 * HM + .012, .35)   # le doudou posé sur la 2e marche
    # interrupteur, tapis, paillasson, plafonnier
    boite('int', (.755, Y - .018, 1.13), (.855, Y, 1.27), uni('#fffaf0', .3), .008); ei = _axe('bascule', (.805, Y - .02, 1.20)); bpy.context.view_layer.update(); o = boite('int_b', (.780, Y - .034, 1.165), (.830, Y - .014, 1.235), uni('#ffffff', .25), .006); o.parent = ei; o.matrix_parent_inverse = ei.matrix_world.inverted(); ei.rotation_euler.x = math.radians(12)
    for i, (e, c) in enumerate(((0, '#d8405a'), (.07, '#ffd98a'), (.12, '#d8405a'))): boite('tapis', (-.50 + e, -2.6 + e, .004 * i), (.62 - e, 2.75 - e, .004 * i + .008), uni(c, .95), .003)
    image('paill', _panneau(['BIENVENUE'], 'paill', '#b87a3a', '#3a2450', 1000, 460, 170), .86, .40, (0, Y - .36, .014), (0, 0, 0)); cylindre('pla', (.4, 1.2, H - .06), .20, .17, .06, uni('#fff0c0', .4, 0, 2.6), 36, .012)
    # portemanteau à trois noms
    boite('pat', (XG, 1.72, 1.66), (XG + .03, 3.12, 1.80), bo, .01)
    for y, nom, c, l in ((2.00, 'TOI', '#ffc62e', .70), (2.42, 'PAPA', None, 0), (2.84, 'MAMAN', '#e8506a', .86)):
        boule('pat_b', (XG + .085, y, 1.70), .026, or_); tuyau('pat_t', [(XG + .02, y, 1.73), (XG + .06, y, 1.72), (XG + .085, y, 1.70)], .012, or_, 8); image('pat_n', _panneau([nom], 'pat_' + nom, '#fff6e0', '#2b2470', 560, 200, 150 if len(nom) < 5 else 128), .30, .107, (XG + .012, y, 1.90), (R90, 0, R90), emit=.12)
        if c: m = uni(c, .85); cylindre('man', (XG + .15, y, 1.62 - l), .155, .115, l, m, 28, .05); boule('epa', (XG + .15, y, 1.59), .5, m, (.21, .26, .15), 22); [tuyau('man_m', [(XG + .17, y + s * .12, 1.56), (XG + .19, y + s * .175, 1.38), (XG + .19, y + s * .185, 1.62 - l * .75)], .044, m, 12) for s in (-1, 1)]; [boule('bou', (XG + .305, y, 1.42 - .15 * i), .014, or_, seg=10) for i in range(3)]
    [boite('chau', (XG + .06, y, 0), (XG + .34, y + .10, .09), uni(c, .5), .03) for y, c in ((1.95, '#f4f4fa'), (2.08, '#f4f4fa'), (2.76, '#a83a5a'), (2.89, '#a83a5a'))]
    for y, k in ((1.05, 1), (.35, 3)): w, h = .46, .345; boite('ca_c', (XG, y - w / 2 - .035, 1.60 - h / 2 - .035), (XG + .025, y + w / 2 + .035, 1.60 + h / 2 + .035), bo, .008); image('ca', dessin(k), w, h, (XG + .032, y, 1.60), (R90, 0, R90), emit=.12)
    # dehors : le perron mouillé sous l'auvent, l'allée qui brille, la haie, les maisons allumées, un réverbère
    mo = uni('#4a5288', .10, .1, .3); boite('deh_p', (-1.6, Y + .12, -.10), (EX0 - .12, Y + 1.7, .0), MP.matiere('dalles', '#7a80b8', .35), .02); boite('deh_a', (-.75, Y + 1.7, -.2), (.65, Y + 14, -.12), mo, .01); boite('deh_h', (-14, Y + 1.6, -.4), (14, Y + 30, -.15), uni('#2f6a50', .8), 0)
    [cylindre('flaq', (x, y, -.148), r_, r_, .006, uni('#8a9ae0', .03, .3, .5), 40) for x, y, r_ in ((-1.7, Y + 3.4, .55), (1.6, Y + 4.4, .6), (-1.2, Y + 6.2, .7))]; [_maison(*q, i) for i, q in enumerate(((-3.2, Y + 9.2, 2.9, 2.9, '#d88a60', '#4a4a90'), (1.0, Y + 10.0, 2.9, 3.2, '#7f9fd8', '#5a3f80'), (5.0, Y + 9.4, 2.7, 2.7, '#d8b060', '#4a4a90')))]
    [NT.buisson(f'bu{i}', (x, y, -.15), .55, graine=i + 1) for i, (x, y) in enumerate(((-1.7, Y + 2.3), (-2.7, Y + 2.9), (1.5, Y + 2.8), (2.6, Y + 3.2)))]; [NT.sapin(f'sap{i}', (x, y, -.2), h, i + 1, False) for i, (x, y, h) in enumerate(((-4.4, Y + 6.6, 3.2), (3.0, Y + 7.0, 2.9)))]
    profil('auv', [(-1.05, 2.42), (1.05, 2.42), (0, 2.86)], Y + .2, Y + 1.5, uni('#7a3f50', .7), .02, 2); [boite('auv_p', (x - .05, Y + 1.36, 0), (x + .05, Y + 1.46, 2.45), cr, .012) for x in (-.96, .80)]
    tuyau('rev', [(-1.05, Y + 5.0, -.1), (-1.05, Y + 5.0, 2.75), (-.86, Y + 5.0, 2.92)], .035, n, 10); boule('rev_a', (-.82, Y + 5.0, 2.86), .11, uni('#ffe49a', .3, 0, 7), (1, 1, .7), 18); FAC._lampe('rev_l', 70, .5, (1, .82, .52), (-.8, Y + 4.8, 2.7))
    FAC._lampe('deh_l', 30, 1.4, (.62, .74, 1), (.6, Y + 2.6, 3.4), (38, 0, 0)); FAC._lampe('deh_f', 17, .7, (1, .86, .62), (0, Y + .45, 2.32), (24, 0, 0)); cylindre('deh_g', (0, Y + .75, 2.36), .10, .10, .05, uni('#ffe49a', .3, 0, 6), 24, .01)
    lamp = [FAC._lampe('co_h', 40, 1.0, (1, .86, .62), (.4, 1.2, H - .14)), FAC._lampe('co_d', 58, 1.8, (1, .93, .84), (.2, -2.8, 2.2), (66, 0, -4)), FAC._lampe('esc', 7, .5, (1, .86, .66), (1.45, Y + .2, 2.5))]
    lune = [FAC._lampe('lune', 32, 1.8, (.46, .58, 1), (.5, -2.6, 2.3), (64, 0, -4)), FAC._lampe('lune_e', 6, .6, (.40, .52, 1), (1.45, yh - 1.6, zh + 2.3), (-20, 0, 0)), FAC._lampe('lune_p', 7, .8, (.55, .66, 1), (0, Y - .5, 2.4), (-30, 0, 0))]
    return {'poignee': _porte(Y), 'haut_axe': eh, 'bascule': ei, 'lampes': lamp, 'lune': lune, 'pla': bpy.data.materials.get('pla'), 'porte': (0, Y - .5, 0), 'g': (-.42, 2.0, 0), 'c': (.45, 1.8, 0), 'marche': (1.40, 2.75, 0), 'dehors': (0, Y + .62, 0), 'haut': (1.45, yp, zh), 'inter': (.80, Y, 1.2), 'doudou': (EX0 + .30, y0 + GI + .13, 2 * HM + .13), 'patere': (XG, 2.42, 1.6)}


def monsieur_carotte(x, y, z, r=0):
    """Doudou carotte assis (28/12) : corps orange tricoté, fanes vertes, deux yeux boutons."""
    e = NT.lier(bpy.data.objects.new('doudou', None)); o_, v, k, f = uni('#ff8a2a', .95), uni('#4fb050', .95), uni('#2a2440', .3), uni('#d86a14', .95)
    L = [boule('dd', (0, 0, .125), .5, o_, (.17, .15, .21), 24), boule('dd', (0, 0, .055), .5, o_, (.12, .115, .13), 20)] + [tuyau('dd_r', [(a, -.070 + .35 * a * a, h), (0, -.0755, h - .004), (-a, -.070 + .35 * a * a, h)], .004, f, 6) for a, h in ((.045, .085), (.040, .062))]
    L += [boule('dd_f', (.035 * s, 0, .255 + .012 * (1 - abs(s))), .5, v, (.032, .028, .10), 14) for s in (-1, 0, 1)] + [boule('dd_y', (s * .032, -.073, .150), .013, k, seg=12) for s in (-1, 1)] + [tuyau('dd_s', [(-.018, -.077, .118), (0, -.079, .110), (.018, -.077, .118)], .0045, k, 6)]
    L += [boule('dd_b', (s * .092, -.02, .11), .5, o_, (.05, .05, .09), 14) for s in (-1, 1)] + [boule('dd_p', (s * .045, -.07, .025), .5, o_, (.06, .10, .05), 14) for s in (-1, 1)]
    for o in L: o.parent = e
    e.location = (x, y, z); e.rotation_euler.z = r; return e


def pluie(P, fps, duree, vitesse=6.5):
    """Trois rideaux de traits qui descendent en boucle, à partir de 1,6 m derrière la porte (celui de l'auvent reste au sec)."""
    r = np.random.default_rng(7); pas = 3.0
    for k, (y, nb, la, lo, cou) in enumerate(((Y + 1.9, 46, .0028, .17, '#b4c6fa'), (Y + 3.2, 110, .005, .26, '#93a8ea'), (Y + 5.6, 190, .009, .38, '#7488d0'))):
        V, F = [], []; larg = 1.6 + .9 * k
        for i in range(nb):
            x, z = r.uniform(-larg, min(larg, .80)), r.uniform(0, pas)   # jamais dans la cage d'escalier (x > 0,87)
            for q in (0, 1, 2): j = len(V); zz = z + q * pas - .4; V += [(x, y, zz), (x + la, y, zz), (x + la + .02, y, zz + lo), (x + .02, y, zz + lo)]; F.append((j, j + 1, j + 2, j + 3))
        me = bpy.data.meshes.new('pluie'); me.from_pydata(V, [], F); me.materials.append(uni(cou, 1, 0, .9)); o = NT.lier(bpy.data.objects.new('pluie', me)); o.visible_shadow = False; o.visible_diffuse = False
        for i in range(int(duree * fps) + 2): o.location.z = -((i / fps * (vitesse + k * .4) + k) % pas); o.keyframe_insert('location', index=2, frame=i + 1)
        DM._marche(o)


def lumieres(P, fps, cles, fond=.012):
    """cles = [(t, allumé ?)]. Éteint : la lune par les fenêtres et la lanterne du perron. L'interrupteur bascule."""
    im = lambda t: int(round(t * fps)) + 1
    for l, on, off in [(l, 1, fond) for l in P['lampes']] + [(l, .12, 1) for l in P['lune']]:
        d = l.data; base = d.energy
        for t, a in cles: d.energy = base * (on if a else off); d.keyframe_insert('energy', frame=im(t))
        DM._marche(d)
    b = bpy.context.scene.world.node_tree.nodes['Background'].inputs[1]; base = b.default_value
    for t, a in cles: b.default_value = base * (1 if a else .45); b.keyframe_insert('default_value', frame=im(t))
    for m in bpy.data.materials:   # le plafonnier et le plafond ne brillent plus
        for ob in [o for o in bpy.data.objects if o.name.split('.')[0] in ('pla', 'plaf') and o.data.materials and o.data.materials[0] == m][:1]:
            e = m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; base = e.default_value
            for t, a in cles: e.default_value = base if a else 0; e.keyframe_insert('default_value', frame=im(t))
            DM._marche(m.node_tree)
    DM._marche(bpy.context.scene.world.node_tree); i = P['bascule']
    for t, a in cles: i.rotation_euler.x = math.radians(12 if a else -12); i.keyframe_insert('rotation_euler', index=0, frame=im(t))
    DM._marche(i)


def haut(P, fps, cles):
    e = P['haut_axe']
    for t, a in cles: e.rotation_euler.z = -math.radians(a); e.keyframe_insert('rotation_euler', index=2, frame=int(round(t * fps)) + 1)


def poignee(P, fps, plages, coups=4.2):
    """La poignée s'abaisse et remonte, plusieurs fois par seconde, pendant chaque plage (t0, t1)."""
    e = P['poignee']; e.rotation_euler.y = 0; e.keyframe_insert('rotation_euler', index=1, frame=1)
    for a, b in plages:
        for i in range(int(a * fps), int(b * fps) + 1): e.rotation_euler.y = -math.radians(30) * max(0, math.sin((i / fps - a) * coups * math.pi)); e.keyframe_insert('rotation_euler', index=1, frame=i + 1)


def lumiere(sc): FAC.lumiere(sc, 'soir')


if __name__ == '__main__':   # contrôle : python decor_entree_vitree.py sortie_dir pct [vues]
    import sys
    from mathutils import Vector
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; P = entree(sc); lumiere(sc); pluie(P, 24, 1); lumieres(P, 24, [(0, True), (.5, False)]); haut(P, 24, [(0, 6), (.5, 34)])
    V = [('large', (.55, -.75, 1.5), (.62, 3.6, 1.42), 24, 1), ('porte', (.10, 1.3, 1.5), (0, 3.6, 1.4), 24, 1), ('patere', (.75, 1.7, 1.6), (-1.1, 2.45, 1.5), 24, 1), ('dehors', (0, 3.68, 1.5), (0, 6.5, 1.4), 22, 1), ('esc', (1.40, 2.0, 1.3), (1.45, 5.6, 2.4), 22, 13), ('noir', (.55, -.75, 1.5), (.62, 3.6, 1.42), 24, 13), ('doudou', (1.15, 2.6, .75), (1.27, 3.57, .52), 30, 1), ('inter', (.80, 2.9, 1.3), (.80, 3.6, 1.2), 26, 1), ('noir_p', (.10, 1.3, 1.5), (0, 3.6, 1.4), 24, 13)]
    S = [cylindre('perso', P['dehors'], .24, .17, 1.72, uni('#c87a3a', .7), 24, .05), cylindre('perso', (.45, 1.9, 0), .24, .17, 1.72, uni('#2f9e4a', .7), 24, .05)]
    r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = 720, 1280; r.resolution_percentage = int(sys.argv[2]); c = sc.cycles; c.samples = 8; c.use_denoising = True; c.max_bounces = 4; c.diffuse_bounces = 2; r.image_settings.file_format = 'JPEG'
    for n, p, v, l, f in V:
        if len(sys.argv) > 3 and n not in sys.argv[3].split(','): continue
        ca = bpy.data.objects.new(n, bpy.data.cameras.new(n)); sc.collection.objects.link(ca); ca.location = p; ca.rotation_euler = (Vector(v) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); ca.data.lens = l; ca.data.sensor_fit = 'HORIZONTAL'; ca.data.sensor_width = 24; ca.data.clip_start = .01; sc.camera = ca; sc.frame_set(f)
        S[1].hide_render = n not in ('large', 'noir'); r.filepath = f'{out}/{n}.jpg'; bpy.ops.render.render(write_still=True)
