"""Boulangerie de quartier un matin de neige, façon TOI (22/12), pour les Shorts ET les longues.

    import decor_boulangerie as BO
    P = BO.boulangerie(sc)      # P['comptoir'] : la boulangère derrière son comptoir ; P['g'], P['d'], P['dd'] : la file, devant ; P['porte'] : à l'entrée
    BO.lumiere(sc)

Comptoir vitré au fond (vers +Y), étagères de pains derrière, porte et vitrine sur la rue enneigée à droite. On filme vers +Y.
"""
import math
import os

import bpy
import numpy as np
from PIL import Image, ImageDraw

import decor_fac as FAC
import matieres_peintes as MP
import nature_toi as NT
from decor_hall_gare import _font, image
from decor_maison_campagne import boite, cylindre, pot, tuyau, uni
from decor_salon_noel import boule

TMP = '/tmp/decor_boulangerie'; ENCRE = '#2b2470'; R90 = math.pi / 2


def _panneau(L, nom, fond, encre, w, h, taille):
    os.makedirs(TMP, exist_ok=True); p = f'{TMP}/{nom}.png'; im = Image.new('RGB', (w, h), fond); d = ImageDraw.Draw(im); y = h / 2 - (len(L) - 1) / 2 * taille * 1.15
    for i, t in enumerate(L):
        n = taille
        while d.textlength(t, font=_font(n)) > w * .9: n -= 4
        d.text((w / 2, y + i * taille * 1.15), t, font=_font(n), fill=encre if isinstance(encre, str) else encre[i % len(encre)], anchor='mm')
    im.save(p); return p


def baguette(nom, pos, axe=(0, 0, 1), L=.56, r=.036, croute='#e09a45'):
    """Baguette dorée avec ses entailles claires."""
    a = np.array(axe, float); a /= np.linalg.norm(a); p = np.array(pos, float); b = tuyau(nom, [tuple(p + a * L * u) for u in np.linspace(0, 1, 9)], r, uni(croute, .7)); b2 = [boule(nom + '_b', tuple(p + a * L * u), r, uni(croute, .7), seg=14) for u in (0, 1)]
    u = np.array((0, -1, 0.)) if abs(a[1]) < .8 else np.array((0, 0, 1.)); v = np.cross(a, u)
    for k in range(4): c = p + a * L * (.2 + .2 * k) + u * r * .86; tuyau(nom + '_e', [tuple(c - a * .035 - v * .02), tuple(c + a * .035 + v * .02)], .009, uni('#ffe2a8', .8))
    return b


def croissant(nom, pos, e=1.0):
    x, y, z = pos
    for k, a in enumerate(np.linspace(-1.25, 1.25, 7)): boule(nom, (x + .075 * e * math.sin(a), y - .05 * e * math.cos(a) + .03 * e, z), e * (.036 - .0042 * abs(k - 3) * 1.6), uni('#e8a040' if k % 2 else '#f2b45a', .55), (1, 1, .85), 12)


