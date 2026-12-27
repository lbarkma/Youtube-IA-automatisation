"""Chez Papi (27/12), Shorts ET longues :

    import decor_papi as DP
    P = DP.salon(sc)                    # fauteuil, mur de dix photos, horloge, lampadaire, porte d'entrée à droite
    P['photos'][3] est une prise de matière : 1 = la photo est là, 0 = elle s'est effacée → DP.efface(P, fps, 3, t0, 0) / DP.efface(P, fps, 3, t1, 1)
    P = DP.salon(sc, ouverte=True)      # la même porte, ouverte sur la rue enneigée du soir
    P = DP.etang(sc)                    # le souvenir : l'étang en été, le ponton, le vélo rouge
    DP.lumiere(sc, 'salon'|'etang')
On filme vers +Y. P['fauteuil'] : pieds du perso assis ; 'g', 'd' : debout de chaque côté ; 'porte' : celui qui arrive.
"""
import math, os

import bpy
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import decor_fac as FAC
import matieres_peintes as MP
import nature_toi as NT
from decor_hall_gare import _font, image
from decor_maison_campagne import boite, cylindre, pot, tuyau, uni
from decor_salon_noel import _dehors, boule

TMP = '/tmp/decor_papi'; ENCRE = '#2b2470'; R90 = math.pi / 2
PW, PH = 560, 460


def _garde(im, p):
    """Écrit l'image d'un coup : deux rendus lancés ensemble ne lisent jamais un fichier à moitié écrit."""
    q = f'{p}.{os.getpid()}.png'; im.save(q); os.replace(q, p); return p


def _bonhomme(d, x, y, k, coul, papi=False, bras=((-1, .35), (1, .35)), rire=True):
    """Petit perso de photo : pieds en (x, y), taille k (1 = 300 px)."""
    e = dict(fill=ENCRE, width=max(5, int(9 * k))); b = y - 78 * k; h = b - 112 * k
    for s in (-1, 1): d.line([x + s * 18 * k, b, x + s * 24 * k, y], fill='#3a5088' if not papi else '#6a5a4a', width=int(26 * k))
    for s, m in bras: d.line([x + s * 34 * k, h + 26 * k, x + s * 86 * k, h + (26 + 150 * (m - .35)) * k], fill=ENCRE, width=int(26 * k)); d.line([x + s * 34 * k, h + 26 * k, x + s * 84 * k, h + (26 + 148 * (m - .35)) * k], fill=coul, width=int(15 * k))
    d.rounded_rectangle([x - 40 * k, h, x + 40 * k, b + 8 * k], 18 * k, fill=coul, outline=ENCRE, width=int(8 * k)); r = 66 * k; cy = h - 48 * k
    d.ellipse([x - r, cy - r, x + r, cy + r], fill='#ffffff', outline=ENCRE, width=int(8 * k))
    if papi: [d.ellipse([x + s * r - 20 * k, cy - 46 * k, x + s * r + 20 * k, cy + 22 * k], fill='#e2e2ea', outline=ENCRE, width=int(7 * k)) for s in (-1, 1)]; [d.line([x + q * k, cy - r, x + 1.8 * q * k, cy - r - 20 * k], fill=ENCRE, width=max(3, int(6 * k))) for q in (-12, 2, 14)]
    else: d.chord([x - r - 3 * k, cy - r - 6 * k, x + r + 3 * k, cy + r * .7], 184, 356, fill='#3a2416', outline=ENCRE, width=int(7 * k))
    for s in (-1, 1): d.ellipse([x + s * 24 * k - 7 * k, cy + 2 * k, x + s * 24 * k + 7 * k, cy + 18 * k], fill=ENCRE)
    if papi:
        [d.ellipse([x + s * 24 * k - 19 * k, cy - 8 * k, x + s * 24 * k + 19 * k, cy + 28 * k], outline=ENCRE, width=int(5 * k)) for s in (-1, 1)]; d.ellipse([x - 30 * k, cy + 26 * k, x + 30 * k, cy + 44 * k], fill='#e2e2ea', outline=ENCRE, width=int(4 * k))
    else: d.chord([x - 24 * k, cy + 10 * k, x + 24 * k, cy + 48 * k], 0, 180, fill='#e8203a' if rire else '#ffffff', outline=ENCRE, width=int(5 * k))


