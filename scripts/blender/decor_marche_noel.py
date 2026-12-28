"""Marché de Noël le soir, sous la neige, façon TOI (22/12), pour les Shorts ET les longues.

    import decor_marche_noel as MN
    P = MN.marche(sc, fps, duree)      # P['g'], P['d'] : deux persos debout au milieu de l'allée ; P['stand'] : devant le chocolat chaud
    MN.lumiere(sc)

Allée de pavés vers +Y, trois chalets de chaque côté tournés vers l'allée, grand sapin au fond, guirlandes au-dessus. On filme vers +Y.
"""
import math
import os

import bpy
import numpy as np
from mathutils import Vector
from PIL import Image, ImageDraw

import decor_fac as FAC
import matieres_peintes as MP
import nature_toi as NT
from decor_hall_gare import _font, image
from decor_maison_campagne import boite, cylindre, tuyau, uni
from decor_salon_noel import boule, sapin_decore

TMP = '/tmp/decor_marche'; ENCRE = '#2b2470'; R90 = math.pi / 2


def _enseigne(txt, fond, nom):
    os.makedirs(TMP, exist_ok=True); p = f'{TMP}/{nom}.png'; im = Image.new('RGB', (1200, 260), fond); d = ImageDraw.Draw(im); n = 170
    while d.textlength(txt, font=_font(n)) > 1080: n -= 6
    d.rounded_rectangle([16, 16, 1184, 244], 40, outline='#fff0c8', width=10); d.text((600, 128), txt, font=_font(n), fill='#fff6e0', anchor='mm'); im.save(p); return p


def chalet(nom, pos, rot, titre, coul, marchandise):
    """Chalet de bois (comptoir vers -Y local) : toit enneigé, enseigne, auvent rayé, guirlande, étal garni."""
    a = set(bpy.data.objects); bo, fo, cl = MP.matiere('planches', '#b8703a', .5), MP.matiere('planches', '#7a4424', .5), MP.matiere('planches', '#e0a868', .5, (0, 90, 0)); ng = uni('#ffffff', .9); W, P, H = 1.15, 1.3, 2.25; r = np.random.default_rng(len(titre))
    boite('ch_dos', (-W, P - .06, 0), (W, P, H), fo, .01); [boite('ch_c', (s * W - .04, 0, 0), (s * W + .04, P, H), bo, .01) for s in (-1, 1)]; boite('ch_b', (-W, -.02, 0), (W, .05, .92), bo, .012); boite('ch_pl', (-W - .06, -.22, .92), (W + .06, .32, .98), cl, .015); [boite('ch_p', (s * W - .06, -.06, 0), (s * W + .06, .06, H), fo, .015) for s in (-1, 1)]; boite('ch_ha', (-W, -.05, 1.98), (W, .05, H), bo, .012)
    boite('ch_int', (-W + .05, P - .09, 1.0), (W - .05, P - .07, 2.1), uni('#ffd88a', .6, 0, .55), 0); boite('ch_et', (-W + .06, P - .36, 1.42), (W - .06, P - .08, 1.46), cl, .01)
    for i in range(10): v = boite('ch_au', (-W + .23 * i, -.42, 0), (-W + .23 * (i + 1), 0, .02), uni(coul if i % 2 else '#fff6e4', .6), .004); v.location.z = 1.98; v.rotation_euler.x = math.radians(18)
    for s in (-1, 1):   # toit à deux pans, épaisse couche de neige au bord arrondi, stalactites
        t = boite('ch_t', (-.02, -.4, 0), (1.55, P + .2, .07), fo, .01); t.location = (0, 0, H + .78); t.rotation_euler = (0, math.radians(32), 0 if s > 0 else math.pi); n = boite('ch_n', (-.05, -.46, .07), (1.62, P + .24, .21), ng, .07); n.location = (0, 0, H + .78); n.rotation_euler = t.rotation_euler
        if s < 0: t.location.y = n.location.y = P - .2
    bpy.context.view_layer.update()
    V = [(-W - .05, -.04, H), (W + .05, -.04, H), (0, -.04, H + .78)]; me = bpy.data.meshes.new('ch_pi'); me.from_pydata(V, [], [(0, 1, 2)]); me.materials.append(bo); NT.lier(bpy.data.objects.new('ch_pi', me))
    image('ch_ens', _enseigne(titre, coul, nom), 1.75, .38, (0, -.12, 2.3), (R90, 0, 0), emit=.35); boule('ch_et0', (0, -.1, H + .52), .1, uni('#ffd23a', .3, 0, 1.6), (1, .3, 1), 16)
    for i, u in enumerate(np.linspace(-1, 1, 15)): boule('ch_a', (u * 1.3, -.45, H + .70 - .82 * abs(u)), .034, uni(('#ffd070', '#ff6a5a', '#8fd0ff', '#8fe08a')[i % 4], .3, 0, 5), seg=10)
    for i in range(9):   # étal
        x = -.95 + .24 * i; c = ('#e8203a', '#ffc21e', '#3f8cff', '#2f9a4a', '#ff8ac0')[i % 5]
        if marchandise == 'chocolat': cylindre('mug', (x, -.08 + .1 * (i % 2), .98), .05, .055, .1, uni(('#e8203a', '#fff6e4', '#2f9a4a')[i % 3], .4), 20, .006); boule('mousse', (x, -.08 + .1 * (i % 2), 1.085), .05, uni('#fff8ec', .8), (1, 1, .5), 12)
        elif marchandise == 'gaufres': boite('gau', (x - .08, -.14, .985), (x + .08, .02, 1.02), uni('#e8a850', .7), .012); [boite('gau_l', (x - .07 + .05 * j, -.13, 1.018), (x - .05 + .05 * j, .01, 1.03), uni('#b8702a', .7), .003) for j in range(3)]
        elif marchandise == 'boules': boule('bou', (x, -.06 + .1 * (i % 2), 1.05), .07, uni(c, .15, .4), seg=20); cylindre('bou_c', (x, -.06 + .1 * (i % 2), 1.115), .016, .016, .02, uni('#ffd23a', .3, .8), 10)
        else: boite('jou', (x - .07, -.12, .98), (x + .07, .02, 1.10 + .03 * (i % 3)), uni(c, .5), .012); boite('jou_r', (x - .012, -.125, .98), (x + .012, .025, 1.105 + .03 * (i % 3)), uni('#fff6e4', .5), .003)
        cylindre('ch_boc', (x, P - .2, 1.46), .06, .06, .14 + .05 * r.random(), uni(c, .4), 18, .01)
    n = bpy.data.objects.new(nom, None); NT.lier(n); n.location = pos; n.rotation_euler.z = rot
    for o in set(bpy.data.objects) - a:
        if o is not n and o.parent is None: o.parent = n
    FAC._lampe(nom + '_l', 16, .5, (1, .74, .42), (pos[0] + .2 * math.sin(rot), pos[1] - .2 * math.cos(rot), 1.9), genre='POINT'); return n


