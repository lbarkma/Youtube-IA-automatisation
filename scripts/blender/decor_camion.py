"""Le camion de Papa, la nuit devant la maison (27/12), Shorts ET longues :

    import decor_camion as CM
    P = CM.rue(sc)                       # le camion rouge de face, cabine ouverte sur l'intérieur éclairé, rue et maisons allumées derrière
    P = CM.tableau_de_bord(sc)           # gros plan depuis le siège : compteurs, volant, dessins d'enfant et anniversaires entourés (décor à part)
    CM.boite_magique((0, 1.2, 0))        # caisse de magicien à étoiles, avec la scie : un perso placé derrière n'en sort que la tête
    CM.lumiere(sc)

On filme vers +Y. P['volant'] et P['passager'] : assis dans la cabine (on les voit à partir de la poitrine) ; P['g'], P['c'], P['d'] : debout devant le camion.
"""
import math, os

import bpy
import numpy as np
from PIL import Image, ImageDraw

import decor_fac as FAC
import matieres_peintes as MP
import nature_toi as NT
from decor_boulangerie import _panneau
from decor_garage import profil
from decor_hall_gare import _font, image
from decor_maison_campagne import boite, cylindre, tuyau, uni
from decor_salon_noel import boule

TMP = '/tmp/decor_camion'; ENCRE = '#2b2470'; R90 = math.pi / 2; YC = 1.75   # YC = plan de la calandre


def _sauver(im, p): q = f'{p}.{os.getpid()}.png'; im.save(q); os.replace(q, p); return p


def dessin(k):
    """Dessin d'enfant au feutre : 0 le camion, 1 Papa et moi, 2 un cœur, 3 la maison, 4 le gâteau avec une chaise vide."""
    os.makedirs(TMP, exist_ok=True); W, H = 480, 360; im = Image.new('RGB', (W, H), ('#fffdf4', '#fff3c8', '#ffe4ec', '#e4f4ff', '#eafbe4')[k]); d = ImageDraw.Draw(im); L = lambda p, c, w=11: d.line(p, fill=c, width=w, joint='curve')
    def bon(x, y, h, c): d.ellipse([x - h * .2, y - h, x + h * .2, y - h * .6], outline=c, width=9); L([(x, y - h * .6), (x, y - h * .2)], c); L([(x - h * .24, y - h * .42), (x + h * .24, y - h * .42)], c); L([(x - h * .18, y), (x, y - h * .2), (x + h * .18, y)], c); d.arc([x - h * .1, y - h * .86, x + h * .1, y - h * .68], 10, 170, fill=c, width=5)
    if k == 0: d.rectangle([60, 130, 290, 270], outline='#e8203a', width=12); d.rectangle([290, 180, 400, 270], outline='#e8203a', width=12); d.rectangle([312, 196, 380, 230], outline='#3f8cff', width=8); [d.ellipse([x - 32, 250, x + 32, 314], fill='#3a3450') for x in (130, 340)]; d.text((175, 200), 'PAPA', font=_font(62), fill='#3f8cff', anchor='mm')
    if k == 1: bon(170, 310, 220, '#3f7ac8'); bon(310, 310, 140, '#2f9a4a'); L([(222, 218), (276, 252)], '#e8703a', 9); d.text((240, 44), 'MON PAPA', font=_font(56), fill='#e8203a', anchor='mm')
    if k == 2: d.ellipse([120, 70, 250, 200], fill='#ff4a6e'); d.ellipse([230, 70, 360, 200], fill='#ff4a6e'); d.polygon([(130, 168), (350, 168), (240, 312)], fill='#ff4a6e'); d.text((240, 160), 'REVIENS', font=_font(50), fill='#ffffff', anchor='mm')
    if k == 3: d.rectangle([140, 170, 330, 310], outline='#e8703a', width=11); L([(120, 176), (235, 80), (350, 176)], '#e8203a'); d.rectangle([215, 230, 262, 310], outline='#8a5ad0', width=9); d.ellipse([370, 30, 450, 110], fill='#ffc21e'); L([(20, 316), (460, 316)], '#4aa050', 14)
    if k == 4: d.rectangle([60, 210, 220, 280], outline='#ff6fa0', width=11); [L([(x, 210), (x, 170)], '#3f8cff', 9) for x in (95, 140, 185)]; [d.ellipse([x - 9, 146, x + 9, 170], fill='#ffb21e') for x in (95, 140, 185)]; L([(320, 150), (320, 310)], '#8a5a34'); L([(320, 240), (400, 240), (400, 310)], '#8a5a34'); d.text((358, 110), 'PAPA ?', font=_font(50), fill='#3f7ac8', anchor='mm')
    return _sauver(im, f'{TMP}/dessin{k}.png')


