"""Salle des fêtes façon TOI (22/12), pour les Shorts ET les longues : anniversaire surprise, bal, soirée du Nouvel An.

    import decor_fete as FE
    P = FE.salle(sc, 'JOYEUX ANNIVERSAIRE', ambiance='anniversaire', fps=24, duree=35)   # ou 'bal', 'nouvel_an'
    FE.lumiere(sc)      # P['g'], P['c'], P['d'], P['dd'] : debout sur la piste ; P['fond_g'], P['fond_d'] : au fond ; P['table'] : derrière le buffet ; P['chaise'] : assis à gauche
    FE.confettis(sc, 24, t0, dur=2.5)      # pluie de confettis

Piste de danse en dalles colorées, boule à facettes qui tourne, scène et platines au fond, buffet à droite, ballons. On filme vers +Y.
"""
import math
import os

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

TMP = '/tmp/decor_fete'; ENCRE = '#2b2470'; R90 = math.pi / 2; VIF = ('#ff5a6e', '#ffc62e', '#4fb4ff', '#7ed957', '#b06aff', '#ff9a3a')


def _lineaire(o):
    for l in o.animation_data.action.layers:
        for fc in l.strips[0].channelbags[0].fcurves:
            for k in fc.keyframe_points: k.interpolation = 'LINEAR'


def _piste():
    """Dalles de couleur arrondies, plus claires au centre (5 x 5 m vues de dessus)."""
    os.makedirs(TMP, exist_ok=True); p = f'{TMP}/piste.png'; S, n = 1680, 12; k = S // n; im = Image.new('RGB', (S, S), '#3a2f7a'); d = ImageDraw.Draw(im); g = np.random.default_rng(7); C = ('#f0647c', '#f2b93a', '#4fa8e8', '#74c25a', '#a870e0', '#f0924a'); av = {}
    for j in range(n):
        for i in range(n):
            c = int(g.integers(0, 6))
            while c in (av.get((i - 1, j)), av.get((i, j - 1))): c = (c + 1) % 6
            av[i, j] = c; d.rounded_rectangle([i * k + 6, j * k + 6, (i + 1) * k - 6, (j + 1) * k - 6], 20, fill=C[c]); d.rounded_rectangle([i * k + 20, j * k + 18, i * k + k * .55, j * k + 31], 6, fill='#ffffff')
    im.save(p); return p


def ballon(nom, pos, coul, r=.17, fil=1.0):
    """Ballon de baudruche avec reflet et ficelle."""
    x, y, z = pos; boule(nom, pos, r, uni(coul, .22, 0, .18), (1, 1, 1.18), 22); boule(nom + '_r', (x - r * .38, y - r * .82, z + r * .5), r * .17, uni('#ffffff', .3, 0, .8), (1, .5, 1.5), 10); cylindre(nom + '_n', (x, y, z - r * 1.27), r * .16, r * .05, r * .12, uni(coul, .3), 12)
    if fil: tuyau(nom + '_f', [(x + .03 * math.sin(4 * u), y, z - r * 1.25 - fil * u) for u in np.linspace(0, 1, 7)], .004, uni('#fff6e4', .7), 5)


def boule_facettes(c, r=.30, fps=24, duree=30):
    """Boule à miroirs qui tourne lentement."""
    n = NT.lier(bpy.data.objects.new('facettes', None)); n.location = c; M = [uni(v, .2, .3, .05) for v in ('#eaf4ff', '#bcd8f4', '#ffffff', '#ffd6f0', '#fff0b8')]; o = boule('fac_c', (0, 0, 0), r * .97, uni('#8a9ac8', .4)); o.parent = n; g = np.random.default_rng(3)
    for i in range(1, 12):
        v = math.pi * i / 12; m = max(6, int(24 * math.sin(v)))
        for j in range(m):
            u = 2 * math.pi * j / m; w = r * math.sin(v) * math.pi / m * .84; h = r * math.pi / 24 * .84; f = boite('fac', (-w, -.006, -h), (w, .006, h), M[int(g.integers(0, 5))], .002, None, 1); f.parent = n; f.location = (r * math.sin(v) * math.cos(u), r * math.sin(v) * math.sin(u), r * math.cos(v)); f.rotation_euler = (-(R90 - v), 0, u + R90)
    for f, a in ((1, 0), (int(duree * fps) + 1, duree * .55)): n.rotation_euler.z = a; n.keyframe_insert('rotation_euler', frame=f)
    _lineaire(n); return n