def _velo(d, x, y, k, c='#e8203a'):
    for s in (-1, 1): d.ellipse([x + s * 70 * k - 44 * k, y - 88 * k, x + s * 70 * k + 44 * k, y], outline=ENCRE, width=int(10 * k))
    for a in (((-70, -44), (-20, -110)), ((-20, -110), (50, -110)), ((50, -110), (0, -44)), ((0, -44), (-70, -44)), ((-20, -110), (0, -44)), ((50, -110), (70, -44)), ((50, -110), (46, -140)), ((-20, -110), (-26, -128))): d.line([x + a[0][0] * k, y + a[0][1] * k, x + a[1][0] * k, y + a[1][1] * k], fill=c, width=int(13 * k))
    d.line([x - 46 * k, y - 130 * k, x - 6 * k, y - 130 * k], fill=ENCRE, width=int(14 * k)); d.line([x + 26 * k, y - 142 * k, x + 62 * k, y - 142 * k], fill=ENCRE, width=int(12 * k))


def photo(k):
    """Dix souvenirs dessinés : Papi (cheveux blancs, lunettes) et toi petit (sweat vert)."""
    W, H = PW, PH; os.makedirs(TMP, exist_ok=True); p = f'{TMP}/photo{k}.png'; im = Image.new('RGB', (W, H), '#bfe6ff'); d = ImageDraw.Draw(im); V, B = '#2f9e4a', '#5a7ac8'; sol = lambda c, z=.72: d.rectangle([0, H * z, W, H], fill=c)
    toi = lambda x, y, q=.9, **o: _bonhomme(d, x, y, q, V, **o); pa = lambda x, y, q=1.25, **o: _bonhomme(d, x, y, q, B, True, **o)
    if k == 0: sol('#7fce6a'); _velo(d, 380, 425, 1.0); toi(255, 430, bras=((-1, .1), (1, .1))); pa(110, 440)
    if k == 1: sol('#7fce6a', .55); d.ellipse([230, 300, 700, 480], fill='#4fb4e8', outline='#ffffff', width=8); pa(110, 410); toi(225, 400); d.line([285, 280, 430, 170], fill='#8a5230', width=9); d.line([430, 170, 430, 370], fill='#ffffff', width=4); d.ellipse([420, 366, 440, 386], fill='#e8203a')
    if k == 2: sol('#7fce6a', .5); d.ellipse([60, 290, 520, 500], fill='#4fb4e8', outline='#ffffff', width=8); [d.ellipse([290 + 150 * math.cos(a) - 18, 330 - 150 * abs(math.sin(a)) - 24, 290 + 150 * math.cos(a) + 18, 330 - 150 * abs(math.sin(a)) + 18], fill='#ffffff', outline='#3f8cff', width=5) for a in np.linspace(.2, 2.94, 8)]; toi(290, 470, 1.1, bras=((-1, -.4), (1, -.4))); d.chord([170, 350, 410, 520], 0, 360, fill='#4fb4e8')
    if k == 2: [d.ellipse(b, fill=c, outline=ENCRE, width=6) for b, c in (((240, 92, 340, 150), '#5ccc3a'), ((250, 66, 286, 104), '#5ccc3a'), ((294, 66, 330, 104), '#5ccc3a'))]; [d.ellipse([x, 78, x + 12, 92], fill=ENCRE) for x in (262, 306)]   # la grenouille sur la tête
    if k == 3: d.rectangle([0, 0, W, H], fill='#ffd0dc'); pa(150, 440); toi(420, 450, 1.0); d.rectangle([215, 330, 355, 460], fill='#fff6e4', outline=ENCRE, width=8); d.rectangle([215, 330, 355, 366], fill='#ff5a8a', outline=ENCRE, width=8); [(d.line([x, 330, x, 290], fill='#3f8cff', width=9), d.ellipse([x - 9, 266, x + 9, 294], fill='#ffb02e')) for x in (245, 285, 325)]
    if k == 4: d.rectangle([0, 0, W, H], fill='#8f9ae8'); sol('#ffffff', .68); [d.ellipse([x, y, x + 12, y + 12], fill='#ffffff') for x, y in ((40, 60), (150, 30), (300, 70), (430, 40), (520, 120), (90, 160))]; d.ellipse([290, 280, 430, 420], fill='#ffffff', outline=ENCRE, width=8); d.ellipse([312, 180, 408, 284], fill='#ffffff', outline=ENCRE, width=8); d.polygon([(360, 230), (420, 244), (360, 252)], fill='#ff8a1e'); pa(130, 440); toi(490, 445, .85)
    if k == 5: sol('#5cae2e', .62); pa(120, 440); toi(420, 440, 1.0, bras=((-1, -.3), (1, -.3))); d.ellipse([240, 372, 306, 438], fill='#ffffff', outline=ENCRE, width=8); d.ellipse([262, 394, 284, 416], fill=ENCRE)
    if k == 6: sol('#7fce6a', .8); d.rectangle([240, 200, 310, 400], fill='#8a5230', outline=ENCRE, width=8); d.ellipse([90, -60, 470, 250], fill='#4fae52', outline=ENCRE, width=8); d.rectangle([180, 110, 370, 240], fill='#d89a5a', outline=ENCRE, width=8); toi(275, 236, .62); pa(110, 445, 1.1)
    if k == 7: d.rectangle([0, 0, W, H], fill='#ffe08a'); pa(180, 445, 1.3, bras=((-1, .35), (1, -.1))); toi(488, 450, .95); d.line([292, 250, 340, 236], fill=ENCRE, width=14); d.ellipse([318, 216, 420, 246], fill='#4a4468'); d.ellipse([320, 90, 420, 126], fill='#ffc86a', outline=ENCRE, width=7)
    if k == 8: sol('#ffe0a0', .62); d.rectangle([0, H * .45, W, H * .62], fill='#3f9ae8'); d.ellipse([430, 30, 510, 110], fill='#ffd23a'); pa(130, 440); toi(420, 445, 1.0); d.polygon([(220, 430), (240, 350), (320, 350), (340, 430)], fill='#ffb85a', outline=ENCRE); d.line([280, 350, 280, 300], fill=ENCRE, width=7); d.polygon([(280, 300), (320, 314), (280, 328)], fill='#e8203a')
    if k == 9: d.rectangle([0, 0, W, H], fill='#d8c8ff'); d.rounded_rectangle([110, 140, 450, 470], 60, fill='#b8404a', outline=ENCRE, width=9); pa(280, 480, 1.35); toi(350, 440, .62)
    return _garde(im, p)


