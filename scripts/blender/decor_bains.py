"""La salle de bains au miroir et la chambre à 4 h 30, façon TOI (29/12), Shorts ET longues :

    import decor_bains as BA
    P = BA.bains(sc)          # P['reflet'] : la place de celui qu'on voit DANS le miroir ; P['devant'] : devant le lavabo (de dos) ; P['tablette'] : (x, y, z) du plateau, pour poser une feuille
    P2 = BA.chevet(sc, '4:30')   # à x = 20 : lit vu du pied, table de nuit, réveil rouge ; P2['lit'] : le dormeur assis dans le lit ; P2['reveil'] : centre du réveil
    BA.lumiere(sc)
On filme vers +Y. Le miroir est une vraie ouverture vers une pièce « reflétée » : on y met qui on veut, un autre corps que celui qui se regarde.
"""
import math, os

import bpy
import numpy as np
from PIL import Image, ImageDraw

import matieres_peintes as MP
import nature_toi as NT
from decor_banc import decalque
from decor_fac import _lampe, lumiere as _lum
from decor_hall_gare import _font, image
from decor_maison_campagne import boite, cylindre, pot, tuyau, uni
from decor_salon_noel import boule

R90 = math.pi / 2; TMP = '/tmp/decor_bains'; X0 = 20.0


def _carrelage(x0, x1, z0, z1, y, a='#7fd0c8', b='#8fdcd2', c='#ffffff', pas=.20, joint='#e8fbf6'):
    """Carreaux bombés en relief léger, deux tons, sur un fond de joint."""
    boite('car_j', (x0, y, z0), (x1, y + .08, z1), uni(joint, .8), 0); M = [uni(a, .25), uni(b, .25), uni(c, .25)]; r = np.random.default_rng(4)
    for i, x in enumerate(np.arange(x0, x1 - .01, pas)):
        for k, z in enumerate(np.arange(z0, z1 - .01, pas)): boite('car', (x + .006, y - .010, z + .006), (min(x + pas, x1) - .006, y + .01, min(z + pas, z1) - .006), M[2 if r.random() < .10 else (i + k) % 2], .006)