def confettis(sc, fps, t0, dur=2.5, n=150, zone=(-1.8, 1.8, .2, 3.6), haut=3.6, graine=1):
    g = np.random.default_rng(graine); M = [uni(c, .6, 0, .35) for c in VIF]; f0 = int(t0 * fps) + 1
    for i in range(n):
        o = boite('conf', (-.024, -.003, -.034), (.024, .003, .034), M[i % 6], .001, None, 1); x, y = g.uniform(*zone[:2]), g.uniform(*zone[2:]); a = f0 + int(g.uniform(0, dur * .55) * fps); L = int(g.uniform(1.5, 2.4) * fps); r = g.uniform(-7, 7, 3); o.visible_shadow = False
        for f, v in ((1, a > 1), (a, False)): o.hide_render = v; o.keyframe_insert('hide_render', frame=f)
        for u in np.linspace(0, 1, 7): o.location = (x + .14 * math.sin(6 * u + i), y, haut + g.uniform(-.02, .02) - (haut - .01) * u); o.rotation_euler = tuple(r * u); f = a + int(L * u); o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)


def compte(sc, fps, cles, pos=(0, 4.60, 3.42), larg=3.3, haut=1.02):
    """Grand panneau lumineux qui change de texte (compte à rebours), devant le titre de la salle : cles = [(t, '10'), (t, '9'), …, (t, '')]."""
    for i, (t, txt) in enumerate(cles):
        if not txt: continue
        t1 = cles[i + 1][0] if i + 1 < len(cles) else None; o = image(f'compte{i}', _panneau([txt], f'compte_{txt}', '#2b2470', '#ffd23a', 1650, int(1650 * haut / larg), 440 if len(txt) < 3 else 230), larg, haut, pos, (R90, 0, 0), emit=1.0)
        for f, v in ((1, t > 0), (int(t * fps) + 1, False)) + (((int(t1 * fps) + 1, True),) if t1 else ()): o.hide_render = v; o.keyframe_insert('hide_render', frame=f)


def gateau(pos, bougies=5):
    x, y, z = pos; cylindre('plat', (x, y, z), .27, .27, .02, uni('#ffffff', .3), 36, .008)
    for r, h, dz, c in ((.23, .13, .02, '#fff0dc'), (.15, .11, .15, '#ffb0c4')): cylindre('gat', (x, y, z + dz), r, r, h, uni(c, .5), 36, .02); [boule('gat_c', (x + r * math.cos(a), y + r * math.sin(a), z + dz + .02), .026, uni('#ff6a8a', .5), seg=12) for a in np.linspace(0, 6.283, int(r * 80))[:-1]]
    ext = bougies if bougies < 9 else round(bougies * .62)   # beaucoup de bougies : deux couronnes
    for i in range(bougies): a = 6.283 * i / ext if i < ext else 6.283 * (i - ext) / (bougies - ext); rb = (.09 if bougies < 9 else .122) if i < ext else .055; q = (x + rb * math.cos(a), y + rb * math.sin(a), z + .26); cylindre('bou', q, .010, .010, .09, uni(VIF[i % 6], .5), 10); boule('bou_f', (q[0], q[1], q[2] + .115), .017, uni('#ffa21e', .4, 0, 1.6), (1, 1, 1.7), 10)