def _fantome(p):
    """La photo effacée : papier pâle, à peine une trace."""
    q = p.replace('.png', '_f.png'); im = Image.open(p).convert('L').filter(ImageFilter.GaussianBlur(9)); a = np.asarray(im, float); a = 226 + (a - a.mean()) * .07; return _garde(Image.fromarray(np.stack([a, a * .985, a * .95], -1).clip(0, 255).astype(np.uint8)), q)


def _cadre(i, k, x, z, w, y, inc):
    p = photo(k); h = w * PH / PW; r = NT.lier(bpy.data.objects.new(f'cadre{i}', None)); r.location = (x, y, z); c = ('#8a4e28', '#c8902a', '#3a5a8a', '#a83a4a', '#4a8a5a')[i % 5]
    L = [boite('cadre_b', (-w / 2 - .035, -.030, -h / 2 - .035), (w / 2 + .035, -.002, h / 2 + .035), uni(c, .45), .010), image(f'photo{i}', p, w, h, (0, -.036, 0), (R90, 0, 0), emit=.18)]
    for o in L: o.parent = r
    r.rotation_euler.y = inc; nt = L[1].data.materials[0].node_tree; b = nt.nodes['Principled BSDF']; t = next(n for n in nt.nodes if n.type == 'TEX_IMAGE'); t2 = nt.nodes.new('ShaderNodeTexImage'); t2.image = bpy.data.images.load(_fantome(p)); m = nt.nodes.new('ShaderNodeMix'); m.data_type = 'RGBA'
    f = m.inputs[0]; f.default_value = 1.0; nt.links.new(t2.outputs[0], m.inputs[6]); nt.links.new(t.outputs[0], m.inputs[7])
    for n in ('Base Color', 'Emission Color'): nt.links.new(m.outputs[2], b.inputs[n])
    return f