def boulangerie(sc):
    X, Y, H = 3.4, 4.2, 3.2; mur = MP.matiere('crepi', '#ffdca0', .8, varie=.08); bo, bf = MP.matiere('planches', '#d8904a', .45, (0, 90, 0)), MP.matiere('planches', '#a8602e', .5); bl, me, dor = uni('#fff6e4', .45), uni('#2f8f86', .5), uni('#ffc62e', .25, .7); r = np.random.default_rng(7)
    boite('sol', (-X, -4, -.1), (X, Y, 0), MP.matiere('damier', None, .8, varie=.05), 0); boite('mur_f', (-X, Y, 0), (X, Y + .2, H), mur, 0); boite('plafond', (-X, -4, H), (X, Y, H + .1), MP.matiere('planches', '#ffeccc', .8, varie=.05), 0); [boite('poutre', (-X, y, H - .16), (X, y + .18, H + .01), bf, .015) for y in (.4, 2.2)]
    boite('mur_g', (-X - .1, -4, 0), (-X + .1, Y, H), mur, 0); boite('lam_g', (-X + .1, -4, 0), (-X + .13, Y, 1.1), me, .004)
    # étagères murales garnies de pains
    boite('eta_f', (-2.75, Y - .05, .9), (1.45, Y - .01, 2.86), bf, .01); [boite('eta_m', (x - .035, Y - .42, .9), (x + .035, Y, 2.9), bo, .012) for x in (-2.75, -1.35, .05, 1.45)]; [boite('eta_p', (-2.75, Y - .42, z), (1.45, Y, z + .04), bo, .01) for z in (1.28, 1.80, 2.32, 2.88)]
    for i in range(9): baguette(f'bag{i}', (-2.62 + .14 * i, Y - .30, 1.84 + .0), (.10 * math.sin(i * 2), .16, 1), .43)
    for i in range(5): x = -1.12 + .24 * i; boule('miche', (x, Y - .22, 1.92), .115, uni(('#d88a3c', '#c87830', '#e8a04e')[i % 3], .75), (1, 1, .82), 26); [tuyau('miche_e', [(x - .06, Y - .31 - .01 * a, 1.96 + .03 * a), (x + .06, Y - .31 - .01 * a, 1.98 + .03 * a)], .007, uni('#ffe6b8', .8)) for a in (0, 1)]
    for i in range(6): x = .20 + .21 * i; boite('mie', (x - .08, Y - .32, 1.84), (x + .08, Y - .12, 1.98), uni('#d88a3c', .7), .04); boule('mie_h', (x, Y - .22, 1.98), .085, uni('#e8a04e', .7), (1, 1.2, .55), 18)
    for i in range(14): x = -2.6 + .29 * i; k = i % 3; (cylindre('pot_c', (x, Y - .22, 2.36), .075, .075, .17, uni(('#e8503a', '#ffb21e', '#8a5ad0', '#5ac878')[i % 4], .3), 22, .01), cylindre('pot_ch', (x, Y - .22, 2.53), .08, .08, .03, bl, 22, .006)) if k else boite('sac_f', (x - .09, Y - .3, 2.36), (x + .09, Y - .14, 2.62), uni('#f2dcb4', .8), .03)
    for i in range(13): x = -2.6 + .31 * i; boule('br', (x, Y - .24, 1.375), .075, uni('#e09a45', .5), (1, 1, .8), 18); boule('br_t', (x, Y - .24, 1.445), .038, uni('#f2b45a', .5), seg=14)
    # comptoir : panneau vert, vitrine bombée pleine, caisse, présentoir
    y0 = 2.35; boite('cpt', (-2.7, y0, 0), (1.55, y0 + .62, .52), me, .02); [boite('cpt_p', (-2.6 + .68 * i, y0 - .025, .08), (-2.02 + .68 * i, y0, .44), uni('#5ec0b4', .5), .015) for i in range(6)]; boite('cpt_l', (-2.7, y0 - .03, .50), (1.55, y0 + .02, .54), dor, .006)
    boite('vit_int', (-2.66, y0 + .55, .54), (1.51, y0 + .6, .98), uni('#ffe8b8', .5, 0, .5), 0); boite('cpt_h', (-2.75, y0 - .02, .98), (1.6, y0 + .68, 1.04), bo, .015); [boite('vit_m', (x - .015, y0 - .01, .54), (x + .015, y0 + .02, .98), dor, .004) for x in (-2.68, -1.27, .12, 1.53)]
    for i in range(12):
        x = -2.5 + .34 * i
        if i % 4 == 0: [croissant(f'cr{i}{j}', (x + .06 * (j % 2), y0 + .16 + .16 * j, .59 + .05 * j), 1.05) for j in range(2)]
        elif i % 4 == 1: [(cylindre('tart', (x - .06 + .15 * j, y0 + .2, .545), .065, .075, .035, uni('#e8b060', .7), 22, .005), [boule('fr', (x - .06 + .15 * j + .035 * math.cos(a), y0 + .2 + .035 * math.sin(a), .60), .024, uni('#e8203a', .3), seg=10) for a in np.arange(0, 6, 1.3)]) for j in range(2)]
        elif i % 4 == 2: [(boite('ecl', (x - .05, y0 + .1 + .13 * j, .545), (x + .15, y0 + .17 + .13 * j, .60), uni('#e8a850', .6), .025), boite('ecl_g', (x - .045, y0 + .105 + .13 * j, .595), (x + .145, y0 + .165 + .13 * j, .617), uni(('#5a2f1a', '#ff8ac0')[j], .3), .01)) for j in range(2)]
        else: cylindre('gat', (x + .03, y0 + .22, .545), .10, .10, .12, uni('#fff0dc', .6), 28, .01); cylindre('gat_g', (x + .03, y0 + .22, .655), .105, .10, .03, uni('#ff8ac0', .35), 28, .008); boule('gat_c', (x + .03, y0 + .22, .71), .028, uni('#e8203a', .3), seg=12)
    boite('caisse', (.75, y0 + .16, 1.04), (1.12, y0 + .5, 1.24), uni('#2b3a6a', .4), .03); boite('caisse_e', (.80, y0 + .14, 1.22), (1.07, y0 + .18, 1.42), uni('#8fe0ff', .3, 0, .8), .01); boite('panier', (-2.45, y0 + .1, 1.04), (-1.85, y0 + .5, 1.2), uni('#b8783a', .8), .03); [baguette(f'bp{i}', (-2.36 + .11 * i, y0 + .3, 1.08), (.12 * (i - 2), -.10, 1), .50) for i in range(5)]
    # grand titre, ardoise des prix, suspensions, fanions
    image('titre', _panneau(['AU BON PAIN'], 'titre', '#2f8f86', '#fff0c0', 1500, 240, 190), 2.5, .40, (-.65, Y - .44, 3.02), (R90, 0, 0), emit=.3)
    boite('ard_c', (1.72, Y - .06, 1.62), (2.86, Y - .01, 2.90), bo, .02); image('ardoise', _panneau(['CROISSANT', '1,20 €', 'BAGUETTE', '1,10 €'], 'ardoise', '#26345e', ('#ffffff', '#ffe27a'), 900, 1000, 170), 1.02, 1.14, (2.29, Y - .07, 2.26), (R90, 0, 0), emit=.2)
    for x in (-2.3, 1.15): tuyau('su_f', [(x, y0 + .2, H), (x, y0 + .2, 2.62)], .009, uni(ENCRE, .5)); cylindre('su', (x, y0 + .2, 2.38), .20, .06, .24, uni('#ff7a4a', .4), 28, .01); boule('su_a', (x, y0 + .2, 2.40), .08, uni('#fff0c0', .3, 0, 6), seg=18)
    # côté droit : vitrine sur la rue enneigée et porte vitrée
    boite('mur_d1', (X - .1, -4, 0), (X + .1, -.2, H), mur, 0); boite('mur_d2', (X - .1, 3.3, 0), (X + .1, Y, H), mur, 0); boite('mur_d3', (X - .1, -.2, 2.6), (X + .1, 3.3, H), mur, 0); boite('mur_d4', (X - .1, 1.2, 0), (X + .1, 3.3, .7), me, .01)
    boite('rue_v', (X + .02, -.2, 0), (X + .04, 3.3, 2.6), uni('#a8d8ff', .3, 0, .95), 0); [boite('vm', a, b, bl, .012) for a, b in (((X - .13, 1.1, 0), (X + .02, 1.2, 2.6)), ((X - .13, 3.2, .7), (X + .02, 3.3, 2.6)), ((X - .13, -.2, 2.5), (X + .02, 3.3, 2.6)), ((X - .13, -.2, 0), (X + .02, -.1, 2.6)), ((X - .13, 1.2, .68), (X + .02, 3.3, .78)))]; tuyau('poignee', [(X - .16, 1.0, .9), (X - .16, 1.0, 1.3)], .018, dor); [boule('neige_v', (X - .02, 1.25 + .17 * i, .80), .09, uni('#ffffff', .9), (.3, 1.3, .8), 14) for i in range(12)]
    pot('plante', (2.75, 3.75, 0), .24, .45, ('#58ae50', '#3f8f2c', '#8fd06a'), 5, '#fbf0dc'); boite('paillas', (2.2, .1, 0), (3.2, .95, .02), uni('#c8503a', .9), .008)
    boite('tb', (-3.2, .9, .70), (-2.5, 1.6, .74), bo, .015); cylindre('tb_p', (-2.85, 1.25, 0), .05, .05, .70, uni(ENCRE, .5), 16, .005); cylindre('tasse', (-2.75, 1.2, .74), .045, .05, .09, bl, 20, .005); croissant('cr_t', (-3.0, 1.25, .77), 1.2)
    _l = FAC._lampe; _l('bo_haut', 125, 2.6, (1, .90, .70), (-.4, 1.4, 3.05)); _l('bo_dev', 82, 2.6, (1, .94, .85), (-.7, -2.2, 2.5), (57, 0, -12)); _l('bo_eta', 44, 1.8, (1, .82, .52), (-.6, 3.2, 3.0), (18, 0, 0)); _l('bo_rue', 46, 2.0, (.80, .91, 1), (3.1, 1.4, 1.8), (0, 78, 0))
    return {'comptoir': (-.75, 3.25, .02), 'g': (-.62, 1.25, 0), 'd': (.34, 1.30, 0), 'dd': (1.12, 1.36, 0), 'porte': (2.55, 1.0, 0)}


def lumiere(sc): FAC.lumiere(sc)


if __name__ == '__main__':   # contrôle : python decor_boulangerie.py sortie_dir [pct]
    import sys
    from mathutils import Vector
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; out = sys.argv[1]; boulangerie(sc); lumiere(sc)
    r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = 720, 1280; r.resolution_percentage = int(sys.argv[2]) if len(sys.argv) > 2 else 50; c = sc.cycles; c.samples = 8; c.use_denoising = True; c.max_bounces = 4; c.diffuse_bounces = 2; r.image_settings.file_format = 'JPEG'
    for n, p, v, l in (('large', (0, -2.4, 1.6), (0, 2, 1.45), 22), ('comptoir', (-.4, .5, 1.5), (-.7, 3.4, 1.55), 24)):
        k = bpy.data.cameras.new(n); k.lens = l; k.sensor_fit = 'HORIZONTAL'; k.sensor_width = 24; o = NT.lier(bpy.data.objects.new(n, k)); o.location = p; o.rotation_euler = (Vector(v) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); sc.camera = o; r.filepath = f'{out}/bo_{n}.jpg'; bpy.ops.render.render(write_still=True)
