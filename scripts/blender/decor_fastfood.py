"""Petit fast-food rouge et jaune (28/12), Shorts ET longues :

    import decor_fastfood as FF
    P = FF.resto(sc)
    FF.tirer(P, 24, t0, t1)      # la grande barquette de frites part à gauche, à droite, à gauche… (dispute)
    FF.lumiere(sc)
On filme vers +Y. 'g', 'd' : assis derrière la table (la table cache les jambes) ; P['frites'] : la barquette ; P['table'] : milieu du plateau.
"""
import math, os

import bpy
import numpy as np
from PIL import Image, ImageDraw

import decor_fac as FAC
import matieres_peintes as MP
import nature_toi as NT
from decor_boulangerie import _panneau
from decor_hall_gare import _font, image
from decor_maison_campagne import boite, cylindre, tuyau, uni
from decor_salon_noel import boule

TMP = '/tmp/decor_fastfood'; R90 = math.pi / 2; X, Y, H = 2.6, 4.2, 3.0


def burger(x, y, z, k=1.0):
    pa, st, vi, fr, to = uni('#e09a45', .6), uni('#6abf4a', .7), uni('#6a3420', .8), uni('#ffc21e', .5), uni('#e8402e', .5)
    cylindre('bu_b', (x, y, z), .072 * k, .078 * k, .030 * k, pa, 28, .008); cylindre('bu_v', (x, y, z + .030 * k), .080 * k, .080 * k, .024 * k, vi, 28, .008); boite('bu_f', (x - .072 * k, y - .072 * k, z + .053 * k), (x + .072 * k, y + .072 * k, z + .060 * k), fr, .003); cylindre('bu_t', (x, y, z + .060 * k), .070 * k, .070 * k, .014 * k, to, 28, .004)
    [boule('bu_s', (x + .066 * k * math.cos(a), y + .066 * k * math.sin(a), z + .080 * k), .028 * k, st, (1, 1, .45), 10) for a in np.arange(0, 6.28, .55)]; boule('bu_h', (x, y, z + .082 * k), .080 * k, pa, (1, 1, .72), 26); r = np.random.default_rng(3)
    for _ in range(16): a, q = r.uniform(0, 6.28), r.uniform(0, .052) * k; boule('bu_g', (x + q * math.cos(a), y + q * math.sin(a), z + .082 * k + .0576 * k * (1 - (q / .080 / k) ** 2) ** .5), .0055 * k, uni('#fff4d8', .6), (1, .7, .6), 8)