def bains(sc):
    cr, bo, or_ = uni('#fff8ec', .4), MP.matiere('planches', '#c8803f', .45, (0, 90, 0)), uni('#ffc62e', .22, .8, .05); bl = uni('#ffffff', .15); X, Y, H = 1.7, 1.60, 2.7; A, B, Z0, Z1 = -.64, .64, 1.02, 2.12
    boite('sol', (-X, -3, -.1), (X, 6, 0), uni('#f0e0d0', .5), 0); [boite('plaf', (-X, -3, H), (X, 6, H + .1), uni('#fff4e4', .9, 0, .06), 0)]
    _carrelage(-X, A - .02, 0, H, Y); _carrelage(B + .02, X, 0, H, Y); _carrelage(A - .02, B + .02, 0, Z0 - .02, Y); _carrelage(A - .02, B + .02, Z1 + .02, H, Y)
    [boite('mu_c', (min(s * X, s * (X + .1)), -3, 0), (max(s * X, s * (X + .1)), Y, H), uni('#8fdcd2', .5), 0) for s in (-1, 1)]
    # cadre du miroir, rampe d'ampoules, reflets blancs sur la glace
    [boite('mi_c', p, q, bo, .018) for p, q in (((A - .07, Y - .05, Z0 - .07), (A, Y + .06, Z1 + .07)), ((B, Y - .05, Z0 - .07), (B + .07, Y + .06, Z1 + .07)), ((A, Y - .05, Z1), (B, Y + .06, Z1 + .07)), ((A, Y - .05, Z0 - .07), (B, Y + .06, Z0)))]
    boite('ra', (-.55, Y - .05, 2.28), (.55, Y - .01, 2.38), or_, .012); [boule('ra_a', (x, Y - .10, 2.33), .055, uni('#fff2c8', .3, 0, 3.2), seg=16) for x in (-.44, -.22, 0, .22, .44)]
    im = Image.new('RGBA', (640, 550), (255, 255, 255, 0)); d = ImageDraw.Draw(im); [d.polygon([(a, 0), (a + l, 0), (a + l - 250, 550), (a - 250, 550)], fill=(255, 255, 255, 46)) for a, l in ((250, 70), (350, 26), (760, 90))]; decalque('mi_r', im, B - A, Z1 - Z0, (0, Y + .05, (Z0 + Z1) / 2), (R90, 0, 0))
    # lavabo, plan en bois, robinet, brosses à dents, savon
    boite('pl', (-.95, Y - .52, .78), (.95, Y, .84), bo, .014); boite('me', (-.90, Y - .47, .10), (.90, Y, .78), uni('#fff3dc', .5), .02); [boite('me_p', (x + .03, Y - .49, .16), (x + .42, Y - .465, .72), uni('#ffe2b8', .5), .014) for x in (-.90, -.45, 0, .45)]; [boule('me_b', (x, Y - .505, .62), .018, or_, seg=12) for x in (-.50, -.40, .40, .50)]
    cylindre('la', (-.22, Y - .27, .84), .20, .25, .09, bl, 48, .012); cylindre('la_i', (-.22, Y - .27, .925), .22, .22, .006, uni('#d8eef4', .2), 48, .001); tuyau('ro', [(-.22, Y - .06, .84), (-.22, Y - .06, 1.02), (-.22, Y - .09, 1.05), (-.22, Y - .18, 1.05), (-.22, Y - .20, 1.01)], .016, uni('#c8d4e4', .15, .9), 14)
    cylindre('ve', (.62, Y - .14, .84), .040, .046, .11, uni('#ffd23a', .35), 28, .004)
    for i, (c, a) in enumerate((('#e8303a', -14), ('#2f8fe0', 10), ('#4ab05a', 2))): q = math.radians(a); tuyau('br', [(.62 + .02 * (i - 1), Y - .14, .87), (.62 + .02 * (i - 1) + .20 * math.sin(q), Y - .14, .87 + .20 * math.cos(q))], .007, uni(c, .35), 8); boite('br_p', (.61 + .02 * (i - 1) + .20 * math.sin(q), Y - .16, 1.04), (.635 + .02 * (i - 1) + .20 * math.sin(q), Y - .135, 1.075), bl, .003)
    pot('ba_pl', (-.78, Y - .16, .84), .07, .13, ('#58ae50', '#3f8f2c', '#8fd06a'), 5, '#ff8a5a'); boite('sa', (.40, Y - .20, .845), (.50, Y - .13, .875), uni('#ffb0c8', .4), .012)
    # la pièce reflétée : mur crème, rideau de douche à pois, serviette, porte
    boite('re_f', (-X, 4.6, 0), (X, 4.7, H), uni('#ffd9b0', .8), 0); [boite('re_c', (min(s * X, s * (X + .1)), Y + .1, 0), (max(s * X, s * (X + .1)), 4.7, H), uni('#ffcf9e', .8), 0) for s in (-1, 1)]
    m = uni('#ff8a7a', .7); mp = uni('#fff3e0', .7); n = 11
    for i in range(n): cylindre('ri', (-1.55 + .11 * i, 4.2 - .02 * (i % 2), .25), .062, .062, 1.95, m, 20)
    r = np.random.default_rng(3); [cylindre('ri_p', (-1.50 + 1.05 * r.random(), 4.125 - .0015 * k, .4 + 1.7 * r.random()), .035, .035, .012, mp, 20, 0, (0, -1, 0)) for k in range(26)]; tuyau('ri_t', [(-X, 4.2, 2.22), (-.3, 4.2, 2.22)], .014, uni('#c8d4e4', .2, .8), 10)
    boite('re_po', (.35, 4.55, 0), (1.15, 4.6, 2.05), uni('#5a8ad8', .5), .012); [boite('re_pc', p, q, cr, .012) for p, q in (((.25, 4.52, 0), (.35, 4.6, 2.15)), ((1.15, 4.52, 0), (1.25, 4.6, 2.15)), ((.25, 4.52, 2.05), (1.25, 4.6, 2.15)))]; boule('re_b', (.45, 4.50, 1.02), .04, or_)
    boite('se', (.52, 4.50, 1.15), (.98, 4.545, 1.75), uni('#ffd23a', .9), .015); [boite('se_r', (.515, 4.495, z), (.985, 4.55, z + .05), uni('#ffffff', .9), .008) for z in (1.22, 1.32)]
    _lampe('ba_h', 34, 1.4, (1, .92, .80), (0, .4, H - .05)); _lampe('ba_f', 46, 2.2, (1, .95, .90), (-.3, -1.9, 2.0), (70, 0, -8)); _lampe('ba_r', 40, 1.3, (1, .92, .80), (0, 2.6, H - .05)); _lampe('ba_v', 30, 1.0, (1, .95, .88), (0, Y + .16, 2.45), (52, 0, 0))
    return {'reflet': (.02, 2.05, 0), 'devant': (-.34, .72, 0), 'tablette': (.22, Y - .30, .842)}


