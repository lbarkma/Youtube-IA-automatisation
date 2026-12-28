"""Un quai de gare avec un vrai train à quai, porte ouverte et gens derrière les vitres (28/12), Shorts ET longues :

    import decor_quai as QU
    P = QU.quai(sc, 'soir', dest='LYON', heure='18:04')   # ou 'jour'
    QU.part(P, fps, t0, sens=1)        # le train démarre à t0 et sort de l'image (sens = 1 vers la droite) ; y accrocher aussi le passager : P['train'] est la racine
    QU.portes(P, fps, [(0, 1), (3.0, 0)])   # 1 = ouvertes, 0 = fermées
    QU.lumiere(sc, 'soir')
On filme vers +Y. 'g', 'c', 'd' : debout sur le quai ; 'porte' : debout dans l'entrée du wagon ; 'siege' : assis derrière la vitre, à gauche de la porte ; 'siege2' : à droite.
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

TMP = '/tmp/decor_quai'; ENCRE = '#2b2470'; R90 = math.pi / 2; YT = 2.45; PX = .95   # YT = flanc du train, PX = milieu de la porte


def _depart(dest, heure):
    os.makedirs(TMP, exist_ok=True); im = Image.new('RGB', (1200, 420), '#1f2a56'); d = ImageDraw.Draw(im); d.rectangle([0, 0, 1200, 120], fill='#3f6ad0'); d.text((40, 62), 'DÉPART', font=_font(84), fill='#ffffff', anchor='lm'); d.text((1160, 62), 'VOIE 2', font=_font(84), fill='#ffe27a', anchor='rm')
    d.text((40, 270), heure.replace(':', ' h '), font=_font(140), fill='#ffe27a', anchor='lm'); n = 140
    while d.textlength(dest, font=_font(n)) > 640: n -= 6
    d.text((1160, 270), dest, font=_font(n), fill='#ffffff', anchor='rm'); p = f'{TMP}/dep_{os.getpid()}.png'; im.save(p); return p


def _vue(soir):
    """La ville au loin derrière les voies."""
    os.makedirs(TMP, exist_ok=True); W, H = 2400, 900; a, b, c = (MP.rgb(x) for x in (('#27337e', '#7a5fb8', '#ff9a78') if soir else ('#6fc4f8', '#a9defa', '#fff0d0'))); t = np.linspace(0, 1, H)[:, None, None]; im = np.where(t < .6, a + (b - a) * t / .6, b + (c - b) * ((t - .6) / .4)); im = Image.fromarray((np.broadcast_to(im, (H, W, 3)) * 255).astype(np.uint8)); d = ImageDraw.Draw(im); r = np.random.default_rng(6)
    for k, (cols, h0) in enumerate(((('#5a58a8', '#6a62b4') if soir else ('#a8c8ea', '#b8d4f0'), 330), (('#3a3c86', '#474892') if soir else ('#e8b890', '#d8c8e8'), 210))):
        x = -20
        while x < W:
            w, h = int(r.integers(90, 190)), int(h0 + r.integers(-70, 110)); d.rectangle([x, H - h, x + w, H], fill=cols[int(r.integers(0, 2))])
            for u in range(x + 16, x + w - 22, 34):
                for v in range(H - h + 22, H - 20, 46):
                    if r.random() < (.5 if soir else .8): d.rectangle([u, v, u + 15, v + 22], fill='#ffd880' if soir else '#fff6e0')
            x += w + int(r.integers(-6, 14))
    p = f'{TMP}/vue_{int(soir)}_{os.getpid()}.png'; im.save(p); return p


def _siege(x, y, c, z=.25):
    m = uni(c, .85); boite('si_a', (x - .25, y - .22, z + .10), (x + .25, y + .22, z + .42), m, .06); boite('si_d', (x - .25, y + .16, z + .30), (x + .25, y + .30, z + 1.06), m, .06); boite('si_t', (x - .17, y + .145, z + .86), (x + .17, y + .185, z + 1.05), uni('#fff4e0', .8), .02)


def train(soir=True, L=9.0, coul='#f4f6ff', bande='#e8304a'):
    """Un wagon et demi, flanc vers nous, sol à .22. Toutes ses pièces suivent la racine rendue ; les deux battants coulissent."""
    avant = set(bpy.data.objects); co, bl, n, g, ja = uni(coul, .28, .05), uni(bande, .35), uni('#2a2448', .7), uni('#c8cee4', .25, .8), uni('#ffc62e', .4); y0, y1, zb, z1, z2, zt = YT, YT + 2.3, .08, 1.12, 2.02, 2.62; D = .62   # D = demi-porte
    vit = [(-2.55, -1.35), (-1.12, .08)] ; vit = [(PX - D - .30 - 1.32 * k - 1.12, PX - D - .30 - 1.32 * k) for k in range(5)] + [(PX + D + .30 + 1.32 * k, PX + D + .30 + 1.32 * k + 1.12) for k in range(5)]; x0, x1 = -L, L
    for a, b in ((x0, PX - D), (PX + D, x1)): boite('tr_b', (a, y0, zb), (b, y0 + .10, z1), co, .02); boite('tr_h', (a, y0, z2), (b, y0 + .10, zt), co, .02); boite('tr_r', (a, y0 - .008, .60), (b, y0 + .02, .86), bl, .004); boite('tr_r2', (a, y0 - .008, .50), (b, y0 + .02, .55), ja, .003); boite('tr_v', (a, y0 - .004, z1 - .05), (b, y0 + .02, z1), n, .004); boite('tr_v2', (a, y0 - .004, z2), (b, y0 + .02, z2 + .05), n, .004)
    boite('tr_hp', (PX - D, y0, 2.20), (PX + D, y0 + .10, zt), co, .02); boite('tr_hp2', (PX - .42, y0 - .012, 2.30), (PX + .42, y0 + .01, 2.46), uni('#1f2a56', .4), .01); B = sorted(vit); lim = [x0] + [v for ab in B for v in ab] + [x1]
    for a, b in zip(lim[::2], lim[1::2]):
        for u, v in ((a, min(b, PX - D)), (max(a, PX + D), b)):
            if v - u > .02: boite('tr_m', (u, y0, z1 - .02), (v, y0 + .10, z2 + .02), co, .015)
    for a, b in vit: [boite('tr_c', p, q, g, .010) for p, q in (((a - .03, y0 - .015, z1 - .01), (a + .025, y0 + .04, z2 + .01)), ((b - .025, y0 - .015, z1 - .01), (b + .03, y0 + .04, z2 + .01)), ((a, y0 - .015, z1 - .01), (b, y0 + .04, z1 + .04)), ((a, y0 - .015, z2 - .04), (b, y0 + .04, z2 + .01)))]
    # intérieur : plancher, paroi du fond avec vitres sur la nuit, plafond lumineux, sièges
    boite('ti_s', (x0, y0 + .06, .10), (x1, y1, .22), uni('#7a86c0', .8), 0); boite('ti_f', (x0, y1 - .05, .2), (x1, y1, zt), uni('#ffe2b8', .8), 0); boite('ti_p', (x0, y0, 2.50), (x1, y1, zt), uni('#fff2d8', .9, 0, .5), 0); boite('ti_l', (x0, y0 + 1.0, 2.475), (x1, y0 + 1.25, 2.505), uni('#fff6e0', .4, 0, 3.2), 0)
    [(boite('ti_v', (a + .05, y1 - .07, 1.18), (b - .05, y1 - .045, 1.95), uni('#3a4aa0' if soir else '#a9defa', .3, 0, .6), .01), _siege((a + b) / 2, y0 + .80, '#3f7ac8')) for a, b in vit]; boite('ti_b', (x0, y0 + 1.7, 2.12), (x1, y1, 2.17), g, .01); r = np.random.default_rng(4)
    [boite('ti_va', (x, y0 + 1.75, 2.17), (x + r.uniform(.3, .5), y1 - .08, 2.40), uni(('#e8503a', '#4fb4a8', '#ffc62e', '#8a5ad0')[r.integers(0, 4)], .7), .04) for x in np.arange(x0 + .3, x1 - .6, .9)]; [tuyau('ti_bar', [(PX + s * .50, y0 + .22, .22), (PX + s * .50, y0 + .22, 2.45)], .018, ja) for s in (-1, 1)]
    profil('tr_t', [(x0, zt - .02), (x1, zt - .02), (x1, zt + .30), (x0, zt + .30)], y0 + .05, y1, uni('#b8c0dc', .5, .2), .09, 3); boite('tr_bas', (x0, y0 + .10, -.45), (x1, y1, .10), n, .02); boite('tr_mar', (PX - D, y0 - .16, .03), (PX + D, y0 + .08, .09), g, .012); [boite('tr_mj', (PX - D, y0 - .165, .085), (PX + D, y0 - .125, .098), ja, .003)]
    if soir: FAC._lampe('ti_l1', 40, 1.2, (1, .86, .60), (PX, y0 + .8, 2.42)); FAC._lampe('ti_l2', 48, 1.6, (1, .86, .60), (PX - 1.9, y0 + .65, 2.42)); FAC._lampe('ti_l3', 40, 1.6, (1, .86, .60), (PX + 1.9, y0 + .65, 2.42))
    else: FAC._lampe('ti_l1', 34, 1.6, (1, .95, .85), (PX - .9, y0 + .7, 2.42)); FAC._lampe('ti_l3', 34, 1.6, (1, .95, .85), (PX + 1.9, y0 + .7, 2.42))
    bat = []   # battants : vitre haute, bas rouge ; ouverts, ils passent devant le flanc
    for s in (-1, 1):
        a, b = (PX - D, PX) if s < 0 else (PX, PX + D); L_ = [boite('ba_b', (a + .004, y0 - .040, .10), (b - .004, y0 - .012, 1.08), bl, .012), boite('ba_h', (a + .004, y0 - .040, 2.06), (b - .004, y0 - .012, 2.22), bl, .012)] + [boite('ba_m', (u, y0 - .040, 1.05), (u + .09, y0 - .012, 2.10), bl, .012) for u in (a + .004, b - .094)] + [boite('ba_j', ((b if s < 0 else a) - .012, y0 - .046, .10), ((b if s < 0 else a) + .012, y0 - .010, 2.22), n, .004), boite('ba_p', ((a + .42 if s < 0 else a + .12), y0 - .062, .98), ((a + .50 if s < 0 else a + .20), y0 - .036, 1.03), ja, .008)]
        e = NT.lier(bpy.data.objects.new(f'battant{s}', None)); [setattr(o, 'parent', e) for o in L_]; bat.append((e, s))
    ra = NT.lier(bpy.data.objects.new('train', None))
    for o in set(bpy.data.objects) - avant - {ra}:
        if o.parent is None: o.parent = ra
    return ra, bat


def portes(P, fps, cles, dure=.55):
    """cles = [(seconde, 1 ouverte | 0 fermée)] : le mouvement commence à cette seconde."""
    for e, s in P['battants']:
        v = cles[0][1]; e.location.x = s * .60 * v; e.keyframe_insert('location', index=0, frame=0)
        for t, w in cles[1:]: e.location.x = s * .60 * v; e.keyframe_insert('location', index=0, frame=round(t * fps) + 1); v = w; e.location.x = s * .60 * v; e.keyframe_insert('location', index=0, frame=round((t + dure) * fps))


def part(P, fps, t0, sens=1, dure=4.0, dist=20):
    """Départ doux puis de plus en plus vite. Rend x(t), pour déplacer un passager avec s.placer."""
    x = lambda t: sens * dist * max(0, min(1, (t - t0) / dure)) ** 2.2
    for k in range(int(dure * fps) + 1): P['train'].location.x = x(t0 + k / fps); P['train'].keyframe_insert('location', index=0, frame=round(t0 * fps) + k)
    return x


def quai(sc, moment='soir', dest='LYON', heure='18:04', train_=True, panneau_x=0):
    soir = moment == 'soir'; X = 11; cr, ja, ble, enc = uni('#fff4de', .5), uni('#ffc62e', .35), uni('#2f5fc8', .35, .2), uni('#3a3478', .45); os.makedirs(TMP, exist_ok=True)
    boite('qu', (-X, -6, -.8), (X, YT - .22, 0), MP.matiere('dalles', '#d8b8a0' if soir else '#ffdcb4', .9), .02); boite('qu_j', (-X, YT - .72, -.01), (X, YT - .52, .010), ja, .003); boite('qu_b', (-X, YT - .34, -.02), (X, YT - .215, .012), cr, .004); [boule('qu_c', (x, YT - .62, .010), .020, uni('#e0a010', .5), (1, 1, .5), 8) for x in np.arange(-5, 5, .13)]
    boite('vo', (-40, YT - .22, -1.0), (40, YT + 7, -.80), MP.matiere('gravier', '#a8a0b8' if soir else None, 1.0), 0); [boite('vo_r', (-40, y - .04, -.72), (40, y + .04, -.62), uni('#8a94b8', .25, .8), .005) for y in (YT + .45, YT + 1.75, YT + 4.0, YT + 5.3)]; [boite('vo_t', (x, y, -.80), (x + .24, y + 1.9, -.72), uni('#a8663a', .8), .01) for y in (YT + .15, YT + 3.7) for x in np.arange(-14, 14, .75)]
    boite('mu', (-30, YT + 6.6, -.8), (30, YT + 6.9, .75), MP.matiere('moellons', '#c0a0b0' if soir else '#ffd0a0', .8), .03); [NT.buisson(f'bu{i}', (x, YT + 7.4, .3), .7 + .2 * (i % 3), graine=i + 1) for i, x in enumerate(np.arange(-9, 10, 2.1))]; image('ville', _vue(soir), 48, 18, (0, YT + 24, 7.6), (R90, 0, 0), emit=1.0 if soir else .9)
    # auvent : poteaux, voûtes, toit rayé, lampes rondes
    for x in (-6.9, -2.3, 2.75, 7.4): cylindre('po', (x, -.55, 0), .085, .070, 3.7, ble, 20, .01); cylindre('po_b', (x, -.55, 0), .17, .11, .34, ble, 20, .02); boule('po_o', (x, -.55, 3.52), .13, ja, seg=16); boite('po_p', (x - .05, -5.5, 3.72), (x + .05, 1.55, 3.88), ble, .01); [tuyau('po_v', [(x, -.55 + s * (.07 + 1.0 * u), 2.8 + .94 * math.sin(u * R90)) for u in np.linspace(0, 1, 9)], .030, ble, 8) for s in (-1, 1)]
    for i, x in enumerate(np.arange(-X, X, .8)): boite('to', (x, -5.6, 3.90), (x + .8, 1.55, 3.96), uni('#ffb878' if i % 2 else '#fff0d4', .6, 0, .10 if soir else .30), 0)
    boite('to_g', (-X, 1.50, 3.74), (X, 1.66, 4.02), cr, .02); [boite('to_d', (x, 1.60, 3.58), (x + .20, 1.655, 3.80), bl if i % 2 else cr, .03) for bl in [uni('#e8304a', .4)] for i, x in enumerate(np.arange(-X, X, .23))]
    for x in (-4.6, 0.42, 5.0):
        tuyau('la_f', [(x, .75, 3.3), (x, .75, 3.9)], .012, enc, 6); cylindre('la_c', (x, .75, 3.16), .21, .06, .17, ble, 28, .01); boule('la', (x, .75, 3.15), .095, uni('#fff0c0', .3, 0, 7 if soir else 3), seg=16)
        if soir: FAC._lampe('la_l', 62, .3, (1, .80, .48), (x, .65, 2.98), genre='POINT')
    # panneau du départ, pendule, banc, valise, distributeur
    dx = panneau_x; boite('dp', (-1.52 + dx, .95, 2.52), (-.02 + dx, 1.05, 3.08), enc, .03); image('dp_i', _depart(dest, heure), 1.42, .497, (-.77 + dx, .943, 2.80), (R90, 0, 0), emit=.8); [tuyau('dp_f', [(x + dx, 1.0, 3.05), (x + dx, 1.0, 3.9)], .012, enc, 6) for x in (-1.32, -.22)]
    h, m = (int(v) for v in heure.split(':')); im = Image.new('RGB', (500, 500), '#fffdf2'); d = ImageDraw.Draw(im); [d.line([250 + r * math.sin(a), 250 - r * math.cos(a), 250 + 228 * math.sin(a), 250 - 228 * math.cos(a)], fill=ENCRE, width=18 if i % 3 == 0 else 9) for i in range(12) for a in [i * math.pi / 6] for r in [178 if i % 3 == 0 else 200]]; [d.line([250, 250, 250 + l * math.sin(a), 250 - l * math.cos(a)], fill=c, width=w) for a, l, w, c in (((h % 12 + m / 60) * math.pi / 6, 125, 26, ENCRE), (m * math.pi / 30, 185, 16, '#e8203a'))]; im.save(f'{TMP}/pend.png')
    cylindre('pe', (.98, 1.05, 2.86), .32, .32, .10, ja, 40, .02, (0, -1, 0)); image('pe_i', f'{TMP}/pend.png', .54, .54, (.98, .942, 2.86), (R90, 0, 0), emit=.5, rond=True); tuyau('pe_f', [(.98, 1.0, 3.1), (.98, 1.0, 3.9)], .014, enc, 6)
    bo = MP.matiere('planches', '#e0853a', .4, (0, 90, 0))
    for bx in (-3.6, 4.6): [boite('bc', (bx - .75, -.15 + .14 * i, .44), (bx + .75, -.03 + .14 * i, .48), bo, .012) for i in range(3)]; [boite('bcd', (bx - .75, .30 + .03 * i, .62 + .16 * i), (bx + .75, .33 + .03 * i, .74 + .16 * i), bo, .012) for i in range(2)]; [boite('bcp', (bx + s * .6 - .03, -.12, 0), (bx + s * .6 + .03, .30, .44), ble, .01) for s in (-1, 1)]
    P = {'g': (-.75, 1.25, 0), 'c': (0, 1.2, 0), 'd': (.95, 1.25, 0), 'porte': (PX, YT + .42, .22), 'siege': (PX - 1.48, YT + .62, .18), 'siege2': (PX + 1.48, YT + .62, .18)}
    if train_: P['train'], P['battants'] = train(soir); [setattr(e.location, 'x', s * .60) for e, s in P['battants']]
    if soir: FAC._lampe('q_d', 125, 3.2, (1, .86, .76), (-1.2, -3.4, 3.2), (58, 0, -14)); FAC._lampe('q_b', 60, 4.0, (.62, .70, 1), (2.6, -1.0, 3.5), (30, 0, 20))
    else: NT.soleil(sc, -30, 46, 3.6); FAC._lampe('q_d', 150, 3.5, (1, .95, .88), (-1.2, -3.6, 3.2), (58, 0, -14))
    return P


def valise(pos, coul='#ff6fa0', rot=0.0):
    e = NT.lier(bpy.data.objects.new('valise', None)); g, n = uni('#c8cee4', .25, .8), uni('#2a2448', .7)
    for o in [boite('va', (-.19, -.12, .06), (.19, .12, .62), uni(coul, .4), .045, seg=3)] + [boite('va_r', (x - .012, -.128, .12), (x + .012, .128, .56), uni('#ffffff', .4), .004) for x in (-.09, .09)] + [tuyau('va_p', [(-.09, .08, .60), (-.09, .08, .98), (.09, .08, .98), (.09, .08, .60)], .012, g)] + [cylindre('va_ro', (x - .02, y, .035), .035, .035, .04, n, 16, .005, (1, 0, 0)) for x in (-.14, .14) for y in (-.08, .08)]: o.parent = e
    e.location = pos; e.rotation_euler.z = rot; return e


def lumiere(sc, moment='soir'):
    FAC.lumiere(sc, moment)
    if moment != 'soir': NT.ciel(sc, 'jour', force=.8)


if __name__ == '__main__':   # contrôle : python decor_quai.py sortie_dir pct soir|jour
    import sys
    from mathutils import Vector
    out, q = sys.argv[1], sys.argv[3]; os.makedirs(out, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; P = quai(sc, q); valise((.42, 1.35, 0)); lumiere(sc, q); [cylindre('perso', P[k], .2, .16, 1.7, uni(c, .7), 24, .05) for k, c in (('siege', '#ff6fa0'), ('porte', '#8a5ad0'))]
    V = [('large', (-.1, -3.3, 1.55), (.1, 2.4, 1.7), 24, 0), ('porte', (.55, -.7, 1.45), (.95, 2.6, 1.4), 24, 0), ('vitre', (-.45, .2, 1.5), (-.53, 2.6, 1.5), 24, 0), ('quai', (-1.6, -1.6, 1.5), (1.6, 2.6, 1.5), 22, 0), ('part', (-.1, -2.4, 1.55), (.1, 2.4, 1.7), 24, 11)]
    r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = 720, 1280; r.resolution_percentage = int(sys.argv[2]); c = sc.cycles; c.samples = 8; c.use_denoising = True; c.max_bounces = 4; c.diffuse_bounces = 2; r.image_settings.file_format = 'JPEG'
    for n, p, v, l, x in V:
        ca = bpy.data.objects.new(n, bpy.data.cameras.new(n)); sc.collection.objects.link(ca); ca.location = p; ca.rotation_euler = (Vector(v) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); ca.data.lens = l; ca.data.sensor_fit = 'HORIZONTAL'; ca.data.sensor_width = 24; sc.camera = ca; P['train'].location.x = x; r.filepath = f'{out}/{q}_{n}.jpg'; bpy.ops.render.render(write_still=True)