def frites(x, y, z, k=1.0, n=26):
    """Grande barquette rouge ; tout est accroché à l'objet rendu."""
    e = NT.lier(bpy.data.objects.new('frites', None)); ro, ja, bl = uni('#e8303a', .4), uni('#ffc93a', .6), uni('#ffffff', .5); V = [(-.075, -.035, 0), (.075, -.035, 0), (.075, .035, 0), (-.075, .035, 0), (-.115, -.055, .15), (.115, -.055, .15), (.115, .055, .19), (-.115, .055, .19)]
    me = bpy.data.meshes.new('barq'); me.from_pydata(V, [], [(0, 3, 2, 1), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); me.materials.append(ro); L = [NT.lier(bpy.data.objects.new('barq', me)), cylindre('barq_l', (0, -.049, .080), .040, .040, .006, bl, 28, .001, (0, -.13, .02)), boule('barq_c', (0, -.056, .081), .020, ja, (1, .4, 1), 12)]; r = np.random.default_rng(5)
    for i in range(n): a, b, h = r.uniform(-.085, .085), r.uniform(-.030, .034), r.uniform(.19, .29); L.append(tuyau('fri', [(a * .7, b, .06), (a * 1.25 + r.uniform(-.01, .01), b, h)], .0095, ja, 4))
    for o in L: o.parent = e
    e.location = (x, y, z); e.scale = (k,) * 3; return e


def _gobelet(x, y, z, c): cylindre('gob', (x, y, z), .036, .048, .13, uni(c, .4), 26, .003); cylindre('gob_c', (x, y, z + .13), .052, .050, .012, uni('#ffffff', .3), 26, .003); cylindre('gob_b', (x, y, z + .05), .0418, .0445, .032, uni('#ffffff', .4), 26, 0); tuyau('gob_p', [(x, y, z + .13), (x + .01, y, z + .21), (x + .05, y, z + .235)], .006, uni('#ff5a78', .4))


def _menu(i, titre, prix, coul):
    os.makedirs(TMP, exist_ok=True); im = Image.new('RGB', (600, 440), coul); d = ImageDraw.Draw(im); d.rounded_rectangle([20, 20, 580, 420], 36, outline='#ffffff', width=8); d.text((300, 90), titre, font=_font(84 if len(titre) < 8 else 68), fill='#ffffff', anchor='mm'); d.text((420, 330), prix, font=_font(110), fill='#ffe27a', anchor='mm', stroke_width=6, stroke_fill='#2b2470')
    if i % 3 == 0: d.pieslice([70, 170, 290, 390], 180, 360, fill='#e09a45'); d.rectangle([64, 284, 296, 306], fill='#6abf4a'); d.rectangle([70, 306, 290, 332], fill='#6a3420'); d.rounded_rectangle([70, 334, 290, 376], 18, fill='#e09a45')
    elif i % 3 == 1: [d.line([110 + 26 * k, 290, 90 + 34 * k, 165 + 14 * (k % 2)], fill='#ffc93a', width=18) for k in range(6)]; d.polygon([(90, 250), (290, 250), (260, 390), (120, 390)], fill='#ffffff')
    else: d.polygon([(110, 200), (260, 200), (240, 390), (130, 390)], fill='#ffffff'); d.rectangle([116, 250, 254, 310], fill='#e8303a'); d.line([190, 200, 210, 140], fill='#ffe27a', width=12)
    p = f'{TMP}/menu{i}.png'; im.save(p); return p


def resto(sc):
    os.makedirs(TMP, exist_ok=True); ro, ja, bl, fo, inox = uni('#e8404a', .4), uni('#ffc62e', .4), uni('#fff8ea', .4), uni('#2b3a6a', .4, .3), uni('#cfd6e0', .22, .85); mur = MP.matiere('crepi', '#ffd98a', .8, varie=.08)
    boite('sol', (-X, -4.5, -.1), (X, Y, 0), MP.matiere('damier', None, .9, varie=.05), 0); boite('plaf', (-X, -4.5, H), (X, Y, H + .1), uni('#fff0d0', .9, 0, .2), 0); boite('mur_f', (-X, Y, 0), (X, Y + .2, H), mur, 0); [boite('mur_c', (min(s * X, s * (X + .1)), -4.5, 0), (max(s * X, s * (X + .1)), Y, H), mur, 0) for s in (-1, 1)]
    [boite('car', (-X + .02 + .26 * i, Y - .02, .02 + .26 * j), (-X + .26 + .26 * i, Y, .26 + .26 * j), ro if (i + j) % 2 else bl, .006) for i in range(20) for j in range(4)]; boite('cim', (-X, Y - .05, 1.06), (X, Y, 1.13), ja, .012); [boite('sou', (min(s * X, s * (X - .04)), -4.5, 0), (max(s * X, s * (X - .04)), Y, 1.05), ro, .004) for s in (-1, 1)]
    # comptoir au fond à droite, caisse, menus lumineux
    boite('com', (.25, 3.15, 0), (X, 3.75, 1.0), ro, .03); boite('com_h', (.18, 3.08, 1.0), (X, 3.8, 1.06), bl, .02); [boite('com_b', (.42 + .55 * i, 3.12, .14), (.82 + .55 * i, 3.16, .86), ja, .02) for i in range(4)]; boite('cai', (.5, 3.3, 1.06), (.86, 3.55, 1.20), fo, .02); boite('cai_e', (.52, 3.36, 1.20), (.84, 3.40, 1.44), uni('#8fd0ff', .3, 0, .8), .012); [_gobelet(1.25 + .14 * i, 3.45, 1.06, c) for i, c in enumerate(('#e8303a', '#3f8cff', '#ffc62e'))]
    for i, (t, p, c) in enumerate((('BURGER', '6 €', '#e8404a'), ('FRITES', '3 €', '#ff8a2a'), ('BOISSON', '2 €', '#3f7ae0'))): x = .55 + .76 * i; boite('me_c', (x - .36, Y - .10, 2.00), (x + .36, Y - .03, 2.56), fo, .015); image(f'me{i}', _menu(i, t, p, c), .66, .50, (x, Y - .11, 2.28), (R90, 0, 0), emit=.7)
    # néon burger à gauche, fenêtre sur la neige
    import decor_cuisine as DC
    boite('fen_v', (-2.2, Y - .03, 1.35), (-.55, Y - .015, 2.55), uni('#5a78c8', .3, 0, .55), 0); [boite('fen_m', (a, Y - .09, b), (c, Y, e), bl, .012) for a, b, c, e in ((-2.28, 1.28, -2.18, 2.62), (-.58, 1.28, -.48, 2.62), (-2.28, 2.53, -.48, 2.63), (-2.32, 1.24, -.44, 1.36), (-1.42, 1.35, -1.36, 2.55))]
    r = np.random.default_rng(1); [boule('fl', (r.uniform(-2.15, -.6), Y - .035, r.uniform(1.4, 2.5)), r.uniform(.010, .022), uni('#ffffff', .8, 0, .7), (1, .3, 1), 10) for _ in range(46)]; [boule('fng', (-2.1 + .15 * i, Y - .04, 1.37), .09 + .03 * math.sin(i * 1.7), uni('#ffffff', .8, 0, .3), (1, .3, .7), 14) for i in range(11)]
    n1, n2 = uni('#ff5a8a', .3, 0, 5), uni('#ffd24a', .3, 0, 5); cx, cz = -1.38, 1.98; tuyau('ne1', [(cx + .34 * math.cos(a), Y - .13, cz + .05 + .26 * math.sin(a)) for a in np.linspace(0, math.pi, 26)] + [(cx + .34, Y - .13, cz + .05), (cx - .34, Y - .13, cz + .05)][1:], .018, n2, 10); tuyau('ne2', [(cx - .37 + .037 * i, Y - .13, cz - .03 + .025 * math.sin(i * 1.6)) for i in range(21)], .016, uni('#7af08a', .3, 0, 4), 8); tuyau('ne3', [(cx - .34, Y - .13, cz - .12), (cx + .34, Y - .13, cz - .12)], .022, n1, 10); tuyau('ne4', [(cx - .34, Y - .13, cz - .20), (cx + .34, Y - .13, cz - .20), (cx + .28, Y - .13, cz - .28), (cx - .28, Y - .13, cz - .28), (cx - .34, Y - .13, cz - .20)], .016, n2, 8)
    # banquette derrière la table, table avec panneau plein, plateaux
    boite('ban', (-1.75, 1.62, 0), (1.75, 1.90, 1.12), ro, .06, seg=3); [boite('ban_c', (-1.66 + .56 * i, 1.585, .52), (-1.14 + .56 * i, 1.66, 1.05), uni('#ff6a6a', .5), .035, seg=3) for i in range(6)]; boite('ban_h', (-1.78, 1.60, 1.10), (1.78, 1.92, 1.17), ja, .02)
    boite('ta', (-1.5, .35, .72), (1.5, 1.0, .765), uni('#f4dfc0', .45), .018); boite('ta_b', (-1.506, .344, .705), (1.506, 1.006, .735), ja, .012); boite('ta_p', (-1.36, .43, .05), (1.36, .47, .71), uni('#3f8cd8', .5), .015); [boite('ta_r', (-1.30 + .33 * i, .424, .12), (-1.12 + .33 * i, .432, .64), uni('#5aa8ec', .5), .02) for i in range(8)]
    z = .766
    for x, c in ((-.92, '#3f8cff'), (.92, '#2fa39a')): boite('pla', (x - .24, .44, z), (x + .24, .76, z + .014), uni(c, .5), .008); burger(x + (.05 if x < 0 else -.05), .60, z + .014, 1.05); _gobelet(x + (-.15 if x < 0 else .15), .62, z + .014, '#e8303a')
    fr = frites(0, .62, z, 1.35)
    for i, (x, y) in enumerate(((-1.3, 2.4), (.0, 2.2), (1.3, 2.4))): tuyau('su_f', [(x, y, H), (x, y, 2.62)], .009, fo); cylindre('su', (x, y, 2.40), .20, .06, .22, (ro, ja, uni('#2fa39a', .4))[i], 28, .008); boule('su_a', (x, y, 2.42), .07, uni('#fff0c0', .3, 0, 6), seg=14)
    FAC._lampe('ff_h', 58, 2.8, (1, .90, .74), (0, 1.2, 2.9)); FAC._lampe('ff_d', 44, 2.6, (1, .94, .86), (-.5, -2.4, 2.5), (58, 0, -8)); FAC._lampe('ff_n', 14, .6, (1, .5, .6), (cx, Y - .5, cz), (-90, 0, 0)); FAC._lampe('ff_c', 22, 1.4, (1, .86, .62), (1.5, 2.9, 2.8), (20, 0, 0))
    return {'g': (-.62, 1.24, -.26), 'd': (.62, 1.24, -.26), 'frites': fr, 'table': (0, .62, z)}


def tirer(P, fps, t0, t1, ampl=.16, freq=1.7):
    e = P['frites']; x0 = e.location.x; e.keyframe_insert('location', index=0, frame=int(t0 * fps))
    for i in range(int(t0 * fps), int(t1 * fps) + 1): u = i / fps - t0; e.location.x = x0 + ampl * math.sin(2 * math.pi * freq * u) * min(1, u / .15); e.rotation_euler.y = .16 * math.sin(2 * math.pi * freq * u + .6); e.keyframe_insert('location', index=0, frame=i + 1); e.keyframe_insert('rotation_euler', index=1, frame=i + 1)


def lumiere(sc): FAC.lumiere(sc)


if __name__ == '__main__':   # contrôle : python decor_fastfood.py sortie_dir pct
    from plans_toi import controle
    import sys
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; P = resto(sc); lumiere(sc); [cylindre('perso', P[k], .24, .17, 1.72, uni(c, .7), 24, .05) for k, c in (('g', '#2f9e4a'), ('d', '#7a3fb8'))]
    controle(sc, sys.argv[1], int(sys.argv[2]), [('large', (0, -2.1, 1.5), (0, 2.0, 1.25), 24), ('table', (0, -.35, 1.25), (0, .9, .92), 28), ('fond', (.2, .2, 1.6), (.2, 4.2, 1.75), 20)])
