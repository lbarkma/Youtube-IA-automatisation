"""Gymnase de la fac façon TOI (22/12), pour les Shorts ET les longues : parquet, panier de basket, gradins, tableau des scores.

    import decor_gymnase as GY
    P = GY.gymnase(sc)          # P['g'], P['d'], P['dd'] : debout sur le terrain, devant ; P['panier'] = centre du cercle (x, y, z) ; P['gradin'] : assis au fond
    GY.lumiere(sc)
    b = GY.ballon((x, y, z))    # ballon de basket (objet à animer)

Le panier est au fond, face à nous (mur en +Y). On filme vers +Y.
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

TMP = '/tmp/decor_gymnase'; ENCRE = '#2b2470'; R90 = math.pi / 2; CERCLE = (0, 4.05, 2.62)


def _terrain():
    """Parquet peint : raquette colorée, cercle, lignes blanches (vue de dessus, 9 x 9 m)."""
    os.makedirs(TMP, exist_ok=True); p = f'{TMP}/terrain.png'; S = 1800; k = S / 9; im = Image.new('RGB', (S, S), '#f0b468'); d = ImageDraw.Draw(im); g = np.random.default_rng(4); h = 34
    for i in range(0, S, h):   # lames du parquet
        y = -int(g.integers(0, 300))
        while y < S: L = int(g.integers(220, 420)); c = np.array((240, 180, 104)) + g.integers(-16, 14); d.rectangle([i, y, i + h - 2, y + L - 2], fill=tuple(int(v) for v in np.clip(c, 0, 255))); y += L
    X = lambda x: (x + 4.5) * k; Y = lambda y: (5.0 - y) * k; w = 13   # y = 5,0 en haut (mur)
    d.rectangle([X(-1.25), Y(4.75), X(1.25), Y(1.1)], fill='#e8553a', outline='#ffffff', width=w); d.pieslice([X(-1.0), Y(2.1), X(1.0), Y(.1)], 0, 180, fill='#2f7fc8', outline='#ffffff', width=w); d.arc([X(-1.0), Y(2.1), X(1.0), Y(.1)], 180, 360, fill='#ffffff', width=w)
    d.arc([X(-3.7), Y(7.6), X(3.7), Y(.2 - .1)], 20, 160, fill='#ffffff', width=w); d.line([X(-4.3), Y(4.75), X(4.3), Y(4.75)], fill='#ffffff', width=w); [d.line([X(s * 4.3), Y(4.75), X(s * 4.3), Y(-4)], fill='#ffffff', width=w) for s in (-1, 1)]
    im.save(p); return p


def ballon(pos, r=.125, nom='ballon'):
    """Ballon orange et ses coutures ; tout suit l'objet renvoyé."""
    n = bpy.data.objects.new(nom, None); NT.lier(n); L = [boule(nom + '_s', (0, 0, 0), r, uni('#ff8a2e', .55), seg=32)]; e = uni(ENCRE, .6)
    for f in (lambda a: (math.cos(a), math.sin(a), 0), lambda a: (0, math.cos(a), math.sin(a)), lambda a: (math.cos(a), 0, math.sin(a))): L.append(tuyau(nom + '_c', [tuple(1.005 * r * v for v in f(a)) for a in np.linspace(0, 2 * math.pi, 40)], r * .055, e))
    for o in L: o.parent = n
    n.location = pos; return n


