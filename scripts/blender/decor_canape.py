"""Le salon et son canapé, le soir (28/12), Shorts ET longues :

    import decor_canape as CA
    P = CA.salon(sc, mur='#8f86d8', canape='#ff8a5a', affiches=(('CHIEN', 'PERDU'),), mouchoirs=0)   # murs, canapé et affiches au choix ; mouchoirs = nombre de mouchoirs froissés
    CA.lumiere(sc)
    CA.billets(P0, n, fps, t0, t1)             # n billets qui tombent du ciel entre t0 et t1
On filme vers +Y. P['g'], P['c'], P['d'] : assis sur le canapé (mode 'sit') ; P['debout_g'], P['debout_d'] : debout devant, sur les côtés.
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
from decor_salon_noel import _dehors, boule

R90 = math.pi / 2; X, Y, H = 2.2, 2.75, 2.7; TMP = '/tmp/decor_canape'


def sofa(x=0, y=1.95, l=2.1, coul='#ff8a5a', coussins=('#ffd23a', '#7fd0e8')):
    m, f = uni(coul, .85), uni(tuple_fonce(coul), .85); a, b = x - l / 2, x + l / 2; bo = uni('#8a5230', .5)
    boite('so_b', (a, y - .42, .12), (b, y + .40, .34), f, .05); [boite('so_a', (a + .16 + (l - .32) / 2 * i + .01, y - .46, .32), (a + .16 + (l - .32) / 2 * (i + 1) - .01, y + .20, .50), m, .07, seg=5) for i in range(2)]; [boite('so_d', (a + .14 + (l - .28) / 2 * i + .01, y + .14, .44), (a + .14 + (l - .28) / 2 * (i + 1) - .01, y + .42, 1.02), m, .10, ('X', -6), seg=5) for i in range(2)]
    for s in (-1, 1): e = a if s < 0 else b - .20; boite('so_r', (e, y - .46, .12), (e + .20, y + .40, .70), m, .09, seg=5); [cylindre('so_p', (e + .10, yy, 0), .025, .035, .13, bo, 12) for yy in (y - .36, y + .30)]
    for i, c in enumerate(coussins): boule('so_c', (a + .40 + (l - .80) * i, y + .02, .70), .20, uni(c, .85), (1.05, .42, .95), 24)
    return y


def tuple_fonce(c, k=.78): return '#%02x%02x%02x' % tuple(int(int(c[i:i + 2], 16) * k) for i in (1, 3, 5))


def salon(sc, mur='#8f86d8', canape='#ff8a5a', coussins=('#ffd23a', '#7fd0e8'), affiches=((('MON CHIEN', 'ET MOI'), '#ff5a8a'), (('ÉPISODE', '2'), '#3f6ad0')), mouchoirs=0, table=True, photos=()):
    """photos = [(image, x, z, largeur)] : photos encadrées au mur, à la place des affiches (affiches=())."""
    os.makedirs(TMP, exist_ok=True); cr, bo, mu = uni('#fff6e8', .5), MP.matiere('planches', '#c8803f', .45, (0, 90, 0)), MP.matiere('crepi', mur, .8, varie=.08)
    boite('sol', (-X, -4, -.1), (X, Y, 0), MP.matiere('parquet', '#d8a066', .7) if 'parquet' in getattr(MP, 'MATIERES', {}) else bo, 0); boite('mur_f', (-X, Y, 0), (X, Y + .2, H), mu, 0); [boite('mur_c', (min(s * X, s * (X + .2)), -4, 0), (max(s * X, s * (X + .2)), Y, H), mu, 0) for s in (-1, 1)]; boite('plaf', (-X, -4, H), (X, Y, H + .1), uni('#fff0e0', .9, 0, .04), 0); boite('pli', (-X, Y - .03, 0), (X, Y, .14), cr, .01); boite('cor', (-X, Y - .05, H - .09), (X, Y, H), cr, .012)
    cylindre('tapis', (0, 1.15, .001), 1.35, 1.35, .014, uni('#ffd9b0', .95), 60, .004); cylindre('tapis2', (0, 1.15, .010), 1.10, 1.10, .010, uni('#ff9aa8', .95), 60, .003); cylindre('tapis3', (0, 1.15, .014), .82, .82, .010, uni('#ffe9c8', .95), 60, .003)
    ys = sofa(0, 2.02, coul=canape, coussins=coussins)
    for i, (t, c) in enumerate(affiches): x = -.42 + .84 * i; boite('af_c', (x - .30, Y - .035, 1.42), (x + .30, Y - .005, 2.14), bo, .012); image('af', _panneau(list(t), f'af{i}_{t[0]}', c, '#ffffff', 700, 860, 190), .53, .65, (x, Y - .042, 1.78), (R90, 0, 0), emit=.15)
    PH = []
    for i, (q, x, z, l) in enumerate(photos): h = l * 780 / 980; boite('ph_c', (x - l / 2 - .035, Y - .04, z - h / 2 - .035), (x + l / 2 + .035, Y - .005, z + h / 2 + .035), bo, .012); PH.append(image(f'ph{i}', q, l, h, (x, Y - .048, z), (R90, 0, 0), emit=.18))
    # fenêtre à gauche, lampadaire à droite, guirlande, plante, table basse
    a, b, z0, z1 = -2.02, -1.12, 1.05, 2.20; image('vue', _dehors(f'{TMP}/dehors_{os.getpid()}.png'), b - a, z1 - z0, ((a + b) / 2, Y - .012, (z0 + z1) / 2), (R90, 0, 0), emit=.95); [boite('fen', p, q, cr, .010) for p, q in (((a - .06, Y - .06, z0 - .06), (a, Y, z1 + .06)), ((b, Y - .06, z0 - .06), (b + .06, Y, z1 + .06)), ((a, Y - .06, z1), (b, Y, z1 + .06)), ((a - .08, Y - .12, z0 - .07), (b + .08, Y, z0)), (((a + b) / 2 - .018, Y - .045, z0), ((a + b) / 2 + .018, Y, z1)))]
    fo = uni('#2b2f5a', .4, .3); cylindre('la_p', (1.55, 2.35, 0), .16, .14, .03, fo, 32, .006); tuyau('la_t', [(1.55, 2.35, .02), (1.55, 2.35, 1.62)], .014, fo, 10); cylindre('la_a', (1.55, 2.35, 1.55), .22, .14, .28, uni('#ffe0a0', .5, 0, 2.6), 36, .008); FAC._lampe('la_l', 26, .3, (1, .78, .46), (1.5, 2.2, 1.55), genre='POINT')
    pot('pl', (-1.62, 2.40, 0), .13, .26, ('#3f9a5a', '#6fc46a', '#9ae07a'), 7, '#ff9a5a'); g = [(-1.05 + 2.4 * u, Y - .05, 2.46 - .16 * math.sin(math.pi * ((u * 3) % 1))) for u in np.linspace(0, .999, 40)]; tuyau('gui', g, .005, fo, 6); [boule('gui_b', (x, y - .01, z - .03), .026, uni(('#ffd23a', '#ff6f8a', '#7fe0ff', '#9aef8a')[i % 4], .3, 0, 3.0), seg=10) for i, (x, y, z) in enumerate(g[::3])]
    if table: cylindre('tb', (0, .92, .36), .42, .42, .04, bo, 48, .010); [cylindre('tb_p', (.26 * math.cos(q), .92 + .26 * math.sin(q), 0), .018, .024, .36, fo, 12) for q in (.5, 2.6, 4.7)]
    r = np.random.default_rng(6)
    for i in range(mouchoirs): q = r.uniform(0, 6.28); d = r.uniform(.15, 1.0) ** .5; boule('mch', (1.15 * d * math.cos(q), 1.1 + .45 * d * math.sin(q), .05), r.uniform(.045, .07), uni('#ffffff', .95), (1, r.uniform(.8, 1.2), .8), 7)
    if mouchoirs and table: boite('bmo', (-.14, .84, .40), (.14, 1.0, .50), uni('#6fc4f0', .6), .012); boule('bmo_p', (0, .92, .53), .06, uni('#ffffff', .95), (.9, .5, 1.3), 9)
    FAC._lampe('ca_h', 30, 1.6, (1, .86, .66), (0, 1.0, H - .1)); FAC._lampe('ca_d', 58, 2.8, (1, .93, .85), (-.7, -2.6, 2.2), (62, 0, -12)); FAC._lampe('ca_tv', 16, 1.0, (.55, .70, 1), (.6, -.4, .8), (95, 0, 12))
    return {'g': (-.48, ys - .22, .10), 'c': (0, ys - .22, .10), 'd': (.48, ys - .22, .10), 'debout_g': (-.62, 1.05, 0), 'debout_d': (.62, 1.05, 0), 'photos': PH}


def billets(n, fps, t0, t1, zone=(-1.0, 1.0, .75, 1.7), haut=2.5, graine=3):
    """Billets verts de 100 € qui tombent en tournant."""
    r = np.random.default_rng(graine); ma = uni('#7fd67a', .7); mb = uni('#eafbe0', .7); L = []
    for i in range(n):
        e = NT.lier(bpy.data.objects.new('billet', None)); q = [boite('bi', (-.085, -.042, -.001), (.085, .042, .001), ma, 0), boite('bi_i', (-.03, -.03, -.0016), (.03, .03, .0016), mb, 0)]; [setattr(o, 'parent', e) for o in q]; L += q
        x, y, d = r.uniform(*zone[:2]), r.uniform(*zone[2:]), r.uniform(t0, t1 - .1); a0 = r.uniform(0, 6.3, 3)
        for k in range(9): u = k / 8; e.location = (x + .12 * math.sin(u * 7 + i), y, haut - u * (haut + .1)); e.rotation_euler = tuple(a0 + np.array((3.5, 2.6, 1.4)) * u); f = 1 + (d + 1.9 * u) * fps; e.keyframe_insert('location', frame=f); e.keyframe_insert('rotation_euler', frame=f)
        [(setattr(o, 'hide_render', h), o.keyframe_insert('hide_render', frame=max(0, 1 + int(t * fps)))) for o in q for t, h in ((-1 / fps, True), (d, False))]
    return L


def lumiere(sc): FAC.lumiere(sc, 'jour')


if __name__ == '__main__':   # contrôle : python decor_canape.py sortie_dir pct
    import sys
    from plans_toi import controle
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; P = salon(sc, mouchoirs=12); lumiere(sc); billets(26, 24, 0, 1.2)
    controle(sc, sys.argv[1], int(sys.argv[2]), [('ca_large', (0, -1.6, 1.5), (0, 2.4, 1.15), 23, 26), ('ca_pres', (0, -.1, 1.25), (0, 2, 1.0), 25, 26)])