PLACES = ((-1.62, 2.18, .38, -.03), (-1.10, 2.28, .42, .02), (-1.58, 1.74, .42, .03), (-1.06, 1.80, .36, -.02), (-.58, 2.20, .36, -.04), (-.02, 2.34, .40, .02), (.54, 2.22, .38, .03), (.98, 2.32, .34, -.03), (.92, 1.86, .40, .02), (-.60, 1.78, .34, .03))   # x, z, largeur, inclinaison


def efface(P, fps, i, t, v, dure=.35):
    """La photo i s'efface (v=0) ou revient (v=1) à l'instant t."""
    f = P['photos'][i]; a = int(round(t * fps)) + 1; f.default_value = 1 - v; f.keyframe_insert('default_value', frame=a); f.default_value = v; f.keyframe_insert('default_value', frame=a + max(1, int(dure * fps)))


def salon(sc, ouverte=False, heure=(19, 50)):
    X, Y, H = 2.45, 2.7, 2.8; os.makedirs(TMP, exist_ok=True); cr = uni('#fff3dc', .55); bo = MP.matiere('planches', '#8a4e2c', .45, (0, 90, 0)); lam = MP.matiere('planches', '#a8623a', .42, (0, 90, 0)); mur = uni('#f0cc78', .9); raie = uni('#f6da98', .9); or_ = uni('#ffc62e', .25, .7, .1); ro = uni('#b8404a', .85); ro2 = uni('#d05a62', .85)
    boite('sol', (-X, -4, -.1), (X, Y, 0), MP.matiere('planches', '#b8743e', .7), 0); boite('mur_f', (-X, Y, 0), (X, Y + .2, H), mur, 0); [boite('mur_c', (s * X - .1, -4, 0), (s * X + .1, Y, H), mur, 0) for s in (-1, 1)]; boite('plaf', (-X, -4, H), (X, Y, H + .1), uni('#fff0d8', .9), 0)
    [boite('raie', (x - .055, Y - .004, .9), (x + .055, Y, H), raie, 0) for x in np.arange(-X + .16, X, .34)]
    [(boite('lambris', (x0, Y - .03, 0), (x1, Y, .92), lam, .004), boite('cimaise', (x0, Y - .07, .92), (x1, Y, .99), bo, .012), boite('plinthe', (x0, Y - .05, 0), (x1, Y, .12), bo, .01)) for x0, x1 in ((-X, 1.33), (2.31, X))]; boite('corn', (-X, Y - .07, H - .12), (X, Y, H), bo, .015);
    [boite('poutre', (-X, y - .08, H - .13), (X, y + .08, H + .02), bo, .02) for y in (-.9, .1, 1.1, 2.1)]
    ph = [_cadre(i, i, x, z, w, Y - .005, inc) for i, (x, z, w, inc) in enumerate(PLACES)]
    # le fauteuil rouge : dossier, oreilles, accoudoirs, coussin ; plaid sur l'accoudoir
    fx, fy = 0, 1.95; boite('faut_d', (fx - .52, fy + .10, .20), (fx + .52, fy + .36, 1.42), ro, .11, seg=5); boite('faut_a', (fx - .54, fy - .42, .12), (fx + .54, fy + .20, .46), ro, .07, seg=4); boite('faut_c', (fx - .38, fy - .46, .42), (fx + .38, fy + .14, .56), ro2, .06, seg=4)
    for s in (-1, 1): boite('faut_b', (fx + s * .50 - .12, fy - .44, .14), (fx + s * .50 + .12, fy + .22, .74), ro, .09, seg=5); boite('faut_o', (fx + s * .49 - .09, fy - .06, .74), (fx + s * .49 + .09, fy + .30, 1.34), ro, .08, seg=5); cylindre('faut_p', (fx + s * .44, fy - .34, 0), .03, .045, .14, bo, 16, .004)
    [boule('capiton', (fx + dx, fy + .095, z), .022, or_, seg=12) for z in (.80, 1.02, 1.24) for dx in ((-.24, 0, .24) if z != 1.02 else (-.12, .12))]
    [boite('plaid', (.385, fy - .43 + .13 * i, .735), (.625, fy - .43 + .13 * (i + 1), .765), uni(('#3f7ac8', '#fff3dc')[i % 2], .95), .008) for i in range(4)]; [boite('plaid_t', (.615, fy - .43 + .13 * i, .42), (.640, fy - .43 + .13 * (i + 1), .75), uni(('#3f7ac8', '#fff3dc')[i % 2], .95), .006) for i in range(4)]
    # lampadaire à gauche, guéridon à droite (tasse, lunettes), tapis
    cylindre('lamp_s', (-1.02, 2.10, 0), .17, .15, .04, bo, 30, .01); cylindre('lamp_t', (-1.02, 2.10, .03), .018, .018, 1.36, or_, 14); cylindre('lamp_a', (-1.02, 2.10, 1.34), .24, .14, .27, uni('#ffe2a0', .6, 0, 1.5), 36, .006)
    cylindre('gue', (.96, 1.92, .54), .27, .27, .04, bo, 40, .01); cylindre('gue_p', (.96, 1.92, 0), .035, .03, .55, bo, 18); cylindre('gue_s', (.96, 1.92, 0), .18, .06, .06, bo, 30, .01); cylindre('tasse', (.90, 1.84, .58), .05, .058, .09, uni('#3f8cff', .3), 26, .006); cylindre('the', (.90, 1.84, .665), .048, .048, .004, uni('#a85a1e', .2), 24); pot('plante', (1.06, 2.00, .58), .07, .10, ('#ff8a3a', '#ffc62e', '#e8503a'), 5, '#fff3dc')
    cylindre('tapis', (0, 1.25, 0), 1.35, 1.35, .012, uni('#3f7a6a', .95), 72, .004); cylindre('tapis_i', (0, 1.25, .012), 1.18, 1.18, .004, uni('#f6da98', .95), 72, .001); cylindre('tapis_j', (0, 1.25, .016), 1.00, 1.00, .004, uni('#c85a4a', .95), 72, .001)
    # commode et vieille radio à gauche
    boite('com', (-2.35, 2.22, 0), (-1.38, 2.66, .80), bo, .015); [(boite('com_t', (-2.29, 2.20, .10 + .23 * j), (-1.44, 2.23, .29 + .23 * j), lam, .010), [boule('com_b', (x, 2.185, .195 + .23 * j), .022, or_) for x in (-2.08, -1.65)]) for j in range(3)]
    boite('radio', (-2.12, 2.36, .80), (-1.62, 2.58, 1.10), uni('#d8803a', .5), .05, seg=4); boite('radio_g', (-2.06, 2.345, .86), (-1.84, 2.362, 1.04), uni('#fff0c8', .7), .01); [boite('radio_l', (-2.05, 2.338, .875 + .03 * i), (-1.85, 2.348, .885 + .03 * i), uni('#8a4e28'), .002) for i in range(6)]; [cylindre('radio_b', (x, 2.36, .93), .03, .03, .025, or_, 20, .004, (0, -1, 0)) for x in (-1.76, -1.68)]
    # horloge
    hx, hz = 1.42, 2.44; cylindre('horl_b', (hx - .02, Y - .03, hz), .16, .16, .025, bo, 40, .006, (0, -1, 0)); cylindre('horl', (hx - .02, Y - .05, hz), .13, .13, .015, uni('#fff8ea', .5), 40, .003, (0, -1, 0)); h, mi = heure
    [tuyau('horl_m', [(hx - .02 + q * math.sin(j * math.pi / 6), Y - .064, hz + q * math.cos(j * math.pi / 6)) for q in ((.100 if j % 3 else .088), .118)], .005 if j % 3 else .008, uni(ENCRE), 6) for j in range(12)]
    [tuyau('aig', [(hx - .02, Y - .072, hz), (hx - .02 + l * math.sin(math.radians(g)), Y - .072, hz + l * math.cos(math.radians(g)))], .008, uni(ENCRE), 8) for l, g in ((.065, (h % 12 + mi / 60) * 30), (.10, mi * 6))]
    # porte d'entrée à droite
    a, b = 1.42, 2.22; [boite('porte_c', p, q, cr, .015) for p, q in (((a - .10, Y - .10, 0), (a, Y, 2.18)), ((b, Y - .10, 0), (b + .10, Y, 2.18)), ((a - .10, Y - .10, 2.08), (b + .10, Y, 2.20)))]
    g = NT.lier(bpy.data.objects.new('gond', None)); g.location = (b, Y - .05, 0); bpy.context.view_layer.update(); vt = uni('#2f8a7a', .45)
    L = [boite('porte', (a, Y - .06, .02), (b, Y - .02, 2.08), vt, .012)] + [boite('porte_p', (x0, Y - .078, z0), (x1, Y - .055, z1), uni('#48a896', .45), .014) for x0, x1 in ((a + .08, (a + b) / 2 - .04), ((a + b) / 2 + .04, b - .08)) for z0, z1 in ((.18, .86), (1.14, 1.90))] + [boule('poignee', (a + .08, Y - .12, 1.02), .04, or_)]
    for o in L: o.parent = g; o.matrix_parent_inverse = g.matrix_world.inverted()
    if ouverte:
        im = Image.open(_dehors(TMP + '/dehors.png')).convert('RGB').crop((330, 0, 830, 1200)); Image.blend(im, Image.new('RGB', im.size, '#5a5fc0'), .18).save(TMP + '/rue.png'); image('dehors', TMP + '/rue.png', b - a, 2.06, ((a + b) / 2, Y - .012, 1.05), (R90, 0, 0), emit=.55); g.rotation_euler.z = math.radians(80)
        FAC._lampe('pa_dehors', 7, .8, (.72, .82, 1), ((a + b) / 2, Y - .5, 2.2), (40, 0, 0))
    FAC._lampe('pa_haut', 62, 2.2, (1, .86, .62), (0, .8, H - .1)); FAC._lampe('pa_dev', 84, 2.6, (1, .93, .82), (-.8, -2.6, 2.4), (58, 0, -12)); FAC._lampe('pa_abat', 14, .12, (1, .76, .42), (-1.02, 2.10, 1.55), genre='POINT')
    return {'photos': ph, 'fauteuil': (0, 1.42, 0), 'g': (-.62, 1.10, 0), 'd': (.66, 1.10, 0), 'porte': ((a + b) / 2, 2.25, 0)}