def gymnase(sc, score=('DOMICILE', '48', '2', 'VISITEURS')):
    X, Y, H = 4.6, 5.4, 5.4; mur, lam, bl, fo = MP.matiere('crepi', '#ffd890', .8, varie=.08), uni('#2f7fc8', .5), uni('#fff8ea', .4), uni('#2b3a6a', .4, .3); bo = MP.matiere('planches', '#d8904a', .45, (0, 90, 0))
    boite('sol', (-X, -4, -.12), (X, Y, -.004), MP.matiere('planches', '#e8a85c', .9), 0); image('terrain', _terrain(), 9, 9, (0, .5, 0), (0, 0, 0)); boite('mur_f', (-X, Y, 0), (X, Y + .2, H), mur, 0); boite('lam', (-X, Y - .05, 0), (X, Y, 1.5), lam, .01); boite('lam_l', (-X, Y - .07, 1.5), (X, Y, 1.58), bl, .01); [boite('mur_c', (s * X - .1, -4, 0), (s * X + .1, Y, H), mur, 0) for s in (-1, 1)]; [boite('lam_c', (s * (X - .1) - .03, -4, 0), (s * (X - .1) + .03, Y, 1.5), lam, .01) for s in (-1, 1)]
    boite('plaf', (-X, -4, H), (X, Y, H + .1), uni('#fff0d4', .8), 0)
    for y in (-1.2, .8, 2.8, 4.8):   # charpente bois et tubes de lumière
        boite('ferme', (-X, y, H - .30), (X, y + .16, H - .10), bo, .015); [tuyau('ferme_t', [(x, y + .08, H - .28), (x + .55, y + .08, H - .72), (x + 1.1, y + .08, H - .28)], .035, uni('#c8783a', .5)) for x in np.arange(-4.4, 4, 1.1)]; tuyau('ferme_b', [(-X, y + .08, H - .72), (X, y + .08, H - .72)], .04, uni('#c8783a', .5))
    for x in (-2.4, 2.4): [(boite('tube', (x - .55, y - .10, H - .98), (x + .55, y + .10, H - .90), uni('#fff6dc', .4, 0, 4.0), .02), boite('tube_c', (x - .6, y - .13, H - .90), (x + .6, y + .13, H - .84), fo, .01)) for y in (.0, 2.0, 3.8)]
    # hautes fenêtres de chaque côté du panier
    for a in (-4.2, 2.3): boite('fen', (a, Y - .03, 3.0), (a + 1.9, Y - .015, 4.35), uni('#9fd4ff', .3, 0, .85), 0); [boite('fen_m', p, q, bl, .012) for p, q in (((a - .06, Y - .08, 2.93), (a + 1.96, Y, 3.02)), ((a - .06, Y - .08, 4.33), (a + 1.96, Y, 4.42)), ((a - .06, Y - .08, 2.93), (a + .03, Y, 4.42)), ((a + 1.87, Y - .08, 2.93), (a + 1.96, Y, 4.42)), ((a + .92, Y - .07, 3.0), (a + .98, Y, 4.35)))]; [boule('fen_n', (a + .1 + .17 * i, Y - .04, 3.06), .085, uni('#ffffff', .9), (1.3, .3, .8), 14) for i in range(11)]
    # panier : bras, planche, cercle, filet
    cx, cy, cz = CERCLE; py = cy + .42; [tuyau('bras', [(cx + s * .35, Y, cz + 1.0), (cx + s * .30, py + .05, cz + .55)], .04, fo) for s in (-1, 1)]; [tuyau('bras2', [(cx + s * .35, Y, cz - .1), (cx + s * .30, py + .05, cz + .15)], .04, fo) for s in (-1, 1)]
    boite('plq', (cx - .90, py, cz - .14), (cx + .90, py + .045, cz + 1.02), bl, .02); R = '#e8402e'
    for a, b in (((-.90, -.14), (.90, -.07)), ((-.90, .95), (.90, 1.02)), ((-.90, -.14), (-.83, 1.02)), ((.83, -.14), (.90, 1.02)), ((-.30, .10), (.30, .15)), ((-.30, .50), (.30, .55)), ((-.30, .10), (-.25, .55)), ((.25, .10), (.30, .55))): boite('plq_r', (cx + a[0], py - .012, cz + a[1]), (cx + b[0], py + .002, cz + b[1]), uni(R, .5), .003)
    A = np.linspace(0, 2 * math.pi, 37); rr = .25; tuyau('cercle', [(cx + rr * math.cos(a), cy + rr * math.sin(a), cz) for a in A], .02, uni('#ff6a2e', .35)); boite('cercle_f', (cx - .08, cy + rr, cz - .05), (cx + .08, py, cz + .03), uni('#ff6a2e', .35), .01); fi = uni('#ffffff', .8, 0, .15)
    for s in (-1, 1):
        for i in range(12): a0 = i * math.pi / 6; tuyau('filet', [(cx + (rr - .105 * u) * math.cos(a0 + s * 1.05 * u), cy + (rr - .105 * u) * math.sin(a0 + s * 1.05 * u), cz - .42 * u) for u in np.linspace(0, 1, 7)], .007, fi)
    # tableau des scores, fanions des champions, gradins bas, plots, chariot de ballons
    os.makedirs(TMP, exist_ok=True); p = f'{TMP}/score.png'; im = Image.new('RGB', (1300, 520), '#1c2348'); d = ImageDraw.Draw(im); [d.text((x, 80), t, font=_font(84), fill='#ffffff', anchor='mm') for x, t in ((330, score[0]), (970, score[3]))]
    for x, t, c in ((330, score[1], '#ffc62e'), (970, score[2], '#ff6a5a')): d.rounded_rectangle([x - 190, 150, x + 190, 470], 30, fill='#0c1028'); d.text((x, 305), t, font=_font(290), fill=c, anchor='mm')
    [d.ellipse([632, y, 668, y + 36], fill='#ffffff') for y in (250, 340)]; im.save(p); boite('sc_c', (-1.18, Y - .10, 4.0), (1.18, Y - .02, 4.92), fo, .03); image('score', p, 2.2, .82, (0, Y - .115, 4.46), (R90, 0, 0), emit=.5)
    for i, (x, t, c) in enumerate(((-2.0, '2019', '#e8503a'), (-1.45, '2022', '#2f9a5a'), (1.45, '2024', '#8a5ad0'), (2.0, '2025', '#e8a020'))): image(f'fan{i}', _panneau(['FAC', t], f'fan{i}', c, '#ffffff', 300, 420, 104), .44, .62, (x, Y - .06, 2.55), (R90, 0, 0), emit=.2); boite('fan_b', (x - .25, Y - .08, 2.86), (x + .25, Y - .05, 2.89), bo, .006)
    for s in (-1, 1):
        for k in range(3): boite('grad', (s * 2.95 - 1.15, 4.75 - .52 * (2 - k) + .0, .30 * (k + 1) - .06), (s * 2.95 + 1.15, 4.75 - .52 * (2 - k) + .42, .30 * (k + 1)), uni(('#ff7a4a', '#ffb21e', '#ff7a4a')[k], .5), .015); [boite('grad_p', (s * 2.95 + dx - .03, 4.8 - .52 * (2 - k), 0), (s * 2.95 + dx + .03, 4.86 - .52 * (2 - k), .30 * (k + 1) - .05), fo, .008) for dx in (-1.0, 0, 1.0)]
    for i, x in enumerate((-2.1, -1.8)): cylindre('plot', (x, 3.0 + .3 * i, .02), .11, .02, .30, uni('#ff6a2e', .5), 20, .006); boite('plot_b', (x - .14, 2.86 + .3 * i, 0), (x + .14, 3.14 + .3 * i, .025), uni('#ff6a2e', .5), .01)
    [boite('char', a, b, fo, .01) for a, b in (((1.75, 2.9, .22), (2.65, 3.3, .26)), ((1.75, 2.9, .66), (2.65, 2.93, .70)), ((1.75, 2.9, .06), (1.79, 2.94, .70)), ((2.61, 2.9, .06), (2.65, 2.94, .70)))]; [ballon((1.92 + .27 * i, 3.1, .39), .125, f'bch{i}') for i in range(3)]
    _l = FAC._lampe; _l('gy_haut', 260, 4.2, (1, .93, .78), (0, 1.8, 4.7)); _l('gy_dev', 120, 3.0, (1, .95, .86), (-1.0, -2.8, 3.2), (54, 0, -12)); _l('gy_pan', 60, 1.8, (1, .92, .8), (.6, 2.2, 4.2), (42, 0, 10)); _l('gy_fen', 46, 2.6, (.82, .92, 1), (-3.2, 4.9, 3.7), (-72, 0, 0))
    return {'g': (-.62, 1.15, 0), 'd': (.40, 1.20, 0), 'dd': (1.15, 1.35, 0), 'panier': CERCLE, 'gradin': [(-3.1, 4.3, 0), (-2.4, 4.3, 0), (2.5, 4.3, 0), (3.2, 4.3, 0)]}


def lumiere(sc): FAC.lumiere(sc)


if __name__ == '__main__':   # contrôle : python decor_gymnase.py sortie_dir [pct]
    import sys
    from mathutils import Vector
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; out = sys.argv[1]; gymnase(sc); lumiere(sc); ballon((.0, 4.05, 2.95))
    r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = 720, 1280; r.resolution_percentage = int(sys.argv[2]) if len(sys.argv) > 2 else 50; c = sc.cycles; c.samples = 8; c.use_denoising = True; c.max_bounces = 4; c.diffuse_bounces = 2; r.image_settings.file_format = 'JPEG'
    for n, p, v, l in (('large', (.2, -2.6, 1.7), (0, 3, 2.05), 22), ('panier', (.7, 1.6, 2.0), (0, 4.3, 2.85), 26)):
        k = bpy.data.cameras.new(n); k.lens = l; k.sensor_fit = 'HORIZONTAL'; k.sensor_width = 24; o = NT.lier(bpy.data.objects.new(n, k)); o.location = p; o.rotation_euler = (Vector(v) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); sc.camera = o; r.filepath = f'{out}/gy_{n}.jpg'; bpy.ops.render.render(write_still=True)