def _anniversaires():
    os.makedirs(TMP, exist_ok=True); W, H = 560, 760; im = Image.new('RGB', (W, H), '#f4ecd8'); d = ImageDraw.Draw(im); d.rectangle([0, 0, W, 150], fill='#e8203a'); d.text((W / 2, 78), 'SES ANNIVERSAIRES', font=_font(56), fill='#ffffff', anchor='mm')
    for i, a in enumerate(('6 ans', '7 ans', '8 ans', '9 ans', '10 ans', '11 ans', '12 ans', '13 ans')):
        x, y = 150 + 260 * (i % 2), 230 + 142 * (i // 2); d.text((x, y), a, font=_font(60), fill=ENCRE, anchor='mm'); [d.arc([x - 112 - q, y - 54 - q, x + 112 + q, y + 54 + q], 12 * i + 20 * q, 340 + 12 * i + 20 * q, fill='#e8102a', width=9) for q in (0, 6)]
    return _sauver(im, f'{TMP}/anniv.png')


def _maison(x, y, l, h, coul, toit, g):
    r = np.random.default_rng(g); m = MP.matiere('crepi', coul, .8, varie=.10); boite('mais', (x - l / 2, y, 0), (x + l / 2, y + 2, h), m, .02); profil('mais_t', [(x - l / 2 - .2, h - .02), (x + l / 2 + .2, h - .02), (x, h + 1.15)], y - .2, y + 2.1, uni(toit, .7), .03, 2)
    for i in range(int(l / .95)):
        for z in np.arange(.9, h - .6, 1.35):
            a = x - l / 2 + .5 + .95 * i; on = r.random() < .7; boite('m_f', (a - .24, y - .03, z), (a + .24, y + .01, z + .66), uni('#ffd880' if on else '#3a4a90', .4, 0, 2.0 if on else .15), .01); [boite('m_c', p, q, uni('#fff4e0', .5), .006) for p, q in (((a - .29, y - .06, z - .05), (a + .29, y - .02, z)), ((a - .29, y - .06, z + .66), (a + .29, y - .02, z + .71)), ((a - .015, y - .05, z), (a + .015, y - .02, z + .66)))]


def camion(coul='#e8303a'):
    c, cl, n, g = uni(coul, .25, .05), uni('#fff4e4', .3), uni('#2a2440', .7), uni('#d8dcec', .22, .8); Y0 = YC
    # face : pare-chocs, calandre, phares, bandeau blanc
    boite('pc', (-1.32, Y0 - .16, .26), (1.32, Y0 + .10, .62), g, .05); boite('pc_n', (-.62, Y0 - .175, .34), (.62, Y0 - .15, .54), n, .02); boite('face', (-1.26, Y0, .50), (1.26, Y0 + .30, 1.36), c, .06); boite('cal', (-.72, Y0 - .03, .70), (.72, Y0 + .02, 1.14), n, .03); [boite('cal_b', (-.68, Y0 - .055, .75 + .075 * i), (.68, Y0 - .025, .785 + .075 * i), g, .008) for i in range(5)]; boite('ban', (-1.27, Y0 - .012, 1.20), (1.27, Y0 + .02, 1.30), cl, .008)
    for s in (-1, 1):
        cylindre('ph_c', (s * .98, Y0 - .05, .92), .185, .185, .07, g, 36, .012, (0, 1, 0)); cylindre('ph', (s * .98, Y0 - .065, .92), .150, .150, .03, uni('#ffeaa0', .2, 0, 1.5), 36, .008, (0, 1, 0)); boite('cli', (s * .98 - .12, Y0 - .03, .64), (s * .98 + .12, Y0 + .01, .70), uni('#ffa21e', .4, 0, 1.0), .012)
        boite('mont', (s * 1.16 - .10, Y0 + .02, 1.30), (s * 1.16 + .10, Y0 + .30, 2.52), c, .04); tuyau('retro_b', [(s * 1.24, Y0 + .08, 2.18), (s * 1.42, Y0 - .02, 2.16)], .018, n); boite('retro', (s * 1.46 - .09, Y0 - .06, 1.72), (s * 1.46 + .09, Y0 + .03, 2.20), c, .04)
        boite('cote', (s * 1.21 - .05, Y0 + .25, .50), (s * 1.21 + .05, Y0 + 1.6, 1.36), c, .02); boite('cote_h', (s * 1.21 - .05, Y0 + 1.1, 1.3), (s * 1.21 + .05, Y0 + 1.6, 2.55), c, .02); cylindre('roue', (s * 1.02 - .14, Y0 + .75, .44), .44, .44, .28, uni('#3a3450', .85), 40, .05, (1, 0, 0))
    boite('toit', (-1.26, Y0 + .0, 2.46), (1.26, Y0 + 1.62, 2.74), c, .07); boite('vis', (-1.16, Y0 - .16, 2.44), (1.16, Y0 + .04, 2.52), n, .03); [boule('feu_t', (x, Y0 - .02, 2.78), .055, uni('#ffb21e', .3, 0, 3), (1.3, 1, .7), 16) for x in (-.9, -.45, 0, .45, .9)]
    boite('rem', (-1.36, Y0 + 1.9, .70), (1.36, Y0 + 4.8, 3.5), uni('#fff0d8', .6), .05); boite('rem_b', (-1.37, Y0 + 1.88, 2.95), (1.37, Y0 + 1.92, 3.2), uni('#3f8cff', .5), .01)
    # intérieur : fond matelassé, sièges, rideau, planche de bord (dos), volant, dessins au fond
    it, si = uni('#f0b878', .85), uni('#c8603a', .8); boite('int_f', (-1.12, Y0 + 1.42, 1.2), (1.12, Y0 + 1.48, 2.5), it, .01); boite('int_p', (-1.12, Y0 + .2, 2.43), (1.12, Y0 + 1.45, 2.465), uni('#ffe6c0', .9, 0, .3), 0); [tuyau('int_l', [(x, Y0 + 1.415, 1.3), (x, Y0 + 1.415, 2.45)], .008, uni('#c88a4a', .8), 6) for x in np.linspace(-.9, .9, 7)]; boite('plancher', (-1.15, Y0 + .2, .9), (1.15, Y0 + 1.45, 1.0), n, 0)
    boite('bord', (-1.12, Y0 + .16, 1.28), (1.12, Y0 + .36, 1.42), n, .03)
    for x in (-.50, .50): boite('sie', (x - .31, Y0 + 1.25, 1.0), (x + .31, Y0 + 1.40, 1.98), si, .07); boite('app', (x - .17, Y0 + 1.25, 2.0), (x + .17, Y0 + 1.37, 2.20), si, .05)
    tuyau('vol', [(.50 + .21 * math.cos(a), Y0 + .44 - .10 * math.sin(a), 1.50 + .17 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 33)], .022, n, 10); tuyau('vol_b', [(.30, Y0 + .44, 1.50), (.70, Y0 + .44, 1.50)], .018, n); image('cous', dessin(2), .26, .195, (-.95, Y0 + 1.405, 2.18), (R90, .08, 0), emit=.2)
    for i, (x, z, k, a) in enumerate(((-.0, 2.24, 0, -.06), (.0, 1.94, 1, .05), (.95, 2.22, 3, -.08), (.94, 1.92, 4, .07), (-.95, 1.90, 0, .06))): image(f'des{i}', dessin(k), .28, .21, (x, Y0 + 1.402 - .002 * i, z), (R90, a, 0), emit=.2)
    boule('sapin', (.0, Y0 + .30, 2.24), .05, uni('#4aa050', .7), (1, .3, 1.4), 12); tuyau('sapin_f', [(0, Y0 + .30, 2.30), (0, Y0 + .30, 2.44)], .003, n, 6)
    FAC._lampe('cab', 22, .9, (1, .84, .58), (0, Y0 + .60, 2.40)); FAC._lampe('cab2', 20, .8, (1, .90, .74), (0, Y0 + .10, 2.38), (50, 0, 0))


def rue(sc, coul='#e8303a'):
    boite('chau', (-7, -5, -.1), (7, 14, 0), MP.matiere('crepi', '#6a6a98', .8, varie=.14), 0); [boite('trot', (a, -5, 0), (b, 14, .12), MP.matiere('dalles', '#b8a8b8', .8), .02) for a, b in ((-7, -2.35), (2.35, 7))]; [boite('ligne', (-.07, y, .001), (.07, y + .8, .006), uni('#fff4d8', .8), 0) for y in (-4.2, -2.6, -1.0)]
    for i, (x, y, l, h, c, t) in enumerate(((-3.9, 5.2, 2.9, 3.6, '#e8a070', '#c84a4a'), (3.9, 5.4, 2.9, 3.4, '#8fb8e0', '#5a5aa8'), (-6.2, 8.0, 3.0, 4.6, '#e8c878', '#a8503a'), (6.1, 8.2, 3.0, 4.4, '#d898b0', '#7a4a90'), (0, 11, 5.0, 4.6, '#a8c8a0', '#b85a4a'))): _maison(x, y, l, h, c, t, i)
    for x, y in ((-2.75, 3.4), (2.75, 3.2)): tuyau('lamp', [(x, y, 0), (x, y, 3.2), (x * .93, y, 3.42)], .04, uni('#3a3478', .5, .3), 10); boule('lamp_a', (x * .92, y, 3.36), .13, uni('#ffe49a', .3, 0, 7), (1, 1, .7), 18); FAC._lampe('lam', 46, .5, (1, .82, .52), (x * .92, y - .1, 3.2))
    [NT.buisson(f'bui{i}', (x, y, .12), .42, graine=i + 1) for i, (x, y) in enumerate(((-3.2, 4.6), (3.3, 4.7), (-4.2, 4.4)))]
    camion(coul); L = FAC._lampe
    L('ru_dev', 155, 3.2, (1, .92, .82), (-.8, -2.8, 3.2), (52, 0, -12)); L('ru_haut', 90, 4.0, (.78, .82, 1), (0, .2, 5.0)); [L('ru_ph', 7, .4, (1, .92, .66), (s * .98, YC - .2, .92), (90, 0, 0)) for s in (-1, 1)]
    return {'volant': (.50, YC + .66, .42), 'passager': (-.50, YC + .66, .42), 'g': (-.55, .75, 0), 'c': (0, .75, 0), 'd': (.55, .75, 0)}


def tableau_de_bord(sc):
    """Vu du siège : pare-brise sur la nuit, planche de bord couverte de dessins, page d'anniversaires au milieu."""
    n, g = uni('#3a3468', .6), uni('#d8dcec', .25, .7); boite('tb_nuit', (-2, 2.6, .9), (2, 2.62, 2.8), uni('#26327a', .8, 0, .55), 0); [boule('tb_e', (x, 2.58, z), .010, uni('#ffffff', .4, 0, 3), seg=8) for x, z in ((-.9, 1.9), (-.55, 2.1), (.1, 2.0), (.5, 2.15), (.85, 1.85), (-.2, 1.78))]; [boite('tb_f', (x, 2.57, 1.42), (x + .06, 2.59, 1.50), uni('#ffd880', .4, 0, 2.5), 0) for x in (-.8, -.62, -.1, .25, .6, .78)]; [boite('tb_m', (x - .3, 2.592, 1.2), (x + .3, 2.60, 1.58), uni('#1c2458', .9), .01) for x in (-.7, 0, .7)]
    boite('tb', (-1.3, 1.6, -.8), (1.3, 2.1, 1.28), n, .05); boite('tb_h', (-1.3, 1.55, 1.24), (1.3, 2.15, 1.33), uni('#4a4488', .6), .035); [boite('tb_mo', (s * 1.2 - .08, 1.9, 1.2), (s * 1.2 + .08, 2.2, 2.8), n, .03) for s in (-1, 1)]
    for x, c in ((-.98, '#ff5a6e'), (-.72, '#4fdc8a')): cylindre('tb_c', (x, 1.59, 1.06), .105, .105, .02, g, 32, .006, (0, -1, 0)); cylindre('tb_c2', (x, 1.572, 1.06), .088, .088, .012, uni('#1c1838', .4), 32, 0, (0, -1, 0)); tuyau('tb_a', [(x, 1.555, 1.06), (x + .05, 1.555, 1.11)], .007, uni(c, .4, 0, 2), 6)
    image('tb_an', _anniversaires(), .42, .57, (.0, 1.535, 1.10), (R90, -.03, 0), emit=.10)
    for i, (x, z, k, a) in enumerate(((-.42, 1.13, 1, .06), (.44, 1.15, 0, -.05), (.80, 1.08, 2, .07), (-.44, .84, 4, -.06), (.46, .85, 3, .05), (.84, .80, 1, -.08), (-.86, .78, 0, .05))): image(f'tb_d{i}', dessin(k), .36, .27, (x, 1.545 - .001 * i, z), (R90, a, 0), emit=.10); boite('tb_sc', (-.035, -.002, -.012), (.035, .002, .012), uni('#ffe9a0', .5), 0).location = (x, 1.541 - .001 * i, z + .13)
    L = FAC._lampe; L('tb_l', 24, 1.2, (1, .86, .62), (0, .6, 2.2), (42, 0, 0)); L('tb_l2', 12, 1.0, (.7, .8, 1), (0, 2.3, 2.6)); return {'anniv': (0, 1.535, 1.10), 'g': (-.43, 1.54, .98), 'd': (.60, 1.54, 1.0)}


def boite_magique(pos=(0, 1.2, 0), larg=.92, haut=1.02):
    x, y, z = pos; v, o = uni('#7a3ab8', .4), uni('#ffd23a', .3, .4); boite('bm', (x - larg / 2, y - .26, z + .10), (x + larg / 2, y - .22, z + haut), v, .015); [boite('bm_c', (x + s * larg / 2 - .02, y - .26, z + .10), (x + s * larg / 2 + .02, y + .26, z + haut), v, .012) for s in (-1, 1)]; [boite('bm_b', (x - larg / 2 - .02, y - .285, q), (x + larg / 2 + .02, y - .24, q + .05), o, .010) for q in (z + .08, z + haut - .04)]; [cylindre('bm_r', (x + s * (larg / 2 - .08), y - .2, z), .055, .055, .10, uni('#2a2440', .6), 18, .01) for s in (-1, 1)]
    for u, q, r in ((-.24, .72, .10), (.22, .50, .12), (-.12, .34, .07), (.28, .84, .06)):   # étoiles
        me = bpy.data.meshes.new('et'); a = [(math.sin(i * math.pi / 5) * r * (1 if i % 2 == 0 else .45), 0, math.cos(i * math.pi / 5) * r * (1 if i % 2 == 0 else .45)) for i in range(10)]; me.from_pydata([(0, 0, 0)] + a, [], [(0, i + 1, (i + 1) % 10 + 1) for i in range(10)]); me.materials.append(uni('#ffd23a', .4, 0, .5)); NT.lier(bpy.data.objects.new('et', me)).location = (x + u, y - .264, z + q)
    # la scie, déjà posée sur le côté
    boite('sc_m', (x + larg / 2 + .10, y - .27, z + .70), (x + larg / 2 + .26, y - .24, z + .90), uni('#e8503a', .5), .02); profil('sc_l', [(x + larg / 2 + .12, z + .72), (x + larg / 2 + .24, z + .72), (x + larg / 2 + .20, z + .10), (x + larg / 2 + .14, z + .10)], y - .262, y - .250, uni('#d0d6e8', .2, .8), 0)


def gamelle(pos=(0, 0, 0), rot=0.0, k=1.0):
    """La boîte-repas de Papa (même dessin que l'objet tenu « gamelle ») ; rend ses objets, à cacher quand un perso la prend."""
    os.makedirs(TMP, exist_ok=True); im = Image.new('RGB', (400, 220), '#fff6e0'); d = ImageDraw.Draw(im); d.text((200, 112), 'PAPA', font=_font(150), fill='#e8203a', anchor='mm'); p = _sauver(im, f'{TMP}/gamelle.png')
    L = [boite('gam', (-.16, -.09, 0), (.16, .09, .15), uni('#3f9be8', .4), .025), boite('gam_c', (-.17, -.10, .145), (.17, .10, .20), uni('#ff8a3a', .4), .02), image('gam_e', p, .20, .11, (0, -.093, .075), (R90, 0, 0), emit=.15), tuyau('gam_p', [(.08 * math.cos(a), 0, .19 + .07 * math.sin(a)) for a in np.linspace(0, math.pi, 13)], .011, uni('#2b2470', .5), 8)]
    e = bpy.data.objects.new('gam_0', None); bpy.context.scene.collection.objects.link(e); [setattr(o, 'parent', e) for o in L]; e.location = pos; e.rotation_euler.z = rot; e.scale = (k, k, k); return L


def lumiere(sc): FAC.lumiere(sc, 'soir')


if __name__ == '__main__':   # contrôle : python decor_camion.py sortie_dir pct rue|bord
    import sys
    from mathutils import Vector
    out, q = sys.argv[1], sys.argv[3]; os.makedirs(out, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
    if q == 'rue': P = rue(sc); boite_magique((-1.0, .2, 0)); lumiere(sc); V = [('large', (0, -2.2, 1.7), (0, 2, 1.6), 24), ('cabine', (.1, -.4, 2.0), (.1, 2, 1.95), 26), ('magie', (-1.0, -1.7, 1.1), (-1.0, .2, .7), 26)]
    else: P = tableau_de_bord(sc); FAC.lumiere(sc); V = [('bord', (0, .35, 1.25), (0, 1.55, 1.06), 24), ('anniv', (0, .85, 1.14), P['anniv'], 26)]
    r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = 720, 1280; r.resolution_percentage = int(sys.argv[2]); c = sc.cycles; c.samples = 8; c.use_denoising = True; c.max_bounces = 4; c.diffuse_bounces = 2; r.image_settings.file_format = 'JPEG'
    for n, p, v, l in V:
        ca = bpy.data.objects.new(n, bpy.data.cameras.new(n)); sc.collection.objects.link(ca); ca.location = p; ca.rotation_euler = (Vector(v) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); ca.data.lens = l; ca.data.sensor_fit = 'HORIZONTAL'; ca.data.sensor_width = 24; sc.camera = ca; r.filepath = f'{out}/{q}_{n}.jpg'; bpy.ops.render.render(write_still=True)