def velo(pos, rot=0.0, k=1.0, coul='#e8203a'):
    """Vélo d'enfant en volume, debout, roues le long de X. Renvoie sa racine (à coucher avec rotation_euler.x)."""
    r = NT.lier(bpy.data.objects.new('velo', None)); n, m, g = uni('#2a2440', .7), uni(coul, .3, .1), uni('#d8dcec', .3, .7); L = []; c = lambda x, z: [(x + .20 * math.cos(a), 0, z + .20 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 37)]; P = lambda *q: [(x, y, z) for x, y, z in q]
    for x in (-.36, .36): L.append(tuyau('pneu', c(x, .22), .026, n, 10)); L += [tuyau('rayon', P((x - .19 * math.cos(a), 0, .22 - .19 * math.sin(a)), (x + .19 * math.cos(a), 0, .22 + .19 * math.sin(a))), .004, g, 6) for a in np.linspace(0, math.pi, 7)[:-1]]
    for q in (P((-.36, 0, .22), (-.14, 0, .56)), P((-.14, 0, .54), (.24, 0, .56)), P((.24, 0, .56), (-.04, 0, .22)), P((-.04, 0, .22), (-.36, 0, .22)), P((-.15, 0, .62), (-.04, 0, .22)), P((.22, 0, .70), (.36, 0, .22))): L.append(tuyau('cadre_v', q, .020, m, 12))
    L += [tuyau('guidon', P((.16, -.20, .74), (.22, -.10, .72), (.22, .10, .72), (.16, .20, .74)), .014, g, 10), boite('selle', (-.26, -.06, .62), (-.06, .06, .67), n, .025), cylindre('pedal', (-.04, -.05, .22), .06, .06, .02, g, 20, .003, (0, -1, 0))]; [L.append(boule('poignee_v', (.15, s * .22, .74), .028, uni('#ffd23a', .6), (.8, 1.6, .8))) for s in (-1, 1)]
    for o in L: o.parent = r
    r.location = pos; r.rotation_euler.z = rot; r.scale = (k, k, k); return r