def chevet(sc, heure='4:30', x=X0):
    """La chambre des parents, la nuit : lit vu du pied, réveil à chiffres rouges."""
    os.makedirs(TMP, exist_ok=True); mu, bo = MP.matiere('crepi', '#5a68b8', .85, varie=.08), MP.matiere('planches', '#a86a3a', .5, (0, 90, 0)); H = 2.6
    boite('sol', (x - 2.2, -3, -.1), (x + 2.2, 2.8, 0), MP.matiere('planches', '#a8784a', .7), 0); boite('mur', (x - 2.2, 2.6, 0), (x + 2.2, 2.7, H), mu, 0); [boite('mur', (x + min(s * 2.2, s * 2.3), -3, 0), (x + max(s * 2.2, s * 2.3), 2.7, H), mu, 0) for s in (-1, 1)]; boite('plaf', (x - 2.2, -3, H), (x + 2.2, 2.7, H + .1), uni('#7a84c8', .9), 0)
    boite('li_t', (x - 1.02, 2.46, .1), (x + .42, 2.58, 1.22), bo, .05); boite('li_m', (x - .98, .2, .18), (x + .38, 2.46, .50), uni('#f4f0ff', .9), .06); [boite('li_o', (x + a, 2.02, .48), (x + a + .56, 2.42, .68), uni('#ffffff', .95), .09, ('X', 22), seg=5) for a in (-.93, -.24)]
    g = np.linspace(0, 1, 34); V = [(x - 1.05 + 1.50 * u, .16 + 1.74 * v, .58 + .045 * math.sin(u * 9 + v * 5) * math.sin(v * 7) + .05 * math.sin(u * math.pi) - (.34 * max(0, (abs(u - .5) - .44) / .06))) for v in g for u in g]; me = bpy.data.meshes.new('cou'); me.from_pydata(V, [], [(j * 34 + i, j * 34 + i + 1, (j + 1) * 34 + i + 1, (j + 1) * 34 + i) for j in range(33) for i in range(33)]); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); [me.materials.append(uni(c, .95)) for c in ('#e8703a', '#ffb060')]; me.polygons.foreach_set('material_index', [int((k % 33) // 4 % 2) for k in range(len(me.polygons))]); o = NT.lier(bpy.data.objects.new('cou', me)); z = o.modifiers.new('e', 'SOLIDIFY'); z.thickness = .05
    boite('tn', (x + .58, 2.02, 0), (x + 1.16, 2.52, .60), bo, .02); [boite('tn_t', (x + .62, 2.00, a), (x + 1.12, 2.03, a + .22), uni('#c88a50', .5), .012) for a in (.08, .34)]; [boule('tn_b', (x + .87, 1.985, a), .02, uni('#ffc62e', .25, .7), seg=12) for a in (.19, .45)]
    # réveil : boîtier rond, chiffres rouges lumineux, deux cloches
    im = Image.new('RGB', (900, 380), '#1c1030'); d = ImageDraw.Draw(im); d.text((450, 186), heure, font=_font(300), fill='#ff2a3a', anchor='mm'); p = f'{TMP}/rev_{heure.replace(":", "h")}.png'; im.save(p); c = (x + .86, 2.20, .60); L = [boite('rev', (c[0] - .20, c[1] - .07, .612), (c[0] + .20, c[1] + .09, .82), uni('#ffd23a', .35), .045, seg=5), image('rev_e', p, .335, .1415, (c[0], c[1] - .072, .715), (R90, 0, 0), emit=1.6)] + [cylindre('rev_c', (c[0] + s * .10, c[1] + .01, .82), .055, .02, .045, uni('#e8303a', .3), 28, .008) for s in (-1, 1)] + [cylindre('rev_p', (c[0] + s * .13, c[1], .60), .018, .022, .02, uni('#2b2470', .4), 12) for s in (-1, 1)]
    e = NT.lier(bpy.data.objects.new('reveil', None)); e.location = (c[0], c[1], .60); bpy.context.view_layer.update()
    for q in L: q.parent = e; q.matrix_parent_inverse = e.matrix_world.inverted()
    cylindre('ve_n', (x + 1.08, 2.14, .60), .032, .038, .11, uni('#bfe4ff', .1), 24, .003); im = Image.new('RGB', (600, 460), '#ff9a6a'); d = ImageDraw.Draw(im)
    a0, b0, z0, z1 = x - 1.95, x - 1.2, 1.15, 2.15; q = Image.new('RGB', (600, 800), '#26347a'); d = ImageDraw.Draw(q); [d.ellipse([u, v, u + 5, v + 5], fill='#fff6d8') for u, v in np.random.default_rng(2).integers(0, 600, (40, 2))]; d.ellipse([330, 150, 480, 300], fill='#fff0c0'); d.polygon([(0, 800), (0, 620), (200, 540), (400, 630), (600, 560), (600, 800)], fill='#1c2456'); q.save(f'{TMP}/lune.png'); image('fe', f'{TMP}/lune.png', b0 - a0, z1 - z0, ((a0 + b0) / 2, 2.59, (z0 + z1) / 2), (R90, 0, 0), emit=.8); cr = uni('#d8d4f0', .6); [boite('fe_c', s, t, cr, .01) for s, t in (((a0 - .05, 2.55, z0 - .05), (a0, 2.6, z1 + .05)), ((b0, 2.55, z0 - .05), (b0 + .05, 2.6, z1 + .05)), ((a0, 2.55, z1), (b0, 2.6, z1 + .05)), ((a0, 2.55, z0 - .05), (b0, 2.6, z0)))]
    _lampe('ch_l', 26, 1.6, (.62, .70, 1), (x - 1.3, .2, 2.3), (40, 0, -30)); _lampe('ch_f', 20, 2.0, (.72, .76, 1), (x + .2, -1.8, 1.9), (68, 0, 4)); _lampe('ch_r', 5, .25, (1, .22, .22), (x + .72, 1.85, .80), (78, 0, 40))
    return {'lit': (x - .28, 1.66, -.30), 'reveil': (c[0], c[1], .71), 'axe': e}


def sonne(P, fps, t0, t1):
    """Le réveil tremble entre t0 et t1."""
    e = P['axe']; x, y, z = e.location
    for k in range(int((t1 - t0) * fps) + 1): e.location.x = x + (.010 if k % 2 else -.010); e.rotation_euler.y = math.radians(3 if k % 2 else -3); [e.keyframe_insert(c, frame=int(t0 * fps) + 1 + k) for c in ('location', 'rotation_euler')]
    e.location.x = x; e.rotation_euler.y = 0; [e.keyframe_insert(c, frame=int(t1 * fps) + 2) for c in ('location', 'rotation_euler')]


def liste(pos, rot=0.0, larg=.24, lignes=(('Loyer', '620 €'), ('Chauffage', '140 €'), ('SON VOYAGE', '400 €')), entoure=2):
    """Sa liste, écrite à la main sur une feuille d'écolier ; une ligne entourée en rouge. Posée à plat."""
    os.makedirs(TMP, exist_ok=True); W, H = 840, 900; im = Image.new('RGB', (W, H), '#fffdf2'); d = ImageDraw.Draw(im); [d.line([0, 150 + 90 * i, W, 150 + 90 * i], fill='#c4d4f4', width=5) for i in range(9)]; d.line([96, 0, 96, H], fill='#ff9aa8', width=6)
    for i, (a, b) in enumerate(lignes):
        y = 170 + 260 * i; n = 104
        while d.textlength(a, font=_font(n)) + d.textlength(b, font=_font(n)) > W - 210: n -= 4
        d.text((130, y), a, font=_font(n), fill='#2b2470', anchor='lm'); d.text((W - 50, y), b, font=_font(n), fill='#2b2470', anchor='rm')
        if i == entoure: [d.arc([104 - q, y - 92 - q, W - 22 + q, y + 92 + q], 12 * q, 348 + 7 * q, fill='#e8102a', width=13) for q in (0, 9)]
    p = f'{TMP}/liste.png'; im.save(p); x, y, z = pos; return [image('liste', p, larg, larg * H / W, (x, y, z), (0, 0, rot), emit=.08)]


def lumiere(sc): _lum(sc, 'jour'); sc.world.node_tree.nodes['Background'].inputs[1].default_value = .30


if __name__ == '__main__':   # contrôle : python decor_bains.py sortie_dir pct
    import sys
    from plans_toi import controle
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; P = bains(sc); C = chevet(sc); lumiere(sc); [cylindre('perso', (q[0], q[1], q[2]), .24, .17, 1.72, uni(c, .7), 24, .05) for q, c in ((P['reflet'], '#3f6fb8'), (C['lit'], '#3f6fb8'))]
    controle(sc, sys.argv[1], int(sys.argv[2]), [('ba1', (.0, -.75, 1.60), (0, 2, 1.5), 26), ('ba2', (.0, .35, 1.58), (0, 2, 1.52), 26), ('ch1', (X0 - .05, -.75, 1.35), (X0, 2.2, .95), 26), ('ch2', (X0 + .84, 1.30, .95), (X0 + .86, 2.2, .74), 26)])