def marche(sc, fps=24, duree=10):
    ng = uni('#ffffff', .9); fo = uni('#2b3a6a', .4, .3)
    NT.relief('sol_neige', (-12, -5, 12, 16), 120, 100, lambda x, y: .05 * np.sin(x * 1.3) * np.cos(y * 1.1) + .16 * np.clip((np.abs(x) - 1.7) / 2, 0, 1) - .02, lambda x, y, *a: np.broadcast_to(NT.lin('#e4ecff'), (*np.shape(x), 3)))
    boite('allee', (-1.5, -5, -.1), (1.5, 12, .015), MP.matiere('dalles', '#c8b8c0', .7), 0)
    for i, (x, y, t, c, m) in enumerate(((-2.15, 2.7, 'CHOCOLAT CHAUD', '#c8283a', 'chocolat'), (2.2, 2.9, 'GAUFRES', '#2f8a4a', 'gaufres'), (-2.35, 5.7, 'BOULES DE NOËL', '#2f62c4', 'boules'), (2.4, 5.9, 'CADEAUX', '#c8283a', 'cadeaux'), (-2.6, 8.7, 'PAIN D’ÉPICES', '#c87a1e', 'gaufres'), (2.6, 8.9, 'JOUETS', '#7a4ac0', 'cadeaux'))): chalet(f'chalet{i}', (x, y, 0), math.radians(52 if x < 0 else -52), t, c, m)
    sapin_decore((0, 9.6, 0), 5.2, fps, duree)
    for k, y in enumerate((2.2, 4.4, 6.8)):   # guirlandes d'un chalet à l'autre
        P = [(-2.3 + 4.6 * u, y + .3 * math.sin(k), 3.15 - .55 * math.sin(math.pi * u)) for u in np.linspace(0, 1, 40)]; tuyau('gl', P, .008, fo); [boule('gl_a', (p[0], p[1], p[2] - .05), .036, uni(('#ffd070', '#ff8a5a', '#8fd0ff', '#ff9ac0')[i % 4], .3, 0, 5), seg=10) for i, p in enumerate(P[1:-1:2])]
    for i, (x, y, h) in enumerate(((-4.6, 5.0, 4.6), (4.8, 5.4, 4.9), (-5.0, 9, 5.4), (5.2, 9.5, 5.6), (-3.2, 12, 5.5), (3.4, 12.2, 5.8))): NT.sapin(f'sap{i}', (x, y, 0), h, i, neige=True)
    for x, y in ((-1.55, 1.75), (1.6, 1.9)): cylindre('ton', (x, y, 0), .2, .2, .62, MP.matiere('planches', '#a8663a', .4), 24, .02); [cylindre('ton_c', (x, y, z), .213, .213, .04, fo, 24, .004) for z in (.12, .46)]; NT.sapin('ton_s', (x, y, .6), .8, 3 + int(x), neige=True)
    FAC.neige(sc, fps, duree, ((-3.6, -1.6, -.1), (3.6, 7.5, 5.0)), 220)
    FAC._lampe('ma_dev', 85, 3.0, (1, .88, .74), (-1.0, -2.4, 3.0), (50, 0, -16)); FAC._lampe('ma_allee', 70, 4, (1, .74, .48), (0, 5.0, 4.2)); FAC._lampe('ma_sap', 60, 2.5, (1, .8, .55), (0, 7.2, 2.6), (75, 0, 0))
    return {'g': (-.46, 1.35, 0), 'd': (.46, 1.35, 0)}


def lumiere(sc): FAC.lumiere(sc, 'soir')


if __name__ == '__main__':   # contrôle : python decor_marche_noel.py sortie_dir [pct]
    import sys
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; out = sys.argv[1]; marche(sc); lumiere(sc); r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = 720, 1280; r.resolution_percentage = int(sys.argv[2]) if len(sys.argv) > 2 else 50; c = sc.cycles; c.samples = 8; c.use_denoising = True; c.max_bounces = 4; r.image_settings.file_format = 'JPEG'
    for n, p, v, l in (('large', (0, -2.6, 1.5), (0, 4, 1.7), 24), ('pres', (-.3, -.6, 1.5), (.35, 3, 1.65), 26)):
        k = bpy.data.cameras.new(n); k.lens = l; k.sensor_fit = 'HORIZONTAL'; k.sensor_width = 24; o = NT.lier(bpy.data.objects.new(n, k)); o.location = p; o.rotation_euler = (Vector(v) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); sc.camera = o; r.filepath = f'{out}/marche_{n}.jpg'; bpy.ops.render.render(write_still=True)