def pouf(pos, coul='#2f8a7a'):
    """Pouf rond pour s'asseoir à côté de Papi (perso en mode 'sit' : ses pieds devant, le pouf juste derrière lui)."""
    x, y, z = pos; o = [cylindre('pouf', (x, y, z + .02), .27, .27, .36, uni(coul, .9), 48, .07), cylindre('pouf_j', (x, y, z + .18), .276, .276, .025, uni('#f6da98', .9), 48, .008)]
    return o + [boule('pouf_b', (x, y, z + .385), .022, uni('#f6da98', .6), seg=12)]


def grenouille(pos, k=1.0):
    """Petite grenouille posée (pattes en `pos`), qui nous regarde. Renvoie sa racine."""
    r = NT.lier(bpy.data.objects.new('grenouille', None)); v, c, n, w = uni('#5ccc3a', .35), uni('#d8f4a0', .5), uni(ENCRE, .3), uni('#ffffff', .3)
    L = [boule('gr_c', (0, 0, .075), .10, v, (1.15, .95, .75)), boule('gr_v', (0, -.045, .062), .07, c, (1.1, .75, .75)), boule('gr_t', (0, -.03, .145), .075, v, (1.2, 1, .72))]
    for s in (-1, 1): L += [boule('gr_o', (s * .050, -.045, .200), .034, v), boule('gr_b', (s * .050, -.066, .203), .025, w), boule('gr_p', (s * .048, -.087, .203), .013, n), boule('gr_j', (s * .105, .0, .045), .055, v, (.8, 1.2, .8)), boule('gr_m', (s * .075, -.09, .012), .030, v, (1.3, 1.2, .45))]
    L.append(tuyau('gr_s', [(-.045, -.098, .142), (0, -.108, .126), (.045, -.098, .142)], .006, n, 8))
    for o in L: o.parent = r
    r.location = pos; r.scale = (k, k, k); return r