def salle(sc, titre='SOIRÉE DANSANTE', ambiance='bal', fps=24, duree=30, haut_titre=0.0):   # haut_titre = 0.3 : enseigne remontée, lisible au-dessus d'un perso qui porte un chiffre
    X, Y, H = 3.8, 5.0, 4.3; os.makedirs(TMP, exist_ok=True); C = {'bal': ('#8a6ad8', '#5a3fa8', '#ff5a9a'), 'anniversaire': ('#ffb86a', '#e8703a', '#3f8cff'), 'nouvel_an': ('#4a5ab8', '#2f3a88', '#ffc62e')}[ambiance]; mur = MP.matiere('crepi', C[0], .8, varie=.08); bo = MP.matiere('planches', '#b8743a', .5); cr = uni('#fff6e4', .45); fo = uni('#2b2450', .4, .2); g = np.random.default_rng(5)
    boite('sol', (-X, -4, -.12), (X, Y, -.006), MP.matiere('planches', '#c98a50', .8), 0); image('piste', _piste(), 5.2, 5.2, (0, 1.2, 0), (0, 0, 0), emit=.10); boite('mur_f', (-X, Y, 0), (X, Y + .2, H), mur, 0); [boite('mur_c', (s * X - .1, -4, 0), (s * X + .1, Y, H), mur, 0) for s in (-1, 1)]; boite('lam', (-X, Y - .05, 0), (X, Y, 1.0), uni(C[1], .5), .01); [boite('lam_c', (s * (X - .1) - .03, -4, 0), (s * (X - .1) + .03, Y, 1.0), uni(C[1], .5), .01) for s in (-1, 1)]; boite('lam_l', (-X, Y - .08, 1.0), (X, Y, 1.07), cr, .01)
    boite('plaf', (-X, -4, H), (X, Y, H + .1), uni('#f4e4d0', .8), 0); [boite('pou', (-X, y, H - .24), (X, y + .18, H), bo, .015) for y in (-1.4, .5, 2.4, 4.3)]
    # scène, rideau, platines, enceintes, titre
    boite('scene', (-1.9, 3.75, 0), (1.9, Y - .06, .30), bo, .02); boite('scene_b', (-1.94, 3.71, .26), (1.94, 3.78, .34), cr, .012); ri = uni(C[2], .7)
    for s in (-1, 1): [cylindre('rid', (s * (1.35 + .085 * i), Y - .16 - .03 * (i % 2), .3), .058, .058, 2.7, ri, 14) for i in range(8)]
    boite('trin', (-2.1, Y - .20, 2.96), (2.1, Y - .08, 3.06), bo, .02); [boule('rid_h', (-1.9 + .38 * i, Y - .2, 2.95), .20, ri, (1, .35, .85), 18) for i in range(11)]
    boite('plati', (-.72, 4.05, .3), (.72, 4.55, 1.12), fo, .03); [boite('plati_l', (-.66 + .22 * i, 4.03, .42), (-.52 + .22 * i, 4.05, 1.0), uni(VIF[i % 6], .4, 0, 1.6), .01) for i in range(7)]; [cylindre('disq', (s * .38, 4.3, 1.12), .19, .19, .025, uni('#1c1838', .3), 32) for s in (-1, 1)]; [cylindre('disq_c', (s * .38, 4.3, 1.146), .06, .06, .004, uni('#ff5a6e', .4), 20) for s in (-1, 1)]
    for s in (-1, 1): boite('enc', (s * 1.12 - .24, 4.15, .3), (s * 1.12 + .24, 4.6, 1.5), fo, .04); [(cylindre('hp', (s * 1.12, 4.13, z), r, r, .03, uni('#5a5088', .4), 28, 0, (0, 1, 0)), boule('hp_c', (s * 1.12, 4.12, z), r * .42, uni('#c8c0f0', .4), (1, .4, 1), 14)) for z, r in ((.66, .17), (1.14, .19), (1.40, .06))]
    n = max(1.0, len(titre) / 15); image('titre', _panneau([titre], 'titre_' + ambiance, C[2] if ambiance != 'nouvel_an' else '#2b2470', '#ffffff' if ambiance != 'nouvel_an' else '#ffd23a', 1700, 270, 190), 3.1, .49, (0, Y - .32, 3.42 + haut_titre), (R90, 0, 0), emit=.35); boite('titre_c', (-1.60, Y - .30, 3.13 + haut_titre), (1.60, Y - .26, 3.71 + haut_titre), cr, .02)
    # fanions, guirlandes d'ampoules, ballons en grappes, boule à facettes
    for k, y in enumerate((.9, 2.9)):
        P = lambda u: (-X + .1 + (2 * X - .2) * u, y, H - .30 - .42 * 4 * u * (1 - u)); tuyau('gui', [P(u) for u in np.linspace(0, 1, 25)], .008, fo, 6)
        for i in range(1, 22):
            q = P(i / 22)
            if i % 2: boule('amp', (q[0], q[1], q[2] - .05), .042, uni('#ffe49a', .3, 0, 5), seg=12)
            else: me = bpy.data.meshes.new('fan'); me.from_pydata([(q[0] - .10, y, q[2]), (q[0] + .10, y, q[2]), (q[0], y, q[2] - .22)], [], [(0, 1, 2)]); me.materials.append(uni(VIF[(i // 2 + k) % 6], .6, 0, .15)); NT.lier(bpy.data.objects.new('fan', me))
    for i, (x, y, z) in enumerate(((-2.55, 3.4, 2.05), (-2.25, 3.45, 2.32), (-2.75, 3.5, 2.42), (-2.40, 3.55, 2.72), (2.55, 3.4, 2.10), (2.25, 3.45, 2.38), (2.75, 3.5, 2.50), (2.45, 3.55, 2.80), (-3.2, 1.6, 2.35), (-3.0, 1.75, 2.72), (3.2, 1.7, 2.4), (3.05, 1.85, 2.78))): ballon(f'bal{i}', (x, y, z), VIF[i % 6], .19, z - .75)
    tuyau('fac_t', [(0, 1.9, H - .1), (0, 1.9, 3.72)], .012, fo); boule_facettes((0, 1.9, 3.42), .30, fps, duree)
    # buffet à droite, chaises à gauche
    boite('buf', (1.75, 2.35, .0), (3.45, 3.05, .84), uni('#fff6ee', .7), .03); boite('buf_n', (1.70, 2.30, .80), (3.50, 3.10, .86), uni(C[2], .6), .02); [boule('buf_f', (1.82 + .19 * i, 2.31, .78), .10, uni(C[2], .6), (1, .3, .9), 14) for i in range(9)]
    if ambiance == 'anniversaire': gateau((2.25, 2.62, .86))
    else: [(cylindre('coupe', (2.05 + .16 * (i % 4), 2.52 + .16 * (i // 4), .86), .018, .045, .15, uni('#ffe9a8', .15, 0, .25), 14)) for i in range(8)]
    for i in range(6): cylindre('gob', (2.75 + .11 * (i % 3), 2.50 + .13 * (i // 3), .86), .032, .042, .11, uni(VIF[i], .5), 16)
    cylindre('sal', (3.2, 2.72, .86), .10, .19, .10, uni('#4fb4ff', .4), 28, .01); [boule('chips', (3.2 + g.uniform(-.13, .13), 2.72 + g.uniform(-.13, .13), .97 + g.uniform(0, .05)), .045, uni('#ffc95a', .6), (1, .8, .4), 10) for _ in range(16)]
    for x, y, r in ((-2.75, 2.2, .5), (-2.95, 1.35, .3)):
        c, s = math.cos(r), math.sin(r); Q = lambda a, b: (x + a * c - b * s, y + a * s + b * c); m = uni('#ff8a4a', .5)
        o = boite('ass', (-.2, -.2, .43), (.2, .2, .48), m, .02); o.location = (x, y, 0); o.rotation_euler.z = r; o = boite('dos', (-.2, .16, .62), (.2, .20, .94), m, .02); o.location = (x, y, 0); o.rotation_euler.z = r; [tuyau('pied', [(*Q(a, b), 0), (*Q(a, b), .92 if b > 0 else .44)], .014, fo) for a in (-.18, .18) for b in (-.18, .18)]
    _l = FAC._lampe; T = {'bal': ((1, .82, .95), (.75, .8, 1)), 'anniversaire': ((1, .92, .78), (1, .94, .84)), 'nouvel_an': ((1, .9, .72), (.78, .84, 1))}[ambiance]
    _l('fe_haut', 210, 3.6, T[0], (0, 1.6, 3.95)); _l('fe_dev', 125, 2.8, (1, .95, .88), (-.8, -2.6, 2.9), (56, 0, -12)); _l('fe_sc', 60, 1.6, T[1], (0, 3.2, 3.7), (30, 0, 0))
    for i, (x, c) in enumerate(((-2.6, (1, .45, .62)), (2.6, (.45, .72, 1)))): _l(f'fe_c{i}', 34 if ambiance != 'anniversaire' else 14, 1.0, c, (x, 3.2, 3.2), (24, -18 * (1 if x > 0 else -1), 0))
    return {'g': (-.62, 1.2, 0), 'c': (0, 1.5, 0), 'd': (.55, 1.25, 0), 'dd': (1.2, 1.6, 0), 'fond_g': (-1.35, 2.9, 0), 'fond_d': (1.25, 2.9, 0), 'table': (2.4, 3.35, 0), 'chaise': (-2.75, 2.15, -.32)}


def lumiere(sc): FAC.lumiere(sc)


if __name__ == '__main__':   # contrôle : python decor_fete.py ambiance sortie_dir [pct]
    import sys
    from mathutils import Vector
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; q, out = sys.argv[1:3]; salle(sc, {'bal': 'SOIRÉE DANSANTE', 'anniversaire': 'JOYEUX ANNIVERSAIRE', 'nouvel_an': 'BONNE ANNÉE'}[q], q); lumiere(sc); confettis(sc, 24, 0) if q != 'bal' else None; sc.frame_set(30)
    r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = 720, 1280; r.resolution_percentage = int(sys.argv[3]) if len(sys.argv) > 3 else 50; c = sc.cycles; c.samples = 8; c.use_denoising = True; c.max_bounces = 4; c.diffuse_bounces = 2; r.image_settings.file_format = 'JPEG'
    k = bpy.data.cameras.new('c'); k.lens = 22; k.sensor_fit = 'HORIZONTAL'; k.sensor_width = 24; o = NT.lier(bpy.data.objects.new('c', k)); o.location = (.15, -2.5, 1.6); o.rotation_euler = (Vector((0, 3, 1.75)) - o.location).to_track_quat('-Z', 'Y').to_euler(); sc.camera = o; r.filepath = f'{out}/fe_{q}.jpg'; bpy.ops.render.render(write_still=True)