def etang(sc):
    """Vers +Y : la berge, le ponton qui avance dans l'eau, l'autre rive, la forêt. L'eau est à z = 0, la berge et le ponton à .16 m."""
    os.makedirs(TMP, exist_ok=True); bo = MP.matiere('planches', '#c8864a', .5, (0, 0, 90)); gaz = MP.matiere('herbe'); r = np.random.default_rng(4)
    boite('berge', (-30, -10, -.4), (30, 1.5, .10), gaz, .08); boite('rive', (-40, 11.5, -.4), (40, 60, .12), gaz, .1); boite('eau', (-40, 1.2, -.3), (40, 12, 0), uni('#4fb8ea', .10, .05, .10), 0)
    for i in range(46): x, y = r.uniform(-7, 7), r.uniform(2.2, 11); boite('reflet', (x - r.uniform(.12, .5), y, .001), (x + r.uniform(.12, .5), y + .03, .004), uni('#d8f4ff', .3, 0, .35), 0)
    for i in range(12): boite('ponton', (-.62, .75 + .24 * i, .10), (.62, .965 + .24 * i, .16), bo, .010)
    [cylindre('pieu', (s * .60, y, -.3), .06, .055, .66, MP.matiere('planches', '#8a5230', .3), 18, .012) for s in (-1, 1) for y in (1.4, 2.5, 3.55)]
    for i, x in enumerate(np.linspace(-6, 6, 30)):   # galets de la berge
        if abs(x) > .75: boule('galet', (x + r.uniform(-.1, .1), 1.42 + r.uniform(-.08, .08), .07), r.uniform(.09, .17), uni(('#cfc4b4', '#b8ac9c', '#ded4c4')[i % 3], .9), (1.2, .9, .6), 14)
    for x, y, q in ((-2.2, 4.2, .26), (-2.7, 4.6, .20), (2.4, 5.4, .28), (1.9, 3.4, .22), (-1.6, 6.4, .24), (3.0, 3.9, .2)): cylindre('nenu', (x, y, .004), q, q, .014, uni('#4fae52', .6), 26, .004); boule('nenu_f', (x + .04, y - .03, .05), .06, uni('#ff9ac0', .6), (1.2, 1.2, .7), 12)
    for x0, y0 in ((-1.7, 1.75), (1.55, 1.85), (3.0, 1.7), (-3.2, 1.8)):   # roseaux
        for i in range(9): x, y, h = x0 + r.uniform(-.28, .28), y0 + r.uniform(-.15, .2), r.uniform(.6, 1.1); tuyau('jonc', [(x, y, 0), (x + .02, y, h * .5), (x + r.uniform(-.08, .08), y, h)], .010, uni('#5a9a3a', .8), 6); (i % 3 == 0) and cylindre('massette', (x + .01, y, h * .82), .026, .026, .15, uni('#8a4e28', .9), 14, .01)
    for i, (x, y, h, s) in enumerate([(-4.6, 13, 5.2, 'ete'), (-1.8, 14.5, 4.6, 'printemps'), (1.4, 13.6, 5.0, 'ete'), (4.4, 13, 5.6, 'ete'), (7.8, 14, 5.4, 'printemps'), (-8, 14, 5.8, 'ete'), (-3.6, .9, 4.8, 'ete'), (4.0, 1.0, 5.0, 'ete'), (11, 15, 6, 'ete'), (-12, 15, 6, 'printemps')]): NT.arbre(f'ar{i}', (x, y, .1), h, s, i)
    for i, (x, y, q, f) in enumerate([(-2.6, .7, .45, ['#ffd23a', '#fff0a0', '#ffb02e']), (2.7, .6, .5, ['#f58ab0', '#ffd0dc', '#e8608c']), (-3.2, 12.4, .6, None), (3.0, 12.4, .7, None), (.2, 12.6, .6, ['#b9a0f0', '#d8c8ff', '#9478e0'])]): NT.buisson(f'bu{i}', (x, y, .1), q, 'ete', i, f, .3)
    NT.collines((24, 62), 90, 6.5); NT.gazon('gazon', lambda x, y: (y < 1.32) & ~((np.abs(x) < .66) & (y > .72)), (-5, -3.0, 5, 1.35), 40000, graine=1, sol=lambda x, y: 0 * x + .10)
    q = np.stack([r.uniform(-4, 4, 160), r.uniform(-1.5, 1.2, 160), np.full(160, .10)], 1); NT.fleurs('fleurs', q[np.abs(q[:, 0]) > .8][:90], graine=3)
    return {'g': (-.36, .55, .12), 'd': (.40, .55, .12), 'ponton': (0, 1.9, .16), 'bout': (0, 3.2, .16), 'eau': (0, 4.4, 0), 'velo': (1.45, .75, .10)}


def lumiere(sc, lieu='salon'):
    if lieu != 'etang': return FAC.lumiere(sc)
    NT.ciel(sc, 'jour', force=1.0); NT.soleil(sc, -40, 40, 4.4, '#ffe0a8')


if __name__ == '__main__':   # contrôle : python decor_papi.py salon|porte|etang sortie_dir [pct]
    import sys
    from mathutils import Vector
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; q, out = sys.argv[1:3]
    P = {'salon': salon, 'porte': lambda sc: salon(sc, True), 'etang': etang}[q](sc); lumiere(sc, q)
    if q == 'porte': [setattr(P['photos'][i], 'default_value', 0) for i in range(7)]
    if q == 'etang': velo(P['velo'], .3)
    r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = 720, 1280; r.resolution_percentage = int(sys.argv[3]) if len(sys.argv) > 3 else 50; c = sc.cycles; c.samples = 8; c.use_denoising = True; c.max_bounces = 4; c.diffuse_bounces = 2; r.image_settings.file_format = 'JPEG'
    for n, p, v, l in (('large', (.1, -2.2, 1.5), (.1, 2.4, 1.35), 23), ('pres', (.1, -.35, 1.35), (0, 1.9, 1.30), 26)):
        k = bpy.data.cameras.new(n); k.lens = l; k.sensor_fit = 'HORIZONTAL'; k.sensor_width = 24; o = NT.lier(bpy.data.objects.new(n, k)); o.location = p; o.rotation_euler = (Vector(v) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); sc.camera = o; r.filepath = f'{out}/{q}_{n}.jpg'; bpy.ops.render.render(write_still=True)
